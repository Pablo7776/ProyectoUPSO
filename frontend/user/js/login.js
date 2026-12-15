// =====================================================================
// login.js: inicio de sesión del usuario
// =====================================================================

document.getElementById("form-login").addEventListener("submit", (evento) => {
    evento.preventDefault(); // evita que el formulario recargue la página

    const email = document.getElementById("email").value.trim();
    const contrasena = document.getElementById("contrasena").value;
    const mensaje = document.getElementById("mensaje");
    const boton = document.getElementById("boton-ingresar");

    // Basic Auth: "email:contraseña" codificado en Base64
    const credenciales = btoa(`${email}:${contrasena}`);

    boton.disabled = true;
    mostrarMensaje(mensaje, "Ingresando...", "info");

    fetch(apiURL + "/loginUsuario", {
        method: "POST",
        headers: { "Authorization": `Basic ${credenciales}` }
    })
        .then(handleResponse)
        .then(datos => {
            guardarSesion({
                token: datos.token,
                id: datos.id_usuario,
                nombre: datos.nombre,
                rol: "usuario"
            });
            window.location.href = "comercios.html";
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
