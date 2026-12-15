// =====================================================================
// notificaciones.js: campanita con avisos de cambio de estado
// Consulta la API cada 10 segundos (polling).
// Se carga DESPUÉS de encabezado.js en las páginas del usuario.
// =====================================================================

function iniciarNotificaciones() {
    const sesionActual = obtenerSesion();
    const zona = document.getElementById("zona-notificaciones");
    if (!sesionActual || sesionActual.rol !== "usuario" || !zona) return;

    zona.innerHTML = `
        <button class="campanita" id="boton-campanita" title="Notificaciones">
            🔔<span class="contador" id="contador-notificaciones"></span>
        </button>
        <div class="panel-notificaciones" id="panel-notificaciones" hidden></div>
    `;

    document.getElementById("boton-campanita").addEventListener("click", abrirPanel);

    revisarNuevas();
    setInterval(revisarNuevas, 10000);
}

// Pide solo las no leídas y actualiza el número de la campanita
function revisarNuevas() {
    const sesionActual = obtenerSesion();
    api(`/notificaciones/${sesionActual.id}?no_leidas=1`)
        .then(nuevas => {
            document.getElementById("contador-notificaciones").textContent = nuevas.length || "";
        })
        .catch(() => { /* si falla, se reintenta en el próximo ciclo */ });
}

// Muestra las últimas notificaciones y las marca como leídas
function abrirPanel() {
    const sesionActual = obtenerSesion();
    const panel = document.getElementById("panel-notificaciones");

    if (!panel.hidden) {
        panel.hidden = true;
        return;
    }

    api(`/notificaciones/${sesionActual.id}`)
        .then(notificaciones => {
            const ultimas = notificaciones.slice(0, 8);
            panel.innerHTML = ultimas.length === 0
                ? `<p class="suave">No tenés notificaciones.</p>`
                : ultimas.map(n => `
                    <div class="notificacion ${n.leida ? "" : "nueva"}">
                        <a href="pedidos.html" style="color: inherit;">${escapeHTML(n.mensaje)}</a>
                        <div class="suave">${n.fecha_hora}</div>
                    </div>
                `).join("");
            panel.hidden = false;

            return api(`/notificaciones/${sesionActual.id}/leidas`, { method: "PUT" });
        })
        .then(() => {
            document.getElementById("contador-notificaciones").textContent = "";
        })
        .catch(error => {
            panel.innerHTML = `<p class="mensaje error">${escapeHTML(error.message)}</p>`;
            panel.hidden = false;
        });
}

document.addEventListener("DOMContentLoaded", iniciarNotificaciones);
