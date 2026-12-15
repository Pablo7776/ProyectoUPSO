// =====================================================================
// historial.js: pedidos terminados y calificación de platos
// =====================================================================

const sesion = requerirSesion("usuario", "login.html");

function cargarHistorial() {
    const lista = document.getElementById("lista-historial");
    const mensaje = document.getElementById("mensaje");

    api(`/pedidos/${sesion.id}/historial`)
        .then(pedidos => {
            if (pedidos.length === 0) {
                mostrarMensaje(mensaje, "Todavía no tenés pedidos terminados.", "info");
                return;
            }
            lista.innerHTML = pedidos.map(dibujarPedido).join("");
        })
        .catch(error => mostrarMensaje(mensaje, error.message || "No se pudo cargar el historial"));
}

function dibujarPedido(pedido) {
    const entregado = pedido.estado === "entregado";

    return `
        <article class="tarjeta">
            <h2>Pedido #${pedido.id_pedido} · ${escapeHTML(pedido.nombre_comercio)}</h2>
            <p>
                <span class="estado estado-${pedido.estado}">${pedido.estado}</span>
                <span class="suave"> · ${pedido.fecha_hora} · ${pedido.metodo_pago}</span>
            </p>
            ${pedido.platos.map(plato => `
                <div class="linea-carrito">
                    <span>${plato.cantidad} × ${escapeHTML(plato.nombre)}</span>
                    <span>
                        ${formatoPrecio(plato.subtotal)}
                        ${entregado ? `<button class="boton-chico boton-secundario"
                            onclick="mostrarFormularioCalificar(${pedido.id_pedido}, ${plato.id_plato})">Calificar</button>` : ""}
                    </span>
                </div>
                <div id="calificar-${pedido.id_pedido}-${plato.id_plato}"></div>
            `).join("")}
            <p class="total">Total: ${formatoPrecio(pedido.precio_total)}</p>
        </article>
    `;
}

function mostrarFormularioCalificar(idPedido, idPlato) {
    const zona = document.getElementById(`calificar-${idPedido}-${idPlato}`);
    zona.innerHTML = `
        <form class="tarjeta" onsubmit="enviarCalificacion(event, ${idPedido}, ${idPlato})">
            <label>Calificación</label>
            <select id="nota-${idPedido}-${idPlato}">
                <option value="5">★★★★★ Excelente</option>
                <option value="4">★★★★☆ Muy bueno</option>
                <option value="3">★★★☆☆ Bueno</option>
                <option value="2">★★☆☆☆ Regular</option>
                <option value="1">★☆☆☆☆ Malo</option>
            </select>
            <label>Comentario (opcional)</label>
            <textarea id="texto-${idPedido}-${idPlato}" maxlength="500" rows="2"></textarea>
            <div class="acciones">
                <button type="submit">Enviar</button>
                <button type="button" class="boton-secundario" onclick="this.closest('form').remove()">Cancelar</button>
            </div>
            <p id="mensaje-${idPedido}-${idPlato}" class="mensaje"></p>
        </form>
    `;
}

function enviarCalificacion(evento, idPedido, idPlato) {
    evento.preventDefault();
    const mensaje = document.getElementById(`mensaje-${idPedido}-${idPlato}`);
    const texto = document.getElementById(`texto-${idPedido}-${idPlato}`).value.trim();

    const datos = {
        calificacion: Number(document.getElementById(`nota-${idPedido}-${idPlato}`).value),
        comentario: texto || null
        // el id del usuario NO se manda: la API lo toma del token
    };

    api(`/platos/${idPlato}/comentarios`, { method: "POST", body: JSON.stringify(datos) })
        .then(() => {
            document.getElementById(`calificar-${idPedido}-${idPlato}`).innerHTML =
                `<p class="mensaje ok">¡Gracias por tu opinión!</p>`;
        })
        .catch(error => mostrarMensaje(mensaje, error.message || "No se pudo enviar la calificación"));
}

if (sesion) {
    document.addEventListener("DOMContentLoaded", cargarHistorial);
}
