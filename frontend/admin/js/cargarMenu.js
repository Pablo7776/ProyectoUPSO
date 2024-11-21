document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("menu-form");
    const messageElement = document.getElementById("message");

    form.addEventListener("submit", (event) => {
        event.preventDefault(); // Evita que la página se recargue

        const plato = document.getElementById("nombre").value.trim();
        const descripcion = document.getElementById("descripcion").value.trim();
        const precio = parseInt(document.getElementById("precio").value.trim(), 10);
        const categoria = document.getElementById("categoria").value;

        const token = localStorage.getItem("token"); // Asegúrate de tener un token válido
        if (!token) {
            messageElement.textContent = "No estás autenticado. Por favor, inicia sesión.";
            return;
        }

        // Validación adicional
        if (!categoria) {
            messageElement.textContent = "Por favor, selecciona una categoría.";
            return;
        }

        if (isNaN(precio) || precio < 0) {
            messageElement.textContent = "El precio debe ser un número entero positivo.";
            return;
        }

        const data = {
            plato,
            descripcion,
            precio,
            categoria,
        };

        console.log(data);
        fetch(`${apiURL}/menuNuevo`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "x-access-token": token,
            },
            body: JSON.stringify(data),
        })
            .then((response) => {
                if (!response.ok) {
                    throw new Error("No se pudo cargar el menú. Verifica los datos.");
                }
                return response.json();
            })
            .then((result) => {
                messageElement.textContent = "Menú cargado correctamente.";
                messageElement.classList.add("success");
                form.reset();
            })
            .catch((error) => {
                messageElement.textContent = error.message || "Error al cargar el menú.";
                messageElement.classList.add("error");
            });
    });
});
