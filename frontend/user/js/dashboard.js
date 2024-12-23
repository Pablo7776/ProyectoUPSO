function getProductsByUser () {
    const id_usuario = 1; // Reemplaza con el ID del usuario que deseas obtener los platos
    const url = `${apiURL}/platos/platosdeladministrador:4`; // Reemplaza con la URL de tu API
    const token = 'tu_token_aqui'; // Reemplaza con el token de autorización

    fetch(url, {
        method: 'GET',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
        }
    })
    .then(response => response.json())
    .then(data => {
        const gridMenu = document.getElementById("grid-menu");
        gridMenu.innerHTML = ""; // Limpiar la cuadrícula de platos

        data.forEach((plato) => {
            const carta = document.createElement("div");
            carta.classList.add("carta");
            carta.innerHTML = `
                <input type="checkbox" id="plato-${plato.id}" value="${plato.nombre}" data-precio="${plato.precio}">
                <label for="plato-${plato.id}">
                    <h3>${plato.nombre}</h3>
                    <p>Categoria: ${plato.id_categoria}</p>
                    <p>${plato.descripcion}</p>
                    <p>Precio: $${plato.precio}</p>
                    <p>Calificación: ${plato.calificacion_promedio}/5</p>
                    <img src="${plato.imagen}" alt="${plato.nombre}">
                </label>
            `;
            gridMenu.appendChild(carta);
        });

        // Agregar el botón para crear el pedido
        const crearPedidoBtn = document.createElement("button");
        crearPedidoBtn.id = "crearPedido";
        crearPedidoBtn.innerText = "Crear Pedido";
        gridMenu.appendChild(crearPedidoBtn);

        // Manejar el evento del botón "Crear Pedido"
        crearPedidoBtn.addEventListener('click', function() {
            const seleccionados = [];
            const checkboxes = document.querySelectorAll('#grid-menu input[type="checkbox"]:checked');

            checkboxes.forEach((checkbox) => {
                const platoId = checkbox.id.split('-')[1];
                const nombre = checkbox.value;
                const precio = parseFloat(checkbox.getAttribute('data-precio'));
                seleccionados.push({ nombre, precio, cantidad: 1 }); // Agregar con cantidad predeterminada de 1
            });

            if (seleccionados.length > 0) {
                showModal(seleccionados); // Mostrar el modal con los platos seleccionados
            } else {
                alert('Por favor, selecciona al menos un plato.');
            }
        });
    })
    .catch(error => console.error('Error:', error));
}

function showModal(selectedPlatos) {
    const modal = document.getElementById("modal");
    const selectedItemsDiv = document.getElementById("selectedItems");
    selectedItemsDiv.innerHTML = ""; // Limpiar contenido previo

    selectedPlatos.forEach(plato => {
        const itemDiv = document.createElement("div");
        itemDiv.innerHTML = `
            <span>${plato.nombre}</span>
            <button onclick="changeQuantity('${plato.nombre}', -1)">-</button>
            <input type="number" value="${plato.cantidad}" min="1" data-precio="${plato.precio}" onchange="updateTotalPrice()">
            <button onclick="changeQuantity('${plato.nombre}', 1)">+</button>
        `;
        selectedItemsDiv.appendChild(itemDiv);
    });

    updateTotalPrice(); // Calcular el precio total inicial
    modal.style.display = "block"; // Mostrar el modal
}

function changeQuantity(platoNombre, change) {
    const selectedItemsDiv = document.getElementById("selectedItems");
    const inputs = selectedItemsDiv.querySelectorAll("input[type='number']");

    inputs.forEach(input => {
        if (input.previousElementSibling.innerText === platoNombre) {
            let currentQuantity = parseInt(input.value);
            currentQuantity += change;
            if (currentQuantity < 1) currentQuantity = 1; // Asegurarse de que no sea menor que 1
            input.value = currentQuantity;
            updateTotalPrice(); // Actualizar el precio total
        }
    });
}

function updateTotalPrice() {
    const selectedItemsDiv = document.getElementById("selectedItems");
    const inputs = selectedItemsDiv.querySelectorAll("input[type='number']");
    let total = 0;

    inputs.forEach(input => {
        const quantity = parseInt(input.value);
        const price = parseFloat(input.getAttribute("data-precio"));
        total += quantity * price;
    });

    document.getElementById("totalPrice").innerText = `Precio total: $${total.toFixed(2)}`;
}

// Llamar a la función para obtener los platos al cargar la página
document.addEventListener('DOMContentLoaded', getProductsByUser );

document.getElementById("confirmOrder").addEventListener('click', function() {
    const selectedItemsDiv = document.getElementById("selectedItems");
    const items = selectedItemsDiv.innerHTML; // Obtener los elementos seleccionados
    const totalPrice = document.getElementById("totalPrice").innerText; // Obtener el precio total

    // Aquí puedes realizar la acción que desees, como enviar el pedido a un servidor
    alert('Pedido confirmado');

    // Cerrar el modal
    document.getElementById("modal").style.display = "none";
});
// Asegúrate de que este código se ejecute después de que el DOM esté completamente cargado
document.addEventListener('DOMContentLoaded', function() {
    document.getElementById("backButton").addEventListener('click', function() {
        document.getElementById("modal").style.display = "none"; // Cerrar el modal
    });
});
document.getElementById('payment-method-form').addEventListener('submit', function(event) {
    event.preventDefault(); // Prevent the default form submission
    const selectedMethod = document.querySelector('input[name="payment-method"]:checked').value;
    console.log('Método de pago seleccionado:', selectedMethod);
    // Aquí puedes agregar la lógica para procesar el pago según el método seleccionado
});
