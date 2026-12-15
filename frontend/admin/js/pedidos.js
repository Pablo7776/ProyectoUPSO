// =====================================================================
// pedidos.js (admin): pedidos de todos los usuarios al comercio
// y cambio de estado
// =====================================================================

const sesion = requerirSesion("administrador", "login.html");

// El mismo mapa de transiciones que el backend, para mostrar solo los botones válidos.
// (El backend valida igual: esto es para no ofrecer opciones imposibles.)
const SIGUIENTES = {
    "pendiente": ["en preparación", "cancelado"],
    "en preparación": ["enviado"],
    "enviado": ["entregado"],
    "entregado": [],
    "cancelado": []
};

const TEXTO_BOTON = {
    "en preparación": "Preparar",
    "enviado": "Marcar enviado",
    "entregado": "Marcar entregado",
    "cancelado": "Rechazar"
};

function claseEstado(estado) {
    return "estado estado-" + estado.normalize("NFD").replace(/[̀-ͯ]/g, "").replace(" ", "-");
}

function cargarPedidos() {
    const filtro = document.getElementById("filtro-estado").value;
    const lista = document.getElementById("lista-pedidos");
    const mensaje = document.getElementById("mensaje");

    // "activos" se filtra acá; los demás valores se piden filtrados a la API (?estado=)
    const consulta = (filtro && filtro !== "activos") ? `?estado=${encodeURIComponent(filtro)}` : "";

    api(`/administradores/${sesion.id}/pedidos${consulta}`)
        .then(pedidos => {
            if (filtro === "activos") {
                pedidos = pedidos.filter(p => SIGUIENTES[p.estado].length > 0);
            }
            if (pedidos.length === 0) {
                lista.innerHTML = "";
                mostrarMensaje(mensaje, "No hay pedidos para mostrar.", "info");
                return;
            }
            mostrarMensaje(mensaje, "");
            lista.innerHTML = pedidos.map(dibujarPedido).join("");
        })
        .catch(error => mostrarMensaje(mensaje, error.message || "No se pudieron cargar los pedidos"));
}

function dibujarPedido(pedido) {
    const botones = SIGUIENTES[pedido.estado].map(estado => `
        <button class="${estado === "cancelado" ? "boton-peligro" : ""}"
                onclick="cambiarEstado(${pedido.id_pedido}, '${estado}')">${TEXTO_BOTON[estado]}</button>
    `).join("");

    return `
        <article class="tarjeta">
            <h2>Pedido #${pedido.id_pedido} · ${escapeHTML(pedido.nombre_usuario)}</h2>
            <p>
                <span class="${claseEstado(pedido.estado)}">${pedido.estado}</span>
                <span class="suave"> · ${pedido.fecha_hora}</span>
            </p>
            <p class="suave">📍 ${escapeHTML(pedido.direccion_entrega)}</p>

            ${pedido.platos.map(p => `
                <div class="linea-carrito">
                    <span>${p.cantidad} × ${escapeHTML(p.nombre)}</span>
                    <span>${formatoPrecio(p.subtotal)}</span>
                </div>
            `).join("")}

            <p class="total">Total: ${formatoPrecio(pedido.precio_total)}</p>
            <p class="suave">
                ${pedido.pagado ? "✅ Pagado" : "⏳ Sin pagar"} · ${pedido.metodo_pago}
                ${!pedido.pagado && pedido.metodo_pago !== "tarjeta" ? " (cobrar al entregar)" : ""}
            </p>

            ${botones ? `<div class="acciones">${botones}</div>` : ""}
            <p id="mensaje-${pedido.id_pedido}" class="mensaje"></p>
        </article>
    `;
}

function cambiarEstado(idPedido, nuevoEstado) {
    if (nuevoEstado === "cancelado" && !confirm(`¿Rechazar el pedido #${idPedido}?`)) return;

    api(`/administradores/${sesion.id}/pedidos/${idPedido}/estado`, {
        method: "PUT",
        body: JSON.stringify({ estado: nuevoEstado })
    })
        .then(cargarPedidos)
        .catch(error => mostrarMensaje(document.getElementById(`mensaje-${idPedido}`), error.message));
}

if (sesion) {
    document.getElementById("filtro-estado").addEventListener("change", cargarPedidos);
    document.addEventListener("DOMContentLoaded", () => {
        cargarPedidos();
        setInterval(cargarPedidos, 15000);
    });
}
