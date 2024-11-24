
document.addEventListener("DOMContentLoaded", () => {
    const token = localStorage.getItem('token');

    if (!token) {
        // Redirigir al login si no hay token
        window.location.href = "login.html";
        return;
    }

    const messageElement = document.getElementById("message");
    const menusContainer = document.getElementById("menus-container");

       // Función para cargar todos los menús
       function cargarMenus() {
        fetch(`${apiURL}/platos`, {
            method: 'GET',
            headers: {
                "Content-Type": "application/json",
                "x-access-token": token
            }
        })
            .then(response => {
                if (!response.ok) throw new Error("Error al obtener los menús");
                return response.json();
            })
            .then(menus => {
                messageElement.textContent = "Menús cargados correctamente.";
                menusContainer.innerHTML = ''; // Limpia el contenedor

                menus.forEach(menu => {
                    const menuItem = document.createElement('div');
                    menuItem.classList.add('menu-item');
                    menuItem.innerHTML = `
                        <p><strong>ID:</strong> ${menu.id}</p>
                        <h3>PLATO: ${menu.plato}</h3>
                        <p>DESCRIPCIÓN: ${menu.descripcion}</p>
                        <p>CATEGORIA: ${menu.categoria}</p>
                        <p><strong>Precio: </strong> $${menu.precio}</p>
                        <button class="btn-modificar" data-id="${menu.id}">Modificar</button>
                        <button class="btn-eliminar" data-id="${menu.id}">Eliminar</button>
                    `;
                    menusContainer.appendChild(menuItem);
                });
            })
            .catch(error => {
                messageElement.textContent = "Error al cargar los menús.";
                console.error(error);
            });
    }

    // Función para eliminar un menú
    function eliminarMenu(id) {
        if (!confirm("¿Estás seguro de que deseas eliminar este menú?")) return;

        fetch(`${apiURL}/borrarMenu/${id}`, {
            method: 'DELETE',
            headers: {
                "Content-Type": "application/json",
                "x-access-token": token
            }
        })
            .then(response => {
                if (!response.ok) throw new Error("Error al eliminar el menú.");
                return response.json();
            })
            .then(() => {
                messageElement.textContent = "Menú eliminado correctamente.";
                cargarMenus(); // Recargar los menús
            })
            .catch(error => {
                messageElement.textContent = "Error al eliminar el menú.";
                console.error(error);
            });
    }

// Función para modificar un menú
function modificarMenu(id) {
    const plato = prompt("Nuevo nombre del plato:");
    const descripcion = prompt("Nueva descripción:");
    const precio = prompt("Nuevo precio:");
    const categoria = prompt("Nueva categoría (entrada, plato principal, postre):");

    // Validar los campos ingresados
    if (!plato || !descripcion || isNaN(precio) || !["entrada", "plato principal", "postre"].includes(categoria.toLowerCase())) {
        alert("Todos los campos son obligatorios, el precio debe ser un número válido y la categoría debe ser una de las siguientes: entrada, plato principal, postre.");
        return;
    }

    const data = { 
        plato, 
        descripcion, 
        precio: parseFloat(precio), 
        categoria: categoria.toLowerCase() 
    };

    fetch(`${apiURL}/actualizarMenu/${id}`, {
        method: 'PUT',
        headers: {
            "Content-Type": "application/json",
            "x-access-token": token
        },
        body: JSON.stringify(data)
    })
    .then(response => {
        if (!response.ok) throw new Error("Error al modificar el menú.");
        return response.json();
    })
    .then(() => {
        messageElement.textContent = "Menú modificado correctamente.";
        cargarMenus(); // Recargar los menús
    })
    .catch(error => {
        messageElement.textContent = "Error al modificar el menú.";
        console.error(error);
    });
}

// Delegar eventos de los botones en el contenedor principal
menusContainer.addEventListener("click", (event) => {
    const target = event.target;
    const id = target.dataset.id;

    if (target.classList.contains("btn-eliminar")) {
        eliminarMenu(id);
    }

    if (target.classList.contains("btn-modificar")) {
        modificarMenu(id);
    }
});

// Cargar menús al iniciar
cargarMenus();

});