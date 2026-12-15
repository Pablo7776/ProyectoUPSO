// =====================================================================
// carrito.js: carrito de compras guardado en localStorage
// Formato: { id_comercio, nombre_comercio, items: [{id, nombre, precio, cantidad}] }
// =====================================================================

let carrito = null;

function leerCarrito() {
    const texto = localStorage.getItem("carrito");
    return texto ? JSON.parse(texto) : null;
}

function guardarCarrito() {
    localStorage.setItem("carrito", JSON.stringify(carrito));
}

// Se llama desde menu.js cuando ya se sabe el comercio
function prepararCarrito(idComercioActual, nombreComercio) {
    carrito = leerCarrito();

    // Un pedido es de UN solo comercio: si el carrito era de otro, se vacía
    if (!carrito || carrito.id_comercio !== idComercioActual) {
        carrito = { id_comercio: idComercioActual, nombre_comercio: nombreComercio, items: [] };
        guardarCarrito();
    }
    dibujarCarrito();
}

function agregarAlCarrito(id, nombre, precio) {
    const item = carrito.items.find(i => i.id === id);
    if (item) {
        item.cantidad++;
    } else {
        carrito.items.push({ id, nombre, precio, cantidad: 1 });
    }
    guardarCarrito();
    dibujarCarrito();
}

function cambiarCantidad(id, diferencia) {
    const item = carrito.items.find(i => i.id === id);
    item.cantidad += diferencia;
    if (item.cantidad <= 0) {
        carrito.items = carrito.items.filter(i => i.id !== id);
    }
    guardarCarrito();
    dibujarCarrito();
}

function dibujarCarrito() {
    const lineas = document.getElementById("lineas-carrito");
    const boton = document.getElementById("boton-confirmar");

    if (carrito.items.length === 0) {
        lineas.innerHTML = `<p class="suave">Todavía no agregaste platos.</p>`;
        document.getElementById("total-carrito").textContent = "$0";
        boton.disabled = true;
        return;
    }

    lineas.innerHTML = carrito.items.map(item => `
        <div class="linea-carrito">
            <span>${escapeHTML(item.nombre)}</span>
            <span class="cantidad">
                <button class="boton-secundario" onclick="cambiarCantidad(${item.id}, -1)">−</button>
                ${item.cantidad}
                <button class="boton-secundario" onclick="cambiarCantidad(${item.id}, 1)">+</button>
            </span>
            <span>${formatoPrecio(item.precio * item.cantidad)}</span>
        </div>
    `).join("");

    // reduce: recorre los items acumulando el total
    const total = carrito.items.reduce((suma, item) => suma + item.precio * item.cantidad, 0);
    document.getElementById("total-carrito").textContent = formatoPrecio(total);
    boton.disabled = false;
}

function confirmarPedido() {
    const mensaje = document.getElementById("mensaje-carrito");
    const sesion = obtenerSesion();

    // Para pedir hay que estar logueado: el carrito queda guardado mientras tanto
    if (!sesion || sesion.rol !== "usuario") {
        mostrarMensaje(mensaje, "Iniciá sesión para confirmar el pedido. Tu carrito queda guardado.", "info");
        setTimeout(() => window.location.href = "login.html", 1800);
        return;
    }

    const pedido = {
        metodo_pago: document.getElementById("metodo-pago").value,
        // La API solo necesita el id y la cantidad: el precio lo calcula el servidor
        platos: carrito.items.map(item => ({ id_plato: item.id, cantidad: item.cantidad }))
    };

    const boton = document.getElementById("boton-confirmar");
    boton.disabled = true;

    api(`/pedidos/${sesion.id}`, { method: "POST", body: JSON.stringify(pedido) })
        .then(pedidoCreado => {
            localStorage.removeItem("carrito");
            mostrarMensaje(mensaje, `¡Pedido #${pedidoCreado.id_pedido} confirmado!`, "ok");
            setTimeout(() => window.location.href = "pedidos.html", 1200);
        })
        .catch(error => {
            mostrarMensaje(mensaje, error.message || "No se pudo crear el pedido");
            boton.disabled = false;
        });
}

document.getElementById("boton-confirmar").addEventListener("click", confirmarPedido);
