// =====================================================================
// comercios.js: lista de comercios (página pública)
// =====================================================================

function cargarComercios() {
    const lista = document.getElementById("lista-comercios");
    const mensaje = document.getElementById("mensaje");

    api("/mostrarComercios")
        .then(comercios => {
            if (comercios.length === 0) {
                mostrarMensaje(mensaje, "Todavía no hay comercios registrados.", "info");
                return;
            }

            lista.innerHTML = comercios.map(comercio => `
                <article class="tarjeta">
                    <h2>${escapeHTML(comercio.nombre_del_comercio)}</h2>
                    <p>${escapeHTML(comercio.descripcion)}</p>
                    <p class="suave">📍 ${escapeHTML(comercio.direccion)}</p>
                    <p class="suave">${estrellas(comercio.calificacion_promedio)}</p>
                    <a class="boton" href="menu.html?comercio=${comercio.id_administrador}">Ver menú</a>
                </article>
            `).join("");
        })
        .catch(error => mostrarMensaje(mensaje, error.message || "No se pudieron cargar los comercios"));
}

document.addEventListener("DOMContentLoaded", cargarComercios);
