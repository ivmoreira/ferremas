import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "ferremas.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.executescript("""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE NOT NULL,
            nombre TEXT NOT NULL,
            marca TEXT NOT NULL,
            categoria TEXT NOT NULL,
            subcategoria TEXT NOT NULL,
            descripcion TEXT,
            precio REAL NOT NULL,
            stock INTEGER NOT NULL DEFAULT 0,
            en_promocion INTEGER DEFAULT 0,
            es_novedad INTEGER DEFAULT 0,
            imagen TEXT DEFAULT 'placeholder.jpg',
            fecha_precio TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS sucursales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            direccion TEXT NOT NULL,
            ciudad TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sucursal_id INTEGER,
            fecha TEXT DEFAULT (datetime('now')),
            estado TEXT DEFAULT 'pendiente',
            total REAL NOT NULL,
            FOREIGN KEY (sucursal_id) REFERENCES sucursales(id)
        );

        CREATE TABLE IF NOT EXISTS detalle_pedido (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id INTEGER,
            producto_id INTEGER,
            cantidad INTEGER NOT NULL,
            precio_unitario REAL NOT NULL,
            FOREIGN KEY (pedido_id) REFERENCES pedidos(id),
            FOREIGN KEY (producto_id) REFERENCES productos(id)
        );

        CREATE TABLE IF NOT EXISTS contactos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            email TEXT NOT NULL,
            telefono TEXT,
            mensaje TEXT NOT NULL,
            fecha TEXT DEFAULT (datetime('now')),
            atendido INTEGER DEFAULT 0
        );
    """)

    # Insertar productos si la tabla está vacía
    cur.execute("SELECT COUNT(*) FROM productos")
    if cur.fetchone()[0] == 0:
        productos = [
            # Herramientas Manuales - Martillos
            ("FER-001", "Martillo Carpintero 20oz", "Stanley", "Herramientas", "Martillos", "Martillo de carpintero con mango de fibra de vidrio", 12990, 50, 0, 0),
            ("FER-002", "Martillo Uña Profesional", "Tramontina", "Herramientas", "Martillos", "Martillo con uña para extracción de clavos", 9990, 35, 1, 0),
            ("FER-003", "Martillo de Goma 500g", "Wurth", "Herramientas", "Martillos", "Martillo de goma para trabajos de precisión", 7490, 20, 0, 1),

            # Herramientas Manuales - Destornilladores
            ("FER-004", "Set Destornilladores 8 piezas", "Stanley", "Herramientas", "Destornilladores", "Set completo de destornilladores planos y de estrella", 15990, 40, 1, 0),
            ("FER-005", "Destornillador Eléctrico 3.6V", "Bosch", "Herramientas", "Destornilladores", "Destornillador eléctrico inalámbrico compacto", 34990, 25, 0, 1),
            ("FER-006", "Set Desatornilladores Precisión", "Tramontina", "Herramientas", "Destornilladores", "Set de 12 piezas para electrónica", 8990, 60, 0, 0),

            # Herramientas Manuales - Llaves
            ("FER-007", "Set Llaves Allen 9 piezas", "Stanley", "Herramientas", "Llaves", "Llaves hexagonales métricas", 6990, 80, 0, 0),
            ("FER-008", "Llave Ajustable 10 pulgadas", "Bahco", "Herramientas", "Llaves", "Llave ajustable de alta resistencia", 18990, 30, 1, 0),

            # Herramientas Eléctricas - Taladros
            ("FER-009", "Taladro Percutor 700W", "Bosch", "Herramientas", "Taladros", "Taladro percutor profesional con maletín", 89990, 15, 0, 0),
            ("FER-010", "Taladro Inalámbrico 18V", "DeWalt", "Herramientas", "Taladros", "Taladro a batería con 2 baterías incluidas", 129990, 10, 1, 1),
            ("FER-011", "Taladro de Impacto 550W", "Makita", "Herramientas", "Taladros", "Taladro de impacto para uso doméstico", 54990, 20, 0, 0),

            # Herramientas Eléctricas - Sierras
            ("FER-012", "Sierra Circular 1400W", "Bosch", "Herramientas", "Sierras", "Sierra circular con guía láser", 109990, 8, 0, 1),
            ("FER-013", "Sierra Caladora 650W", "Makita", "Herramientas", "Sierras", "Sierra caladora de velocidad variable", 79990, 12, 1, 0),

            # Herramientas Eléctricas - Lijadoras
            ("FER-014", "Lijadora Orbital 300W", "Bosch", "Herramientas", "Lijadoras", "Lijadora orbital con bolsa recolectora de polvo", 49990, 18, 0, 0),
            ("FER-015", "Lijadora de Banda 600W", "DeWalt", "Herramientas", "Lijadoras", "Lijadora de banda profesional", 89990, 6, 1, 1),

            # Materiales de Construcción - Materiales Básicos
            ("FER-016", "Cemento Portland 25kg", "Melón", "Materiales de Construcción", "Cemento", "Cemento portland tipo I uso general", 5990, 200, 0, 0),
            ("FER-017", "Arena Fina saco 30kg", "FERREMAS", "Materiales de Construcción", "Arena", "Arena fina de río para construcción", 3490, 300, 0, 0),
            ("FER-018", "Ladrillo Fiscal x100 unidades", "Princesa", "Materiales de Construcción", "Ladrillos", "Ladrillo fiscal estándar 24x11x6cm", 32990, 50, 1, 0),

            # Materiales de Construcción - Acabados
            ("FER-019", "Pintura Látex Blanca 1 galón", "Sherwin Williams", "Materiales de Construcción", "Pinturas", "Pintura látex interior lavable", 18990, 120, 0, 0),
            ("FER-020", "Barniz Marino 1 litro", "Lanco", "Materiales de Construcción", "Barnices", "Barniz marino para exteriores", 12490, 45, 1, 0),
            ("FER-021", "Cerámica Piso 45x45cm caja", "Porcelanite", "Materiales de Construcción", "Cerámicos", "Cerámica esmaltada para piso, caja x6 unid", 24990, 80, 0, 1),

            # Equipos de Seguridad
            ("FER-022", "Casco de Seguridad Blanco", "3M", "Equipos de Seguridad", "Cascos", "Casco de seguridad clase E certificado", 8990, 100, 0, 0),
            ("FER-023", "Guantes de Cuero Talla L", "Steelpro", "Equipos de Seguridad", "Guantes", "Guantes de cuero para trabajos pesados", 4990, 150, 1, 0),
            ("FER-024", "Lentes de Seguridad Antiempañante", "3M", "Equipos de Seguridad", "Lentes de Seguridad", "Lentes de seguridad con protección UV", 3990, 200, 0, 1),

            # Accesorios Varios
            ("FER-025", "Set Tornillos Autorroscantes 200 unid", "FERREMAS", "Accesorios Varios", "Tornillos y Anclajes", "Set mixto de tornillos autorroscantes", 5990, 500, 0, 0),
            ("FER-026", "Taco Fischer x50 unidades", "Fischer", "Accesorios Varios", "Fijaciones y Adhesivos", "Tacos de expansión para hormigón", 4490, 300, 1, 0),
            ("FER-027", "Huincha de Medir 5m", "Stanley", "Accesorios Varios", "Equipos de Medición", "Huincha métrica con freno y gancho magnético", 7990, 90, 0, 0),
            ("FER-028", "Nivel de Burbuja 60cm", "Stanley", "Accesorios Varios", "Equipos de Medición", "Nivel de aluminio con 3 burbujas", 12990, 40, 0, 1),
        ]

        cur.executemany("""
            INSERT INTO productos 
            (codigo, nombre, marca, categoria, subcategoria, descripcion, precio, stock, en_promocion, es_novedad)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, productos)

        # Insertar sucursales
        sucursales = [
            ("FERREMAS Casa Matriz", "Av. Providencia 1234", "Santiago"),
            ("FERREMAS Maipú", "Av. Pajaritos 5678", "Maipú"),
            ("FERREMAS Temuco", "Av. Alemania 910", "Temuco"),
        ]
        cur.executemany("INSERT INTO sucursales (nombre, direccion, ciudad) VALUES (?, ?, ?)", sucursales)

    conn.commit()
    conn.close()
    print("✅ Base de datos inicializada correctamente")

if __name__ == "__main__":
    init_db()
