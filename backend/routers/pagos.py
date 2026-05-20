from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
import uuid

from transbank.webpay.webpay_plus.transaction import Transaction
from transbank.common.integration_type import IntegrationType
from transbank.common.options import WebpayOptions

router = APIRouter(prefix="/pagos", tags=["Pagos WebPay"])

# ── Configuración ambiente de PRUEBAS (credenciales oficiales Transbank) ──
# Para producción real se cambian por las credenciales que entrega Transbank
COMMERCE_CODE = "597055555532"
API_KEY = "579B532A7440BB0C9079DED94D31EA1615BACEB56610332264630D42D0A36B1C"

def get_transaction():
    return Transaction(WebpayOptions(
        commerce_code=COMMERCE_CODE,
        api_key=API_KEY,
        integration_type=IntegrationType.TEST
    ))

# ── Modelos ────────────────────────────────────────────────────────────────

class ItemCarrito(BaseModel):
    codigo: str
    nombre: str
    cantidad: int
    precio: float

class IniciarPagoRequest(BaseModel):
    items: List[ItemCarrito]
    return_url: str  # URL donde Transbank redirige después del pago

# ── Endpoints ──────────────────────────────────────────────────────────────

@router.post("/iniciar", summary="Iniciar transacción WebPay")
def iniciar_pago(datos: IniciarPagoRequest):
    """
    Crea una transacción en WebPay y retorna la URL + token para redirigir al cliente.
    """
    if not datos.items:
        raise HTTPException(status_code=400, detail="El carrito está vacío")

    # Calcular total
    total = sum(item.precio * item.cantidad for item in datos.items)
    total_int = int(round(total))  # WebPay solo acepta enteros en CLP

    # Generar orden única
    buy_order = f"FERR-{uuid.uuid4().hex[:8].upper()}"
    session_id = f"SES-{uuid.uuid4().hex[:8].upper()}"

    try:
        tx = get_transaction()
        response = tx.create(
            buy_order=buy_order,
            session_id=session_id,
            amount=total_int,
            return_url=datos.return_url
        )
        # SDK v6 retorna diccionario
        token = response["token"] if isinstance(response, dict) else response.token
        url   = response["url"]   if isinstance(response, dict) else response.url
        return {
            "token": token,
            "url": url,
            "buy_order": buy_order,
            "total": total_int,
            "mensaje": "Transacción creada. Redirige al usuario a la URL proporcionada."
        }
    except Exception as e:
        import traceback
        print("=== ERROR WEBPAY ===")
        print(traceback.format_exc())
        print("===================")
        raise HTTPException(status_code=500, detail=f"Error al crear transacción WebPay: {str(e)}")


@router.get("/confirmar", summary="Confirmar pago WebPay (return URL)")
def confirmar_pago(token_ws: str = None, TBK_TOKEN: str = None, TBK_ORDEN_COMPRA: str = None):
    """
    Endpoint al que Transbank redirige después del pago.
    Confirma la transacción y retorna el resultado.
    """
    # Si el usuario abandonó el pago
    if TBK_TOKEN and not token_ws:
        return {
            "estado": "abandonado",
            "mensaje": "El pago fue cancelado por el usuario.",
            "orden": TBK_ORDEN_COMPRA
        }

    # Si no hay token válido
    if not token_ws:
        raise HTTPException(status_code=400, detail="Token no recibido")

    try:
        tx = get_transaction()
        response = tx.commit(token_ws)

        # SDK v6 retorna diccionario
        def g(key):
            return response[key] if isinstance(response, dict) else getattr(response, key, None)

        if g("response_code") == 0:
            card = g("card_detail")
            return {
                "estado": "aprobado",
                "mensaje": "Pago realizado con éxito",
                "orden": g("buy_order"),
                "monto": g("amount"),
                "codigo_autorizacion": g("authorization_code"),
                "tipo_pago": g("payment_type_code"),
                "cuotas": g("installments_number"),
                "fecha": str(g("transaction_date")),
                "ultimos_4_digitos": card.get("card_number") if isinstance(card, dict) else getattr(card, "card_number", None)
            }
        else:
            return {
                "estado": "rechazado",
                "mensaje": "El pago fue rechazado por el banco",
                "codigo_respuesta": g("response_code"),
                "orden": g("buy_order")
            }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al confirmar pago: {str(e)}")


@router.post("/anular/{token}", summary="Anular transacción WebPay")
def anular_pago(token: str, monto: float):
    """
    Anula (reversa) una transacción aprobada.
    """
    try:
        tx = get_transaction()
        response = tx.refund(token, int(monto))
        return {
            "estado": "anulado",
            "tipo": response.type,
            "monto_anulado": response.balance,
            "mensaje": "Transacción anulada correctamente"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al anular: {str(e)}")