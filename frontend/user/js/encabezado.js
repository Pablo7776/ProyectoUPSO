// =====================================================================
// encabezado.js: dibuja la barra superior en todas las páginas del usuario
// Cada página tiene un <header id="encabezado"></header> vacío.
// =====================================================================

function dibujarEncabezado() {
    const sesion = obtenerSesion();
    const encabezado = document.getElementById("encabezado");
    encabezado.className = "encabezado";

    let enlaces = `<a href="comercios.html">Comercios</a>`;

    if (sesion && sesion.rol === "usuario") {
        enlaces += `
            <a href="pedidos.html">Mis pedidos</a>
            <a href="historial.html">Historial</a>
            <span id="zona-notificaciones"></span>
            <span>Hola, ${escapeHTML(sesion.nombre)}</span>
            <a href="#" id="salir">Salir</a>
        `;
    } else {
        enlaces += `
            <a href="login.html">Ingresar</a>
            <a href="register.html">Crear cuenta</a>
        `;
    }

    encabezado.innerHTML = `
        <a href="comercios.html" class="marca">🍽️ Pedidos UPSO</a>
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
