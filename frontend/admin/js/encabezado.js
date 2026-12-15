// =====================================================================
// encabezado.js (admin): barra superior del panel del administrador
// =====================================================================

function dibujarEncabezado() {
    const sesion = obtenerSesion();
    const encabezado = document.getElementById("encabezado");
    encabezado.className = "encabezado";

    let enlaces;
    if (sesion && sesion.rol === "administrador") {
        enlaces = `
            <a href="pedidos.html">Pedidos</a>
            <a href="platos.html">Platos</a>
            <a href="categorias.html">Categorías</a>
            <span>${escapeHTML(sesion.nombre_comercio)}</span>
            <a href="#" id="salir">Salir</a>
        `;
    } else {
        enlaces = `
            <a href="login.html">Ingresar</a>
            <a href="register.html">Registrar comercio</a>
        `;
    }

    encabezado.innerHTML = `
        <a href="pedidos.html" class="marca">🍽️ Panel del comercio</a>
        <nav class="navegacion">${enlaces}</nav>
    `;

    const salir = document.getElementById("salir");
    if (salir) {
        salir.addEventListener("click", (evento) => {
            evento.preventDefault();
            cerrarSesion();
            window.location.href = "login.html";
        });
    }
}

document.addEventListener("DOMContentLoaded", dibujarEncabezado);
