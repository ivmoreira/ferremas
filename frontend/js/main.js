// ── CONFIGURACIÓN ──────────────────────────────────────────────────────────
const API = 'http://localhost:8000/api/v1';

// ── ESTADO GLOBAL ──────────────────────────────────────────────────────────
const estado = {
  carrito: JSON.parse(localStorage.getItem('ferremas_carrito') || '[]'),
  divisas: { USD: null, EUR: null, GBP: null },
  monedaActiva: 'CLP',
};

// ── ICONOS POR CATEGORÍA ───────────────────────────────────────────────────
const ICONOS = {
  'Herramientas': '🔧',
  'Materiales de Construcción': '🧱',
  'Equipos de Seguridad': '⛑️',
  'Accesorios Varios': '🔩',
  'Martillos': '🔨',
  'Taladros': '🔩',
  'Sierras': '🪚',
  'Destornilladores': '🪛',
  'Pinturas': '🎨',
  'Cemento': '🏗️',
  'default': '🛠️',
};

function icono(categoria) {
  return ICONOS[categoria] || ICONOS['default'];
}

// ── API HELPERS ─────────────────────────────────────────────────────────────
async function apiFetch(ruta) {
  try {
    const r = await fetch(API + ruta);
    if (!r.ok) throw new Error(r.statusText);
    return await r.json();
  } catch (e) {
    console.error('API error:', e);
    return null;
  }
}

// ── FORMATEO ────────────────────────────────────────────────────────────────
function formatCLP(valor) {
  return new Intl.NumberFormat('es-CL', { style: 'currency', currency: 'CLP', maximumFractionDigits: 0 }).format(valor);
}

function precioProducto(p) {
  return p.precio?.[0]?.valor ?? 0;
}

// ── TOAST ────────────────────────────────────────────────────────────────────
function mostrarToast(msg) {
  let t = document.getElementById('toast');
  if (!t) {
    t = document.createElement('div');
    t.id = 'toast';
    t.className = 'toast';
    document.body.appendChild(t);
  }
  t.textContent = msg;
  t.classList.add('visible');
  setTimeout(() => t.classList.remove('visible'), 2500);
}

// ── CARRITO ──────────────────────────────────────────────────────────────────
function guardarCarrito() {
  localStorage.setItem('ferremas_carrito', JSON.stringify(estado.carrito));
  actualizarBadgeCarrito();
}

function actualizarBadgeCarrito() {
  const badges = document.querySelectorAll('.carrito-badge');
  const total = estado.carrito.reduce((s, i) => s + i.cantidad, 0);
  badges.forEach(b => { b.textContent = total; b.style.display = total > 0 ? 'flex' : 'none'; });
}

function agregarAlCarrito(producto) {
  const existente = estado.carrito.find(i => i.codigo === producto.codigo);
  if (existente) {
    existente.cantidad++;
  } else {
    estado.carrito.push({ ...producto, cantidad: 1 });
  }
  guardarCarrito();
  mostrarToast(`✓ ${producto.nombre} agregado al carrito`);
}

function cambiarCantidad(codigo, delta) {
  const item = estado.carrito.find(i => i.codigo === codigo);
  if (!item) return;
  item.cantidad += delta;
  if (item.cantidad <= 0) {
    estado.carrito = estado.carrito.filter(i => i.codigo !== codigo);
  }
  guardarCarrito();
  renderizarCarrito();
}

function totalCarrito() {
  return estado.carrito.reduce((s, i) => s + precioProducto(i) * i.cantidad, 0);
}

function renderizarCarrito() {
  const contenedor = document.getElementById('carrito-items');
  const totalEl = document.getElementById('carrito-total-clp');
  if (!contenedor) return;

  if (estado.carrito.length === 0) {
    contenedor.innerHTML = `
      <div class="carrito-vacio">
        <div class="carrito-vacio-icono">🛒</div>
        <p>Tu carrito está vacío</p>
      </div>`;
  } else {
    contenedor.innerHTML = estado.carrito.map(item => `
      <div class="carrito-item">
        <div class="carrito-item-info">
          <div class="carrito-item-nombre">${item.nombre}</div>
          <div class="carrito-item-precio">${formatCLP(precioProducto(item))}</div>
        </div>
        <div class="carrito-item-controles">
          <button class="btn-cantidad" onclick="cambiarCantidad('${item.codigo}', -1)">−</button>
          <span style="font-weight:700; min-width:20px; text-align:center">${item.cantidad}</span>
          <button class="btn-cantidad" onclick="cambiarCantidad('${item.codigo}', 1)">+</button>
        </div>
      </div>
    `).join('');
  }

  const total = totalCarrito();
  if (totalEl) totalEl.textContent = formatCLP(total);
  actualizarConversionTotal(total);
}

// ── DIVISAS ──────────────────────────────────────────────────────────────────
async function cargarDivisas() {
  const monedas = ['USD', 'EUR', 'GBP'];
  await Promise.all(monedas.map(async m => {
    const data = await apiFetch(`/divisas/${m}`);
    if (data) estado.divisas[m] = data.valor_clp;
  }));
  renderizarBannerDivisas();
}

function renderizarBannerDivisas() {
  const banner = document.getElementById('banner-divisas');
  if (!banner) return;
  const items = Object.entries(estado.divisas).map(([codigo, valor]) => {
    if (!valor) return '';
    return `
      <div class="divisa-item">
        <span class="divisa-codigo">${codigo}</span>
        <span class="divisa-valor">${formatCLP(valor)}</span>
      </div>`;
  }).join('<span class="divisa-sep">·</span>');
  banner.innerHTML = `<span class="divisa-codigo" style="color:#555; font-size:11px">TIPO DE CAMBIO</span>${items}`;
}

function actualizarConversionTotal(totalCLP) {
  const el = document.getElementById('total-convertido');
  if (!el) return;
  if (estado.monedaActiva === 'CLP' || !estado.divisas[estado.monedaActiva]) {
    el.textContent = '';
    return;
  }
  const convertido = (totalCLP / estado.divisas[estado.monedaActiva]).toFixed(2);
  const simbolos = { USD: 'US$', EUR: '€', GBP: '£' };
  el.textContent = `≈ ${simbolos[estado.monedaActiva]} ${convertido} ${estado.monedaActiva}`;
}

function seleccionarMoneda(moneda) {
  estado.monedaActiva = moneda;
  document.querySelectorAll('.btn-moneda').forEach(b => {
    b.classList.toggle('activo', b.dataset.moneda === moneda);
  });
  actualizarConversionTotal(totalCarrito());
}

// ── RENDER CARD PRODUCTO ──────────────────────────────────────────────────────
function crearCardProducto(p) {
  const precio = precioProducto(p);
  const badges = [
    p.en_promocion ? '<span class="badge badge-promo">OFERTA</span>' : '',
    p.es_novedad ? '<span class="badge badge-nuevo">NUEVO</span>' : '',
  ].join('');

  return `
    <div class="card-producto" onclick="verProducto('${p.codigo}')">
      <div class="card-imagen">
        <span class="card-imagen-icono">${icono(p.subcategoria)}</span>
        ${badges ? `<div class="card-badges">${badges}</div>` : ''}
      </div>
      <div class="card-body">
        <div class="card-marca">${p.marca}</div>
        <div class="card-nombre">${p.nombre}</div>
        <div class="card-precio">${formatCLP(precio)}</div>
        <div class="card-stock">Stock: ${p.stock} unidades</div>
      </div>
      <div class="card-footer">
        <button class="btn-agregar" onclick="event.stopPropagation(); agregarAlCarrito(${JSON.stringify(p).replace(/"/g, '&quot;')})">
          + Agregar al carrito
        </button>
      </div>
    </div>`;
}

// ── NAVEGACIÓN ────────────────────────────────────────────────────────────────
function verProducto(codigo) {
  window.location.href = `pages/producto.html?codigo=${codigo}`;
}

function verCategoria(categoria) {
  window.location.href = `pages/productos.html?categoria=${encodeURIComponent(categoria)}`;
}

// ── CARRITO PANEL ─────────────────────────────────────────────────────────────
function abrirCarrito() {
  const overlay = document.getElementById('overlay-carrito');
  if (overlay) { overlay.classList.add('activo'); renderizarCarrito(); }
}

function cerrarCarrito() {
  const overlay = document.getElementById('overlay-carrito');
  if (overlay) overlay.classList.remove('activo');
}

// ── INICIALIZACIÓN ────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  actualizarBadgeCarrito();
  cargarDivisas();

  // Cerrar carrito al hacer click fuera
  const overlay = document.getElementById('overlay-carrito');
  if (overlay) {
    overlay.addEventListener('click', e => {
      if (e.target === overlay) cerrarCarrito();
    });
  }
});
