function AdministradorRegister() {



    // Obtener los valores ingresados en el formulario
    const nombre = document.getElementById('username').value.trim();
    const email = document.getElementById('email').value.trim();
    const contrasena = document.getElementById('password').value.trim();
    const nombre_del_comercio = document.getElementById('comercioname').value.trim();
    const direccion = document.getElementById('descripcion').value.trim();
    const imagen = document.getElementById('imagen').value.trim();
    const descripcion = document.getElementById('descripcion').value.trim();
    

    // Elemento para mostrar mensajes al usuario
    const messageElement = document.getElementById("message");
    messageElement.classList.remove('error', 'success');

    // Elementos para mostrar una animación de carga sobre el botón del formulario
    const submitBtn = document.getElementById('register-btn');
    const spinner = document.getElementById('loading-spinner');

    // Validación de campos
    if (!nombre || !email || !contrasena || !nombre_del_comercio) {
        messageElement.innerHTML = "Por favor, complete todos los campos.";
        messageElement.classList.add('error');
        return;
    }

    // Validación básica del formato del email
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
        messageElement.innerHTML = "Ingrese un correo electrónico válido.";
        messageElement.classList.add('error');
        return;
    }

    // Mostrar un mensaje de carga
    messageElement.innerHTML = "Registrando su cuenta...";
    spinner.style.display = 'inline-block'; // Mostrar el spinner
    submitBtn.disabled = true; // Desactivar el botón mientras se procesa la solicitud

    // Configuración de la solicitud
    const requestOptions = {
        method: 'POST',
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ nombre, email, contrasena, nombre_del_comercio, direccion, imagen, descripcion }) // Se incluye el rol para registrar un administrador
    };

    // Realizar la solicitud de creación de usuario
    fetch(apiURL + '/registerAdministrador', requestOptions) // Asegúrate de que `apiURL` esté definido correctamente
        .then(response => {
            if (!response.ok) {
                return response.json().then(err => {
                    throw new Error(err.message || "Error desconocido");
                });
            }
            return response.json(); // Parsear la respuesta JSON
        })
        .then(response => {
            // El usuario se creó correctamente
            console.log(response);
            messageElement.innerHTML = "Administrador creado correctamente.";
            messageElement.classList.add('success');
        })
        .catch(error => {
            // Hubo algún error en la respuesta de la API o en la conexión
            if (error.message === "Failed to fetch") {
                messageElement.innerHTML = "No se pudo conectar con el servidor. Verifique su conexión o intente más tarde.";
            } else {
                messageElement.innerHTML = error.message || "Error al registrar el administrador.";
            }
            messageElement.classList.add('error');
        })
        .finally(() => {
            // Ocultar el spinner y activar el botón nuevamente
            spinner.style.display = 'none';
            submitBtn.disabled = false;
        });
}
