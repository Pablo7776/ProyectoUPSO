// =====================================================================
// platos.js (admin): listar, crear, editar y borrar platos
// =====================================================================

const sesion = requerirSesion("administrador", "login.html");

let categorias = [];      // se cargan una vez para el <select> y para mostrar nombres
let platos = [];          // los platos cargados, para poder editarlos por id
let idEditando = null;    // null = creando un plato nuevo; un número = editando ese plato

function cargarTodo() {
    // Primero las categorías (el formulario las necesita), después los platos
    api(`/mostrarCategorias/administrador:${sesion.id}`)
        .then(lista => {
            categorias = lista;
            const select = document.getElementById("categoria");

            if (categorias.length === 0) {
                select.innerHTML = `<option value="">Primero creá una categoría</option>`;
                document.getElementById("boton-guardar").disabled = true;
            } else {
                select.innerHTML = categorias.map(c =>
                    `<option value="${c.id}">${escapeHTML(c.nombre)}</option>`).join("");
            }
            return cargarPlatos();
        })
        .catch(error => mostrarMensaje(document.getElementById("mensaje"), error.message));
}

function cargarPlatos() {
    const zona = document.getElementById("lista-platos");

    return api(`/platos/administrador:${sesion.id}`)
        .then(lista => {
            platos = lista;
            if (platos.length === 0) {
                zona.innerHTML = `<p class="mensaje info">Todavía no cargaste platos.</p>`;
                return;
            }

            zona.innerHTML = `<div class="tarjeta">${platos.map(plato => {
                const categoria = categorias.find(c => c.id === plato.id_categoria);
                return `
                    <div class="plato">
                        <div>
                            <strong>${escapeHTML(plato.nombre)}</strong>
                            <div class="suave">${escapeHTML(plato.descripcion)}</div>
                            <div class="suave">
                                ${categoria ? escapeHTML(categoria.nombre) : "Sin categoría activa"}
                                · ${estrellas(plato.calificacion_promedio)}
                            </div>
                        </div>
                        <div style="text-align: right;">
                            <div class="precio">${formatoPrecio(plato.precio)}</div>
                            <div class="acciones" style="justify-content: flex-end;">
                                <button class="boton-chico boton-secundario" onclick="editarPlato(${plato.id})">Editar</button>
                                <button class="boton-chico boton-peligro" onclick="borrarPlato(${plato.id})">Borrar</button>
                            </div>
                        </div>
                    </div>
                `;
            }).join("")}</div>`;
        });
}

// Pasa el formulario a modo "editar" con los datos del plato
function editarPlato(id) {
    const plato = platos.find(p => p.id === id);
    idEditando = id;
    document.getElementById("titulo-form").textContent = "Editar plato";
    document.getElementById("nombre").value = plato.nombre;
    document.getElementById("descripcion").value = plato.descripcion;
    document.getElementById("precio").value = plato.precio;
    document.getElementById("categoria").value = plato.id_categoria;
    document.getElementById("boton-guardar").textContent = "Guardar cambios";
    document.getElementById("boton-cancelar").hidden = false;
    document.getElementById("nombre").focus();
}

function limpiarFormulario() {
    idEditando = null;
    document.getElementById("form-plato").reset();
    document.getElementById("titulo-form").textContent = "Nuevo plato";
    document.getElementById("boton-guardar").textContent = "Crear plato";
    document.getElementById("boton-cancelar").hidden = true;
}

function guardarPlato(evento) {
    evento.preventDefault();
    const mensaje = document.getElementById("mensaje");

    const datos = {
        nombre: document.getElementById("nombre").value.trim(),
        descripcion: document.getElementById("descripcion").value.trim(),
        precio: Number(document.getElementById("precio").value),
        id_categoria: Number(document.getElementById("categoria").value),
        imagen: null,
        calificacion_promedio: null
    };

    // El mismo formulario crea (POST) o edita (PUT) según idEditando
    const peticion = idEditando === null
        ? api(`/nuevoPlato/administrador:${sesion.id}`, { method: "POST", body: JSON.stringify(datos) })
        : api(`/actualizarPlato/plato:${idEditando}/administrador:${sesion.id}`, { method: "PUT", body: JSON.stringify(datos) });

    peticion
        .then(() => {
            mostrarMensaje(mensaje, idEditando === null ? "Plato creado" : "Cambios guardados", "ok");
            limpiarFormulario();
            cargarPlatos();
        })
        .catch(error => mostrarMensaje(mensaje, error.message));
}

function borrarPlato(id) {
    if (!confirm("¿Borrar este plato? Deja de aparecer en el menú.")) return;

    api(`/borrarPlato/plato:${id}/administrador:${sesion.id}`, { method: "PUT" })
        .then(cargarPlatos)
        .catch(error => mostrarMensaje(document.getElementById("mensaje"), error.message));
}

if (sesion) {
    document.getElementById("form-plato").addEventListener("submit", guardarPlato);
    document.getElementById("boton-cancelar").addEventListener("click", limpiarFormulario);
    document.addEventListener("DOMContentLoaded", cargarTodo);
}
