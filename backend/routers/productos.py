from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from database.init_db import get_connection

router = APIRouter(prefix="/productos", tags=["Productos"])

class ProductoCreate(BaseModel):
    codigo: str
    nombre: str
    marca: str
    categoria: str
    subcategoria: str
    descripcion: Optional[str] = None
    precio: float
    stock: int
    en_promocion: bool = False
    es_novedad: bool = False

class StockUpdate(BaseModel):
    cantidad: int

def row_to_producto(row) -> dict:
    return {
        "id": row["id"],
        "codigo": row["codigo"],
        "nombre": row["nombre"],
        "marca": row["marca"],
        "categoria": row["categoria"],
        "subcategoria": row["subcategoria"],
        "descripcion": row["descripcion"],
        "precio": [{"fecha": row["fecha_precio"], "valor": row["precio"]}],
        "stock": row["stock"],
        "en_promocion": bool(row["en_promocion"]),
        "es_novedad": bool(row["es_novedad"]),
    }

@router.get("/", summary="Listar todos los productos")
def listar_productos(
    categoria: Optional[str] = Query(None),
    subcategoria: Optional[str] = Query(None),
    marca: Optional[str] = Query(None),
    en_promocion: Optional[bool] = Query(None),
    es_novedad: Optional[bool] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=200),
):
    conn = get_connection()
    query = "SELECT * FROM productos WHERE 1=1"
    params = []
    if categoria:
        query += " AND categoria = ?"; params.append(categoria)
    if subcategoria:
        query += " AND subcategoria = ?"; params.append(subcategoria)
    if marca:
        query += " AND marca = ?"; params.append(marca)
    if en_promocion is not None:
        query += " AND en_promocion = ?"; params.append(1 if en_promocion else 0)
    if es_novedad is not None:
        query += " AND es_novedad = ?"; params.append(1 if es_novedad else 0)
    query += " LIMIT ? OFFSET ?"; params.extend([limit, skip])
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [row_to_producto(r) for r in rows]

@router.get("/categorias", summary="Listar categorias disponibles")
def listar_categorias():
    conn = get_connection()
    rows = conn.execute("SELECT DISTINCT categoria, subcategoria FROM productos ORDER BY categoria, subcategoria").fetchall()
    conn.close()
    resultado = {}
    for r in rows:
        cat = r["categoria"]
        if cat not in resultado:
            resultado[cat] = []
        resultado[cat].append(r["subcategoria"])
    return resultado

@router.get("/promociones", summary="Productos en promocion")
def productos_promocion():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM productos WHERE en_promocion = 1").fetchall()
    conn.close()
    return [row_to_producto(r) for r in rows]

@router.get("/novedades", summary="Productos nuevos")
def productos_novedades():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM productos WHERE es_novedad = 1").fetchall()
    conn.close()
    return [row_to_producto(r) for r in rows]

@router.get("/{codigo}", summary="Obtener producto por codigo")
def obtener_producto(codigo: str):
    conn = get_connection()
    row = conn.execute("SELECT * FROM productos WHERE codigo = ?", (codigo,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail=f"Producto '{codigo}' no encontrado")
    return row_to_producto(row)

@router.post("/", summary="Crear nuevo producto", status_code=201)
def crear_producto(producto: ProductoCreate):
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO productos (codigo, nombre, marca, categoria, subcategoria, descripcion, precio, stock, en_promocion, es_novedad, fecha_precio)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (producto.codigo, producto.nombre, producto.marca, producto.categoria, producto.subcategoria,
              producto.descripcion, producto.precio, producto.stock,
              1 if producto.en_promocion else 0, 1 if producto.es_novedad else 0, datetime.now().isoformat()))
        conn.commit()
        row = conn.execute("SELECT * FROM productos WHERE codigo = ?", (producto.codigo,)).fetchone()
        conn.close()
        return row_to_producto(row)
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))

@router.put("/{codigo}/stock", summary="Actualizar stock")
def actualizar_stock(codigo: str, update: StockUpdate):
    conn = get_connection()
    row = conn.execute("SELECT * FROM productos WHERE codigo = ?", (codigo,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Producto '{codigo}' no encontrado")
    nuevo_stock = row["stock"] + update.cantidad
    if nuevo_stock < 0:
        conn.close()
        raise HTTPException(status_code=400, detail="Stock insuficiente")
    conn.execute("UPDATE productos SET stock = ? WHERE codigo = ?", (nuevo_stock, codigo))
    conn.commit()
    row = conn.execute("SELECT * FROM productos WHERE codigo = ?", (codigo,)).fetchone()
    conn.close()
    return row_to_producto(row)

@router.put("/{codigo}/precio", summary="Actualizar precio")
def actualizar_precio(codigo: str, nuevo_precio: float = Query(..., gt=0)):
    conn = get_connection()
    row = conn.execute("SELECT * FROM productos WHERE codigo = ?", (codigo,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Producto '{codigo}' no encontrado")
    conn.execute("UPDATE productos SET precio = ?, fecha_precio = ? WHERE codigo = ?",
                 (nuevo_precio, datetime.now().isoformat(), codigo))
    conn.commit()
    row = conn.execute("SELECT * FROM productos WHERE codigo = ?", (codigo,)).fetchone()
    conn.close()
    return row_to_producto(row)

@router.delete("/{codigo}", summary="Eliminar producto")
def eliminar_producto(codigo: str):
    conn = get_connection()
    row = conn.execute("SELECT id FROM productos WHERE codigo = ?", (codigo,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Producto '{codigo}' no encontrado")
    conn.execute("DELETE FROM productos WHERE codigo = ?", (codigo,))
    conn.commit()
    conn.close()
    return {"mensaje": f"Producto '{codigo}' eliminado correctamente"}
