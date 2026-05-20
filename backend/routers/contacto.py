from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from typing import Optional
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from database.init_db import get_connection

router = APIRouter(prefix="/contacto", tags=["Contacto"])

class ContactoCreate(BaseModel):
    nombre: str
    email: str
    telefono: Optional[str] = None
    mensaje: str

@router.post("/", summary="Enviar mensaje de contacto", status_code=201)
def enviar_contacto(contacto: ContactoCreate):
    conn = get_connection()
    conn.execute(
        "INSERT INTO contactos (nombre, email, telefono, mensaje) VALUES (?, ?, ?, ?)",
        (contacto.nombre, contacto.email, contacto.telefono, contacto.mensaje)
    )
    conn.commit()
    conn.close()
    return {"mensaje": "Mensaje recibido. Un vendedor se contactará pronto.", "ok": True}

@router.get("/", summary="Listar mensajes de contacto (admin)")
def listar_contactos():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM contactos ORDER BY fecha DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]
