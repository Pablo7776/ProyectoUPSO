

document.addEventListener("DOMContentLoaded", () => {
    // Cargar el token de localStorage
    const token = localStorage.getItem('token');
    if (token){
        const username = localStorage.getItem('username'); 
        document.getElementById("username").innerHTML = username;
    }
    else{
        // Si no existe un token, se redirige a la página de login
        window.location.href = "login.html";
    }
});

/*
function getProductsByUser(){
    const token = localStorage.getItem('token');
    const id = localStorage.getItem('id');
    if ((token) && (id)){
        console.log("Cargando productos");

        // Elemento para mostrar mensajes al usuario
        const messageElement = document.getElementById("message");
        messageElement.classList.remove('error', 'success');

        // Elementos para mostrar una animación de carga sobre el botón del formulario
        const submitBtn = document.getElementById('load-products-btn');
        const spinner = document.getElementById('loading-spinner');

        // Mostrar un mensaje de carga
        messageElement.innerHTML = "Cargando sus productos...";
        // Mostrar el spinner y desactivar el botón mientras se procesa la solicitud
        spinner.style.display = 'inline-block';
        submitBtn.disabled = true;

        // Configuración de la solicitud
        const requestOptions = {
            method: 'GET',
            headers: {
                "Content-Type": "application/json",
                "x-access-token": token
            }
        };

        // Realizar la solicitud de creación de usuario
        //fetch(`${apiURL}/user/${id}/product`, requestOptions)
        fetch(`${apiURL}/menus`, requestOptions)
            .then(response => handleResponse(response))
            .then(response => {
                // Productos cargados correctamente
                console.log(response)
                messageElement.innerHTML = "Productos cargados correctamente";
                messageElement.classList.add('success');            
            })
            .catch(error => {
                // Hubo algún error, ya sea en respueta de la API o error de conexión
                if (error.message === "Failed to fetch") {
                    messageElement.innerHTML = "No se pudo conectar con el servidor. Verifique su conexión o intente más tarde.";
                } else {
                    messageElement.innerHTML = error.message || "Error al cargar los productos";
                }
                messageElement.classList.add('error');
                messageElement.classList.add('error');
            })
            .finally(() => {
                // Ocultar el spinner y activar el botón nuevamente
                spinner.style.display = 'none';
                submitBtn.disabled = false;
            });
        }
}
        */

function getProductsByUser() {
    const token = localStorage.getItem('token');
    const id = localStorage.getItem('id');
    if (token && id) {
        console.log("Cargando menús");

        const messageElement = document.getElementById("message");
        const submitBtn = document.getElementById('load-products-btn');
        const spinner = document.getElementById('loading-spinner');
        const menusContainer = document.getElementById('menus-container');

        messageElement.classList.remove('error', 'success');
        messageElement.innerHTML = "Cargando menús...";
        spinner.style.display = 'inline-block';
        submitBtn.disabled = true;

        const requestOptions = {
            method: 'GET',
            headers: {
                "Content-Type": "application/json",
                "x-access-token": token
            }
        };

        fetch(`${apiURL}/menus`, requestOptions)
            .then(response => handleResponse(response))
            .then(menus => {
                // Menús cargados correctamente
                messageElement.innerHTML = "Menús cargados correctamente";
                messageElement.classList.add('success');

                // Limpia el contenedor antes de agregar los menús
                menusContainer.innerHTML = '';

                // Renderiza los menús
                menus.forEach(menu => {
                    const menuItem = document.createElement('div');
                    menuItem.classList.add('menu-item');
                    menuItem.innerHTML = `
                        <h3>${menu.plato}</h3>
                        <p><strong>ID:</strong> ${menu.id}</p>
                        <p>${menu.descripcion}</p>
                    `;
                    menusContainer.appendChild(menuItem);
                });
            })
            .catch(error => {
                // Manejo de errores
                if (error.message === "Failed to fetch") {
                    messageElement.innerHTML = "No se pudo conectar con el servidor. Verifique su conexión o intente más tarde.";
                } else {
                    messageElement.innerHTML = error.message || "Error al cargar los menús";
                }
                messageElement.classList.add('error');
            })
            .finally(() => {
                spinner.style.display = 'none';
                submitBtn.disabled = false;
            });
    }
}



function redirectToMenusPage() {
    window.location.href = "menus.html";
}

function redirigirCArgarMenu() {
    window.location.href = "cargarMenu.html";
}
