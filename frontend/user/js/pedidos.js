// =====================================================================
// pedidos.js: pedidos en curso del usuario (ver estado, modificar,
// cancelar y pagar con tarjeta)
// =====================================================================

const sesion = requerirSesion("usuario", "login.html");

// Clase CSS según el estado: "en preparación" -> "estado-en-preparacion"
function claseEstado(estado) {
    return "estado estado-" + estado.normalize("NFD").replace(/[̀-ͯ]/g, "").replace(" ", "-");
}

function cargarPedidos() {
    const lista = document.getElementById("lista-pedidos");
    const mensaje = document.getElementById("mensaje");

    api(`/pedidos/${sesion.id}`)
        .then(pedidos => {
            // En esta página solo se muestran los que todavía no terminaron
            const enCurso = pedidos.filter(p => p.estado !== "entregado" && p.estado !== "cancelado");

            if (enCurso.length === 0) {
                lista.innerHTML = "";
                mostrarMensaje(mensaje, "No tenés pedidos en curso. ¡Pedí algo desde Comercios!", "info");
                return;
            }
            mostrarMensaje(mensaje, "");
            lista.innerHTML = enCurso.map(dibujarPedido).join("");
        })
        .catch(error => mostrarMensaje(mensaje, error.message || "No se pudieron cargar los pedidos"));
}

function dibujarPedido(pedido) {
    const puedeModificar = pedido.estado === "pendiente" && !pedido.pagado;
    const puedeCancelar = pedido.estado === "pendiente";
    const puedePagar = pedido.metodo_pago === "tarjeta" && !pedido.pagado;

    const textoPago = pedido.pagado
        ? `✅ Pagado (${pedido.metodo_pago})`
        : (pedido.metodo_pago === "tarjeta" ? "💳 Pendiente de pago" : `💵 Se paga al recibir (${pedido.metodo_pago})`);

    return `
        <article class="tarjeta" id="pedido-${pedido.id_pedido}">
            <h2>Pedido #${pedido.id_pedido} · ${escapeHTML(pedido.nombre_comercio)}</h2>
            <p>
                <span class="${claseEstado(pedido.estado)}">${pedido.estado}</span>
                <span class="suave"> · ${pedido.fecha_hora}</span>
            </p>

            <div id="platos-${pedido.id_pedido}">
                ${pedido.platos.map(p => `
                    <div class="linea-carrito">
                        <span>${p.cantidad} × ${escapeHTML(p.nombre)}</span>
                        <span>${formatoPrecio(p.subtotal)}</span>
                    </div>
                `).join("")}
            </div>

            <p class="total">Total: ${formatoPrecio(pedido.precio_total)}</p>
            <p class="suave">${textoPago} · Entrega en ${escapeHTML(pedido.direccion_entrega)}</p>

            <div class="acciones">
                ${puedePagar ? `<button onclick="mostrarFormularioPago(${pedido.id_pedido})">Pagar con tarjeta</button>` : ""}
                ${puedeModificar ? `<button class="boton-secundario" onclick="modificarPedido(${pedido.id_pedido})">Modificar</button>` : ""}
                ${puedeCancelar ? `<button class="boton-peligro" onclick="cancelarPedido(${pedido.id_pedido})">Cancelar</button>` : ""}
            </div>
            <div id="zona-${pedido.id_pedido}"></div>
            <p id="mensaje-${pedido.id_pedido}" class="mensaje"></p>
        </article>
    `;
}

// ---------------------------------------------------------------------
// Cancelar
// ---------------------------------------------------------------------
function cancelarPedido(idPedido) {
    if (!confirm(`¿Seguro que querés cancelar el pedido #${idPedido}?`)) return;

    api(`/pedidos/${sesion.id}/${idPedido}/cancelar`, { method: "PUT" })
        .then(() => cargarPedidos())
        .catch(error => mostrarMensaje(document.getElementById(`mensaje-${idPedido}`), error.message));
}

// ---------------------------------------------------------------------
// Pagar con tarjeta
// ---------------------------------------------------------------------
function mostrarFormularioPago(idPedido) {
    detenerActualizacion(); // para que no se borre el formulario mientras se completa
    document.getElementById(`zona-${idPedido}`).innerHTML = `
        <form class="tarjeta" style="margin-top: 0.75rem;" onsubmit="pagarPedido(event, ${idPedido})">
            <label>Número de tarjeta</label>
            <input id="numero-${idPedido}" inputmode="numeric" maxlength="19" placeholder="4111 1111 1111 1111" required>
            <label>Vencimiento (MM/AA)</label>
            <input id="vencimiento-${idPedido}" maxlength="5" placeholder="12/28" required>
            <label>CVV</label>
            <input id="cvv-${idPedido}" inputmode="numeric" maxlength="3" placeholder="123" required>
            <div class="acciones">
                <button type="submit">Pagar</button>
                <button type="button" class="boton-secundario" onclick="cargarPedidos(); iniciarActualizacion();">Volver</button>
            </div>
            <p class="suave">Pago simulado: los datos de la tarjeta no se guardan.</p>
        </form>
    `;
}

function pagarPedido(evento, idPedido) {
    evento.preventDefault();
    const datos = {
        numero_tarjeta: document.getElementById(`numero-${idPedido}`).value,
        vencimiento: document.getElementById(`vencimiento-${idPedido}`).value,
        cvv: document.getElementById(`cvv-${idPedido}`).value
    };

    api(`/pedidos/${sesion.id}/${idPedido}/pagar`, { method: "PUT", body: JSON.stringify(datos) })
        .then(() => {
            cargarPedidos();
            iniciarActualizacion();
        })
        .catch(error => mostrarMensaje(document.getElementById(`mensaje-${idPedido}`), error.message));
}

// ---------------------------------------------------------------------
// Modificar: se pueden cambiar las cantidades (0 = quitar el plato)
// ---------------------------------------------------------------------
function modificarPedido(idPedido) {
    detenerActualizacion();

    api(`/pedidos/${sesion.id}/${idPedido}`)
        .then(pedido => {
            document.getElementById(`zona-${idPedido}`).innerHTML = `
                <form class="tarjeta" style="margin-top: 0.75rem;" onsubmit="guardarModificacion(event, ${idPedido})">
                    <p class="suave">Cambiá las cantidades (poné 0 para quitar un plato).</p>
                    ${pedido.platos.map(p => `
                        <div class="linea-carrito">
                            <span>${escapeHTML(p.nombre)}</span>
                            <input type="number" min="0" max="50" value="${p.cantidad}" style="width: 5rem;"
                                   data-id-plato="${p.id_plato}" class="cantidad-${idPedido}">
                        </div>
                    `).join("")}
                    <label>Forma de pago</label>
                    <select id="pago-${idPedido}">
                        ${["tarjeta", "efectivo", "otro"].map(m =>
                            `<option value="${m}" ${m === pedido.metodo_pago ? "selected" : ""}>${m}</option>`).join("")}
                    </select>
                    <div class="acciones">
                        <button type="submit">Guardar cambios</button>
                        <button type="button" class="boton-secundario" onclick="cargarPedidos(); iniciarActualizacion();">Volver</button>
                    </div>
                </form>
            `;
        })
        .catch(error => mostrarMensaje(document.getElementById(`mensaje-${idPedido}`), error.message));
}

function guardarModificacion(evento, idPedido) {
    evento.preventDefault();

    const platos = [...document.querySelectorAll(`.cantidad-${idPedido}`)]
        .map(input => ({ id_plato: Number(input.dataset.idPlato), cantidad: Number(input.value) }))
        .filter(p => p.cantidad > 0);

    if (platos.length === 0) {
        mostrarMensaje(document.getElementById(`mensaje-${idPedido}`),
            "El pedido tiene que tener al menos un plato. Si no lo querés, cancelalo.");
        return;
    }

    const datos = { metodo_pago: document.getElementById(`pago-${idPedido}`).value, platos };

    api(`/pedidos/${sesion.id}/${idPedido}`, { method: "PUT", body: JSON.stringify(datos) })
        .then(() => {
            cargarPedidos();
            iniciarActualizacion();
        })
        .catch(error => mostrarMensaje(document.getElementById(`mensaje-${idPedido}`), error.message));
}

// ---------------------------------------------------------------------
// Actualización automática del estado (polling)
// ---------------------------------------------------------------------
let temporizador = null;

function iniciarActualizacion() {
    detenerActualizacion();
    temporizador = setInterval(cargarPedidos, 15000);
}

function detenerActualizacion() {
    clearInterval(temporizador);
}

if (sesion) {
    document.addEventListener("DOMContentLoaded", () => {
        cargarPedidos();
        iniciarActualizacion();
    });
}
