// =====================================================================
// register.js (admin): registro de un comercio nuevo
// =====================================================================

document.getElementById("form-registro").addEventListener("submit", (evento) => {
    evento.preventDefault();

    const datos = {
        nombre_del_comercio: document.getElementById("nombre-comercio").value.trim(),
        descripcion: document.getElementById("descripcion").value.trim(),
        direccion: document.getElementById("direccion").value.trim(),
        nombre: document.getElementById("nombre").value.trim(),
        email: document.getElementById("email").value.trim(),
        contrasena: document.getElementById("contrasena").value,
        imagen: ""
    };
    const repetir = document.getElementById("repetir").value;
    const mensaje = document.getElementById("mensaje");
    const boton = document.getElementById("boton-registrar");

    if (datos.contrasena !== repetir) {
        mostrarMensaje(mensaje, "Las contraseñas no coinciden");
        return;
    }

    boton.disabled = true;

    fetch(apiURL + "/registerAdministrador", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(datos)
    })
        .then(handleResponse)
        .then(() => {
            mostrarMensaje(mensaje, "¡Comercio registrado! Te llevamos al inicio de sesión...", "ok");
            setTimeout(() => window.location.href = "login.html", 1500);
        })
        .catch(error => {
            mostrarMensaje(mensaje, error.message || "No se pudo registrar el comercio");
            boton.disabled = false;
        });
});
