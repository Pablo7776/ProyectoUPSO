document.addEventListener("DOMContentLoaded", () => {
    const nombre = localStorage.getItem("nombre");
    if (nombre) {
        // Mostrar el nombre del usuario
        userInfo.innerHTML = `<span>Bienvenido, ${nombre}</span>`;
    } else {
        // Si no hay usuario, mostrar el enlace para iniciar sesión
        loginLink.style.display = "block";
    }
});