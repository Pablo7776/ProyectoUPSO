const API_URL = 'http://localhost:5000';

function handleResponse(response) {
    if (!response.ok) {
        return Promise.reject({
            message: "Código HTTP:" + response.status + ' ' + response.statusText
        });
    } else {
        return response.json();
    }
}

// Muestra todos los pedidos en el HTML
function showAllOrders(data) {
    const menuList = document.getElementById('menu-list');
    menuList.innerHTML = ''; // Limpiar el contenido previo

    // Generar HTML para cada menú
    data.forEach(menu => {
        const menuItem = document.createElement('div');
        menuItem.textContent = `Nombre: ${menu.menu}, Descripción: ${menu.descripcion}, Precio: $${menu.precio}`;
        menuList.appendChild(menuItem);
    });
}

// Procesa errores
function processError(error) {
    console.log("Se produjo un error:", error);
}

// Indica que la solicitud ha finalizado
function requestFinished() {
    console.log("Finalizó la solicitud");
}

// Obtener todos los pedidos
function getAllMenus() {
    const requestOptions = {
        method: 'GET',
        headers: {
            'Accept': 'application/json',
            'User-Agent': 'ejemplo de pedidos en JS'
        }
    };
    console.log("Iniciando solicitud: Obtener todos los pedidos");
    fetch(API_URL + '/menus', requestOptions)
        .then(response => handleResponse(response))
        .then(data => showAllOrders(data))
        .catch(error => processError(error))
        .finally(() => requestFinished());
}
