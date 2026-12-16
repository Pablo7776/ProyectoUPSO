// =====================================================================
// common.js: funciones que usan TODAS las páginas del frontend
// =====================================================================

const apiURL = "http://localhost:5000";


// ---------------------------------------------------------------------
// Respuestas de la API (basado en el ejemplo de la cátedra)
// ---------------------------------------------------------------------
function handleResponse(response) {
    if (!response.ok) {
        // Se rechaza la promesa con el mensaje de la API y el código HTTP
        return response.json()
            .catch(() => ({}))
            .then(info => Promise.reject({ status: response.status, message: info.message }));
    }
    return response.json();
}


// ---------------------------------------------------------------------
// Sesión: se guarda en localStorage al hacer login
// ---------------------------------------------------------------------
function guardarSesion(datos) {
    localStorage.setItem("sesion", JSON.stringify(datos));
}

function obtenerSesion() {
    const texto = localStorage.getItem("sesion");
    return texto ? JSON.parse(texto) : null;
}

function cerrarSesion() {
    localStorage.removeItem("sesion");
}

// Si no hay sesión del rol indicado, se redirige al login
function requerirSesion(rol, paginaLogin) {
    const sesion = obtenerSesion();
    if (!sesion || sesion.rol !== rol) {
        window.location.href = paginaLogin;
        return null;
    }
    return sesion;
}


// ---------------------------------------------------------------------
// api(): fetch a la API agregando el token automáticamente
// ---------------------------------------------------------------------
function api(ruta, opciones = {}) {
    const sesion = obtenerSesion();
    const headers = { "Content-Type": "application/json", ...(opciones.headers || {}) };
    if (sesion) {
        headers["x-access-token"] = sesion.token;
    }

    return fetch(apiURL + ruta, { ...opciones, headers })
        .then(handleResponse)
        .catch(error => {
            if (error.message === "Failed to fetch" || error instanceof TypeError) {
                return Promise.reject({ message: "No se pudo conectar con el servidor. ¿Está corriendo la API?" });
            }
            // Token vencido o inválido: se cierra la sesión (una sola vez)
            if (error.status === 401 && sesion && !window.sesionVencida) {
                window.sesionVencida = true;
                cerrarSesion();
                alert("Tu sesión venció. Volvé a iniciar sesión.");
                window.location.href = "login.html";
            }
            return Promise.reject(error);
        });
}


// ---------------------------------------------------------------------
// Utilidades para mostrar datos
// ---------------------------------------------------------------------

// Evita que un texto escrito por un usuario se interprete como HTML (XSS)
function escapeHTML(texto) {
    return String(texto ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

function formatoPrecio(numero) {
    return "$" + Number(numero).toLocaleString("es-AR", { minimumFractionDigits: 0, maximumFractionDigits: 2 });
}

function mostrarMensaje(elemento, texto, tipo = "error") {
    elemento.textContent = texto;
    elemento.className = "mensaje " + tipo;
}

function estrellas(promedio) {
    if (promedio === null || promedio === undefined) return "Sin calificaciones";
    const llenas = Math.round(promedio);
    return "★".repeat(llenas) + "☆".repeat(5 - llenas) + ` (${Number(promedio).toFixed(1)})`;
}
