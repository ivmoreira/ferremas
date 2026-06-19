# FERREMAS - Sistema de Ventas Online 🔧

Proyecto semestral: sitio web de ferretería con API REST, integración de pagos WebPay y conversión de divisas.

## Stack tecnológico
- **Backend:** Python 3.11 + FastAPI
- **Base de datos:** SQLite
- **Frontend:** HTML + CSS + JavaScript
- **Pagos:** WebPay (Transbank)
- **Divisas:** API Banco Central de Chile

## Estructura del proyecto
```
ferremas/
├── backend/
│   ├── main.py              ← Punto de entrada FastAPI
│   ├── database/
│   │   └── init_db.py       ← BD SQLite + datos iniciales
│   └── routers/
│       ├── productos.py     ← CRUD productos + stock + precio
│       ├── contacto.py      ← Formulario de contacto
│       └── divisas.py       ← Conversión de divisas
├── frontend/
│   ├── index.html           ← Página principal
│   ├── css/
│   └── js/
├── requirements.txt
└── README.md
```

## Instalación y ejecución

### 1. Clonar el repositorio
```bash
git clone https://github.com/TU_USUARIO/ferremas.git
cd ferremas
```

### 2. Crear entorno virtual e instalar dependencias
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Ejecutar el servidor
```bash
cd backend
uvicorn main:app --reload
```

### 4. Abrir en el navegador
- **API:** http://localhost:8000
- **Documentación Swagger:** http://localhost:8000/docs
- **Frontend:** abrir `frontend/index.html` directamente

## Endpoints principales

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/v1/productos` | Listar productos (con filtros) |
| GET | `/api/v1/productos/{codigo}` | Detalle de un producto |
| GET | `/api/v1/productos/categorias` | Árbol de categorías |
| GET | `/api/v1/productos/promociones` | Productos en oferta |
| GET | `/api/v1/productos/novedades` | Lanzamientos recientes |
| POST | `/api/v1/productos` | Crear producto |
| PUT | `/api/v1/productos/{codigo}/stock` | Actualizar stock |
| PUT | `/api/v1/productos/{codigo}/precio` | Actualizar precio |
| DELETE | `/api/v1/productos/{codigo}` | Eliminar producto |
| GET | `/api/v1/divisas/{moneda}` | Tipo de cambio (USD, EUR, GBP) |
| GET | `/api/v1/divisas/convertir/{moneda}?monto=X` | Convertir monto a CLP |
| POST | `/api/v1/contacto` | Enviar mensaje de contacto |

## Ejemplo de respuesta API (producto)
```json
{
  "codigo": "FER-009",
  "marca": "Bosch",
  "nombre": "Taladro Percutor 700W",
  "categoria": "Herramientas",
  "subcategoria": "Taladros",
  "precio": [
    { "fecha": "2025-05-13T03:00:00", "valor": 89990.0 }
  ],
  "stock": 15
}
```

## Pruebas con Postman
Importar la colección desde `docs/FERREMAS_Postman.json`

## Autores
- Iván Moreira - Evaluación Sumativa 2
