// =====================================================================
// register.js: registro de un usuario nuevo
// =====================================================================

document.getElementById("form-registro").addEventListener("submit", (evento) => {
    evento.preventDefault();

    const datos = {
        nombre: document.getElementById("nombre").value.trim(),
        email: document.getElementById("email").value.trim(),
        direccion: document.getElementById("direccion").value.trim(),
        contrasena: document.getElementById("contrasena").value
    };
    const repetir = document.getElementById("repetir").value;
    const mensaje = document.getElementById("mensaje");
    const boton = document.getElementById("boton-registrar");

    // Validaciones en el cliente, antes de llamar a la API
    if (!datos.nombre || !datos.email || !datos.direccion) {
        mostrarMensaje(mensaje, "Completá todos los campos");
        return;
    }
    if (datos.contrasena !== repetir) {
        mostrarMensaje(mensaje, "Las contraseñas no coinciden");
        return;
    }

    boton.disabled = true;
    mostrarMensaje(mensaje, "Creando la cuenta...", "info");

    fetch(apiURL + "/registerUsuario", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(datos)
    })
        .then(handleResponse)
        .then(() => {
            mostrarMensaje(mensaje, "¡Cuenta creada! Te llevamos al inicio de sesión...", "ok");
            setTimeout(() => window.location.href = "login.html", 1500);
        })
        .catch(error => {
            mostrarMensaje(mensaje, error.message || "No se pudo crear la cuenta");
            boton.disabled = false;
        });
});
