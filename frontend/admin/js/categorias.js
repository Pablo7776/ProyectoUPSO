// =====================================================================
// categorias.js (admin): listar, crear, renombrar y borrar categorías
// =====================================================================

const sesion = requerirSesion("administrador", "login.html");

function cargarCategorias() {
    const lista = document.getElementById("lista-categorias");

    api(`/mostrarCategorias/administrador:${sesion.id}`)
        .then(categorias => {
            if (categorias.length === 0) {
                lista.innerHTML = `<p class="mensaje info">Todavía no creaste categorías.</p>`;
                return;
            }
            lista.innerHTML = `
                <div class="tarjeta">
                    ${categorias.map(c => `
                        <div class="linea-carrito" id="categoria-${c.id}">
                            <span>${escapeHTML(c.nombre)}</span>
                            <span class="acciones" style="margin-top: 0;">
                                <button class="boton-chico boton-secundario"
                                        onclick="renombrarCategoria(${c.id}, this.dataset.nombre)"
                                        data-nombre="${escapeHTML(c.nombre)}">Renombrar</button>
                                <button class="boton-chico boton-peligro"
                                        onclick="borrarCategoria(${c.id}, this.dataset.nombre)"
                                        data-nombre="${escapeHTML(c.nombre)}">Borrar</button>
                            </span>
                        </div>
                    `).join("")}
                </div>
            `;
        })
        .catch(error => lista.innerHTML = `<p class="mensaje error">${escapeHTML(error.message)}</p>`);
}

function crearCategoria(evento) {
    evento.preventDefault();
    const campo = document.getElementById("nombre-categoria");
    const mensaje = document.getElementById("mensaje");

    api(`/nuevaCategoria/administrador:${sesion.id}`, {
        method: "POST",
        body: JSON.stringify({ nombre: campo.value.trim(), activo: true })
    })
        .then(() => {
            campo.value = "";
            mostrarMensaje(mensaje, "Categoría creada", "ok");
            cargarCategorias();
        })
        .catch(error => mostrarMensaje(mensaje, error.message));
}

function renombrarCategoria(id, nombreActual) {
    const nuevo = prompt("Nuevo nombre de la categoría:", nombreActual);
    if (!nuevo || nuevo.trim() === nombreActual) return;

    api(`/actualizarCategoria/categoria:${id}/administrador:${sesion.id}`, {
        method: "PUT",
        body: JSON.stringify({ nombre: nuevo.trim(), activo: true })
    })
        .then(cargarCategorias)
        .catch(error => mostrarMensaje(document.getElementById("mensaje"), error.message));
}

function borrarCategoria(id, nombre) {
    if (!confirm(`¿Borrar la categoría "${nombre}"? Sus platos dejan de verse en el menú.`)) return;

    api(`/borrarCategoria/categoria:${id}/administrador:${sesion.id}`, { method: "PUT" })
        .then(cargarCategorias)
        .catch(error => mostrarMensaje(document.getElementById("mensaje"), error.message));
}

if (sesion) {
    document.getElementById("form-categoria").addEventListener("submit", crearCategoria);
    document.addEventListener("DOMContentLoaded", cargarCategorias);
}
