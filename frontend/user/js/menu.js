// =====================================================================
// menu.js: muestra el menú de un comercio agrupado por categoría
// La página se abre como menu.html?comercio=1
// =====================================================================

// Lee el id del comercio desde la URL
const idComercio = Number(new URLSearchParams(window.location.search).get("comercio"));

function cargarMenu() {
    const mensaje = document.getElementById("mensaje");

    if (!idComercio) {
        mostrarMensaje(mensaje, "No se indicó el comercio.");
        return;
    }

    api(`/comercios/${idComercio}/menu`)
        .then(menu => {
            document.getElementById("nombre-comercio").textContent = menu.nombre_del_comercio;
            document.getElementById("datos-comercio").textContent = `📍 ${menu.direccion} · ${menu.descripcion || ""}`;
            document.title = `${menu.nombre_del_comercio} - Pedidos UPSO`;

            if (menu.categorias.length === 0) {
                mostrarMensaje(mensaje, "Este comercio todavía no cargó platos.", "info");
                return;
            }

            document.getElementById("menu").innerHTML = menu.categorias.map(categoria => `
                <div class="tarjeta">
                    <h2>${escapeHTML(categoria.nombre)}</h2>
                    ${categoria.platos.map(dibujarPlato).join("")}
                </div>
            `).join("");

            // El carrito (carrito.js) necesita saber de qué comercio es
            prepararCarrito(idComercio, menu.nombre_del_comercio);
        })
        .catch(error => mostrarMensaje(mensaje, error.message || "No se pudo cargar el menú"));
}

function dibujarPlato(plato) {
    // Los datos del plato viajan en atributos data-* del botón
    return `
        <div class="plato">
            <div>
                <strong>${escapeHTML(plato.nombre)}</strong>
                <div class="suave">${escapeHTML(plato.descripcion)}</div>
                <div class="suave">
                    ${estrellas(plato.calificacion_promedio)}
                    · <a href="#" onclick="verComentarios(event, ${plato.id})">Ver opiniones</a>
                </div>
                <div id="comentarios-${plato.id}"></div>
            </div>
            <div style="text-align: right;">
                <div class="precio">${formatoPrecio(plato.precio)}</div>
                <button class="boton-chico" style="margin-top: 0.4rem;"
                        onclick="agregarAlCarrito(${plato.id}, this.dataset.nombre, ${plato.precio})"
                        data-nombre="${escapeHTML(plato.nombre)}">Agregar</button>
            </div>
        </div>
    `;
}

// Muestra u oculta los comentarios de un plato
function verComentarios(evento, idPlato) {
    evento.preventDefault();
    const zona = document.getElementById(`comentarios-${idPlato}`);

    if (zona.innerHTML) {
        zona.innerHTML = ""; // si ya estaban visibles, se ocultan
        return;
    }

    api(`/platos/${idPlato}/comentarios`)
        .then(comentarios => {
            if (comentarios.length === 0) {
                zona.innerHTML = `<p class="suave">Todavía no hay opiniones.</p>`;
                return;
            }
            zona.innerHTML = comentarios.map(c => `
                <div class="comentario">
                    <strong>${escapeHTML(c.nombre_usuario)}</strong>
                    ${"★".repeat(c.calificacion)}${"☆".repeat(5 - c.calificacion)}
                    ${c.comentario ? `<div>${escapeHTML(c.comentario)}</div>` : ""}
                </div>
            `).join("");
        })
        .catch(error => zona.innerHTML = `<p class="mensaje error">${escapeHTML(error.message)}</p>`);
}

document.addEventListener("DOMContentLoaded", cargarMenu);
