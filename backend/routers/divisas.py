from fastapi import APIRouter, HTTPException
import httpx

router = APIRouter(prefix="/divisas", tags=["Divisas"])

BANCO_CENTRAL_URL = "https://si3.bcentral.cl/SieteRestWS/SieteRestWS.ashx"

MONEDAS = {
    "USD": {"serie": "F073.TCO.PRE.Z.D", "nombre": "Dólar Americano"},
    "EUR": {"serie": "F072.CLP.EUR.N.O.D", "nombre": "Euro"},
    "GBP": {"serie": "F072.CLP.GBP.N.O.D", "nombre": "Libra Esterlina"},
}

@router.get("/", summary="Listar monedas disponibles")
def listar_monedas():
    return [{"codigo": k, "nombre": v["nombre"]} for k, v in MONEDAS.items()]

@router.get("/{moneda}", summary="Obtener tipo de cambio actual")
async def obtener_tipo_cambio(moneda: str):
    moneda = moneda.upper()
    if moneda not in MONEDAS:
        raise HTTPException(status_code=400, detail=f"Moneda '{moneda}' no soportada. Use: {list(MONEDAS.keys())}")
    
    # Intentar obtener desde Banco Central
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            from datetime import datetime, timedelta
            hoy = datetime.now().strftime("%Y-%m-%d")
            hace_5_dias = (datetime.now() - timedelta(days=5)).strftime("%Y-%m-%d")
            
            resp = await client.get(BANCO_CENTRAL_URL, params={
                "user": "estudiante@ferremas.cl",
                "pass": "demo123",
                "firstdate": hace_5_dias,
                "lastdate": hoy,
                "timeseries": MONEDAS[moneda]["serie"],
                "function": "GetSeries",
            })
            
            if resp.status_code == 200:
                data = resp.json()
                obs = data.get("Series", {}).get("Obs", [])
                if obs:
                    ultimo = obs[-1]
                    return {
                        "moneda": moneda,
                        "nombre": MONEDAS[moneda]["nombre"],
                        "valor_clp": float(ultimo["value"]),
                        "fecha": ultimo["indexDateString"],
                        "fuente": "Banco Central de Chile"
                    }
    except Exception:
        pass

    # Fallback con valores de referencia (para desarrollo sin credenciales)
    fallback = {"USD": 920.50, "EUR": 998.30, "GBP": 1165.80}
    return {
        "moneda": moneda,
        "nombre": MONEDAS[moneda]["nombre"],
        "valor_clp": fallback[moneda],
        "fecha": "2025-01-01",
        "fuente": "Valor de referencia (modo desarrollo)",
        "aviso": "Registra credenciales en el Banco Central para datos en tiempo real"
    }

@router.get("/convertir/{moneda}", summary="Convertir monto a pesos chilenos")
async def convertir(moneda: str, monto: float):
    tipo = await obtener_tipo_cambio(moneda)
    total_clp = round(monto * tipo["valor_clp"], 2)
    return {
        "monto_origen": monto,
        "moneda_origen": moneda,
        "valor_tipo_cambio": tipo["valor_clp"],
        "total_clp": total_clp,
        "fecha": tipo["fecha"],
        "fuente": tipo["fuente"]
    }
