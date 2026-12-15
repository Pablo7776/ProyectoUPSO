// =====================================================================
// login.js (admin): inicio de sesión del administrador
// =====================================================================

document.getElementById("form-login").addEventListener("submit", (evento) => {
    evento.preventDefault();

    const email = document.getElementById("email").value.trim();
    const contrasena = document.getElementById("contrasena").value;
    const mensaje = document.getElementById("mensaje");
    const boton = document.getElementById("boton-ingresar");

    boton.disabled = true;
    mostrarMensaje(mensaje, "Ingresando...", "info");

    fetch(apiURL + "/loginAdministrador", {
        method: "POST",
        headers: { "Authorization": "Basic " + btoa(`${email}:${contrasena}`) }
    })
        .then(handleResponse)
        .then(datos => {
            guardarSesion({
                token: datos.token,
                id: datos.id_administrador,
                nombre: datos.nombre,
                nombre_comercio: datos.nombre_del_comercio,
                rol: "administrador"
            });
            window.location.href = "pedidos.html";
        })
        .catch(error => {
            const texto = error.status === 401
                ? "Email o contraseña incorrectos"
                : (error.message || "No se pudo conectar con el servidor");
            mostrarMensaje(mensaje, texto, "error");
        })
        .finally(() => {
            boton.disabled = false;
        });
});
