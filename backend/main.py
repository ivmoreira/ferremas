from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os, sys

sys.path.append(os.path.dirname(__file__))
from database.init_db import init_db
from routers import productos, contacto, divisas, pagos

app = FastAPI(
    title="FERREMAS API",
    description="""
## API REST de FERREMAS 🔧

Sistema de gestión de productos, stock e inventario para la cadena de ferreterías FERREMAS.

### Funcionalidades:
- **Productos**: Consultar, crear, actualizar precios y stock
- **Categorías**: Herramientas, Materiales de Construcción, Equipos de Seguridad, Accesorios
- **Divisas**: Conversión en tiempo real vía Banco Central de Chile
- **Contacto**: Canal de comunicación con vendedores
- **Uso interno**: Sucursales pueden gestionar pedidos e inventario
- **Uso externo**: Otras tiendas pueden consultar precios y disponibilidad
    """,
    version="1.0.0",
    contact={"name": "FERREMAS Dev Team", "email": "dev@ferremas.cl"},
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializar base de datos al arrancar
@app.on_event("startup")
def startup():
    init_db()

# Registrar routers
app.include_router(productos.router, prefix="/api/v1")
app.include_router(contacto.router, prefix="/api/v1")
app.include_router(divisas.router, prefix="/api/v1")
app.include_router(pagos.router, prefix="/api/v1")

@app.get("/", tags=["Root"])
def root():
    return {
        "mensaje": "Bienvenido a la API de FERREMAS",
        "version": "1.0.0",
        "documentacion": "/docs",
        "endpoints_principales": [
            "/api/v1/productos",
            "/api/v1/productos/categorias",
            "/api/v1/productos/promociones",
            "/api/v1/productos/novedades",
            "/api/v1/divisas",
            "/api/v1/contacto",
        ]
    }

@app.get("/health", tags=["Root"])
def health():
    return {"status": "ok", "servicio": "FERREMAS API"}
