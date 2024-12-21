
document.addEventListener("DOMContentLoaded", () => {
    const token = localStorage.getItem("token");
    const id_administrador = localStorage.getItem('id_administrador');
    const username = localStorage.getItem('username');

    const messageElement = document.getElementById("message");
    const menusContainer = document.getElementById("menus-container");
    const pedidosContainer = document.getElementById("pedidos-container");
    const form = document.getElementById("menu-form");
    const categoriaSelect = document.getElementById("categoria");
    const navItems = document.querySelectorAll('.nav-item');
    const sections = document.querySelectorAll('.section');
    const mobileMenuToggle = document.querySelector('.mobile-menu-toggle');
    const sidebar = document.querySelector('.sidebar');
    let isEditing = false;
    let editingMenuId = null;

    // Verificar autenticación
    if (!token) {
        window.location.href = "login.html";
        return;
    } else {
        document.getElementById("username").innerHTML = username;
    }

    // Función para mostrar mensajes
    function showMessage(message, isError = false) {
        messageElement.textContent = message;
        messageElement.style.color = isError ? "red" : "green";
    }

    // Función de navegación
    function navigateToSection(sectionId) {
        sections.forEach(section => section.classList.remove('active'));
        navItems.forEach(item => item.classList.remove('active'));
        document.getElementById(`section-${sectionId}`).classList.add('active');
        document.querySelector(`[data-section="${sectionId}"]`).classList.add('active');
    }

    // Event listeners de navegación
    navItems.forEach(item => {
        item.addEventListener('click', () => {
            const section = item.dataset.section;
            navigateToSection(section);
            if (window.innerWidth <= 768) {
                sidebar.classList.remove('active');
            }
        });
    });

    // Toggle menú móvil
    mobileMenuToggle.addEventListener('click', () => {
        sidebar.classList.toggle('active');
    });

    // Cargar categorías
    let categorias = [];
    async function cargarCategorias() {
        try {
            const response = await fetch(`${apiURL}/mostrarCategorias/administrador:${id_administrador}`, {
                method: "GET",
                headers: {
                    "Content-Type": "application/json",
                    "x-access-token": token,
                },
            });

            if (!response.ok) throw new Error("Error al obtener las categorías");

            categorias = await response.json();
            categoriaSelect.innerHTML = '<option value="">Seleccione una categoría</option>';
            categorias.forEach((categoria) => {
                const option = document.createElement("option");
                option.value = categoria.id;
                option.textContent = categoria.nombre;
                categoriaSelect.appendChild(option);
            });
        } catch (error) {
            console.error(error);
            showMessage("Error al cargar las categorías.", true);
        }
    }

    // Cargar menús
    async function cargarMenus() {
        try {
            const response = await fetch(`${apiURL}/platos/administrador:${id_administrador}`, {
                method: "GET",
                headers: {
                    "Content-Type": "application/json",
                    "x-access-token": token,
                },
            });
    
            if (!response.ok) throw new Error("Error al obtener los menús");
    
            const menus = await response.json();
            
            menusContainer.innerHTML = '';
            
            // Modificamos el encabezado para incluir la columna de imagen
            const headerRow = document.createElement("div");
            headerRow.classList.add("header-row");
            headerRow.innerHTML = `
                <div class="imagen">Imagen</div>
                <div class="id">ID</div>
                <div class="plato">Nombre</div>
                <div class="descripcion">Descripción</div>
                <div class="precio">Precio</div>
                <div class="categoria">Categoría</div>
                <div class="calificacion">Calificación</div>
                <div class="acciones">Acciones</div>
            `;
            menusContainer.appendChild(headerRow);

            menus.forEach((menu) => {
                const menuItem = document.createElement("div");
                menuItem.classList.add("menu-item");
                menuItem.setAttribute('data-id', menu.id || menu.id_plato);
                
                const categoriaNombre = obtenerNombreCategoria(menu.id_categoria);
                
                // Definir una imagen por defecto
                const imagenPorDefecto = '';
                
                // Crear el HTML para la imagen con manejo de casos vacíos o nulos
                const imagenHTML = menu.imagen 
                    ? `<img src="${menu.imagen}" 
                           alt="${menu.nombre}" 
                           class="menu-imagen" 
                           onerror="this.onerror=null; this.src='${imagenPorDefecto}';">`
                    : `<img src="${imagenPorDefecto}" 
                           alt="Imagen no disponible" 
                           class="menu-imagen">`;
                
                menuItem.innerHTML = `
                    <div class="imagen">
                        ${imagenHTML}
                    </div>
                    <div class="id">${menu.id || menu.id_plato || 'N/A'}</div>
                    <div class="plato">${menu.nombre}</div>
                    <div class="descripcion">${menu.descripcion}</div>
                    <div class="precio">$${menu.precio.toFixed(2)}</div>
                    <div class="categoria">${categoriaNombre}</div>
                    <div class="calificacion">${menu.calificacion_promedio || 'N/A'}</div>
                    <div class="acciones">
                        <button class="btn-modificar" data-id="${menu.id || menu.id_plato}">Modificar</button>
                        <button class="btn-eliminar" data-id="${menu.id || menu.id_plato}">Eliminar</button>
                    </div>
                `;
                menusContainer.appendChild(menuItem);
            });
            
            showMessage("Menús cargados correctamente.");
        } catch (error) {
            console.error(error);
            showMessage("Error al cargar los menús.", true);
        }
    }

    // Obtener nombre de categoría
    function obtenerNombreCategoria(idCategoria) {
        const categoriaEncontrada = categorias.find(cat => cat.id === idCategoria);
        return categoriaEncontrada ? categoriaEncontrada.nombre : 'Sin categoría';
    }

    // Cargar pedidos
    async function cargarPedidos() {
        try {
            const response = await fetch(`${apiURL}/pedidos`, {
                method: "GET",
                headers: {
                    "Content-Type": "application/json",
                    "x-access-token": token,
                },
            });

            if (!response.ok) throw new Error("Error al obtener los pedidos");

            const pedidos = await response.json();
            
            while (pedidosContainer.children.length > 1) {
                pedidosContainer.removeChild(pedidosContainer.lastChild);
            }

            for (const pedido of pedidos) {
                const nombreCliente = pedido.nombre_usuario;
                const platos = pedido.platos.map(p => `${p.nombre} (x${p.cantidad})`).join(", ");
                
                const fechaFormateada = new Date(pedido.fecha_hora).toLocaleString('es-ES', {
                    year: 'numeric',
                    month: '2-digit',
                    day: '2-digit',
                    hour: '2-digit',
                    minute: '2-digit'
                });

                const pedidoItem = document.createElement("div");
                pedidoItem.classList.add("pedido-item");
                pedidoItem.setAttribute('data-id', pedido.id);
                
                let botonAccion = "";
                switch (pedido.estado) {
                    case "pendiente":
                        botonAccion = `<button class="btn-preparar" data-id="${pedido.id}">Preparar</button>`;
                        break;
                    case "en preparación":
                        botonAccion = `<button class="btn-enviar" data-id="${pedido.id}">Enviar</button>`;
                        break;
                    case "enviado":
                        botonAccion = `<button class="btn-entregar" data-id="${pedido.id}">Entregar</button>`;
                        break;
                    case "entregado":
                        botonAccion = `<span class="estado-final">Completado</span>`;
                        break;
                }

                pedidoItem.innerHTML = `
                    <div class="id">${pedido.id}</div>
                    <div class="cliente">${nombreCliente}</div>
                    <div class="platos">${platos}</div>
                    <div class="estado">${pedido.estado}</div>
                    <div class="fecha">${fechaFormateada}</div>
                    <div class="metodo-pago">${pedido.metodo_pago}</div>
                    <div class="total">$${pedido.precio_total.toFixed(2)}</div>
                    <div class="acciones">
                        <button class="btn-detalles" data-id="${pedido.id}">Detalles</button>
                        ${botonAccion}
                    </div>
                `;
                
                pedidosContainer.appendChild(pedidoItem);
            }
        } catch (error) {
            console.error(error);
            showMessage("Error al cargar los pedidos.", true);
        }
    }

    // Actualizar estado de pedido
    async function actualizarEstadoPedido(idPedido, nuevoEstado) {
        try {
            const response = await fetch(`${apiURL}/actualizarPedido/${idPedido}`, {
                method: "PATCH",
                headers: {
                    "Content-Type": "application/json",
                    "x-access-token": token,
                },
                body: JSON.stringify({ estado: nuevoEstado })
            });

            if (!response.ok) throw new Error("Error al actualizar el estado del pedido");

            showMessage(`Pedido ${idPedido} actualizado a ${nuevoEstado}.`);
            cargarPedidos();
        } catch (error) {
            console.error(error);
            showMessage("Error al actualizar el pedido.", true);
        }
    }

    // Event listener para el formulario de nuevo plato
    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        
        const nombre = form.nombre.value.trim();
        const descripcion = form.descripcion.value.trim();
        const precio = parseFloat(form.precio.value);
        const categoriaId = form.categoria.value;
        const calificacion = parseFloat(form.calificacion.value);
    
        if (!nombre || !descripcion || isNaN(precio) || !categoriaId || isNaN(calificacion)) {
            showMessage("Por favor, complete todos los campos correctamente.", true);
            return;
        }
    
        const data = {
            nombre: nombre,
            descripcion: descripcion,
            precio: precio,
            imagen: "",
            id_categoria: parseInt(categoriaId),
            calificacion_promedio: calificacion
        };
    
        try {
            const response = await fetch(`${apiURL}/nuevoPlato/administrador:${id_administrador}`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "x-access-token": token,
                },
                body: JSON.stringify(data)
            });
    
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.message || "Error al crear el plato");
            }
    
            showMessage("Plato creado correctamente.");
            form.reset();
            cargarMenus();
        } catch (error) {
            console.error(error);
            showMessage(error.message, true);
        }
    });

    // Event listener para eliminar y modificar menús
    menusContainer.addEventListener("click", async (e) => {
        const target = e.target;
        const id = target.dataset.id;
    
        if (target.classList.contains("btn-eliminar")) {
            if (!confirm("¿Estás seguro de eliminar este menú?")) return;
    
            try {
                const response = await fetch(`${apiURL}/borrarPlato/plato:${id}/administrador:${id_administrador}`, {
                    method: "DELETE",
                    headers: {
                        "Content-Type": "application/json",
                        "x-access-token": token,
                    },
                });
    
                if (!response.ok) throw new Error("Error al eliminar el menú");
    
                showMessage("Menú eliminado correctamente.");
                cargarMenus();
            } catch (error) {
                console.error(error);
                showMessage("Error al eliminar el menú.", true);
            }
        }
    });

    // Event listener para acciones de pedidos
    pedidosContainer.addEventListener("click", async (e) => {
        const target = e.target;
        const id = target.dataset.id;

        if (target.classList.contains("btn-preparar")) {
            await actualizarEstadoPedido(id, "en preparación");
        } else if (target.classList.contains("btn-enviar")) {
            await actualizarEstadoPedido(id, "enviado");
        } else if (target.classList.contains("btn-entregar")) {
            await actualizarEstadoPedido(id, "entregado");
        }
    });

    // Inicialización
    navigateToSection('agregar');
    cargarCategorias();
    cargarMenus();
    cargarPedidos();
});

/*
document.addEventListener("DOMContentLoaded", () => {
    const token = localStorage.getItem("token");

    const messageElement = document.getElementById("message");
    const menusContainer = document.getElementById("menus-container");
    const pedidosContainer = document.getElementById("pedidos-container");
    const form = document.getElementById("menu-form");
    const categoriaSelect = document.getElementById("categoria");
    let isEditing = false;
    let editingMenuId = null;

    if (!token) {
        window.location.href = "login.html";
        return;
    }

    function showMessage(message, isError = false) {
        messageElement.textContent = message;
        messageElement.style.color = isError ? "red" : "green";
    }

    let categorias = []; // Variable global para almacenar las categorías

    async function cargarCategorias() {
        try {
            const response = await fetch(${apiURL}/mostrarCategorias, {
                method: "GET",
                headers: {
                    "Content-Type": "application/json",
                    "x-access-token": token,
                },
            });

            if (!response.ok) throw new Error("Error al obtener las categorías");

            categorias = await response.json();
            categoriaSelect.innerHTML = '<option value="">Seleccione una categoría</option>';
            categorias.forEach((categoria) => {
                const option = document.createElement("option");
                option.value = categoria.id;
                option.textContent = categoria.nombre;
                categoriaSelect.appendChild(option);
            });
        } catch (error) {
            console.error(error);
            showMessage("Error al cargar las categorías.", true);
        }
    }


    async function cargarPedidos() {
        try {
            const response = await fetch(${apiURL}/pedidos, {
                method: "GET",
                headers: {
                    "Content-Type": "application/json",
                    "x-access-token": token,
                },
            });
    
            if (!response.ok) throw new Error("Error al obtener los pedidos");
    
            const pedidos = await response.json();
            
            // Limpiar contenedor
            while (pedidosContainer.children.length > 1) {
                pedidosContainer.removeChild(pedidosContainer.lastChild);
            }
    
            for (const pedido of pedidos) {
                // Usar directamente nombre_usuario en lugar de obtenerNombreUsuario
                const nombreCliente = pedido.nombre_usuario;
                
                // Resto del código permanece igual...
                const platos = pedido.platos.map(p => ${p.nombre} (x${p.cantidad})).join(", ");
                
                const fechaFormateada = new Date(pedido.fecha_hora).toLocaleString('es-ES', {
                    year: 'numeric',
                    month: '2-digit',
                    day: '2-digit',
                    hour: '2-digit',                    minute: '2-digit'
                });

                const pedidoItem = document.createElement("div");
                pedidoItem.classList.add("pedido-item");
                pedidoItem.setAttribute('data-id', pedido.id);
                
                // Determinar el botón de acción según el estado
                let botonAccion = "";
                switch (pedido.estado) {
                    case "pendiente":
                        botonAccion = <button class="btn-preparar" data-id="${pedido.id}">Preparar</button>;
                        break;
                    case "en preparación":
                        botonAccion = <button class="btn-enviar" data-id="${pedido.id}">Enviar</button>;
                        break;
                    case "enviado":
                        botonAccion = <button class="btn-entregar" data-id="${pedido.id}">Entregar</button>;
                        break;
                    case "entregado":
                        botonAccion = <span class="estado-final">Completado</span>;
                        break;
                }

                pedidoItem.innerHTML = `
                    <div class="id">${pedido.id}</div>
                    <div class="cliente">${nombreCliente}</div>
                    <div class="platos">${platos}</div>
                    <div class="estado">${pedido.estado}</div>
                    <div class="fecha">${fechaFormateada}</div>
                    <div class="metodo-pago">${pedido.metodo_pago}</div>
                    <div class="total">$${pedido.precio_total.toFixed(2)}</div>
                    <div class="acciones">
                        <button class="btn-detalles" data-id="${pedido.id}">Detalles</button>
                        ${botonAccion}
                    </div>
                `;
                
                pedidosContainer.appendChild(pedidoItem);
            }

            // Event listener para los botones de acción
            pedidosContainer.addEventListener("click", async (e) => {
                const target = e.target;
                const id = target.dataset.id;

                if (target.classList.contains("btn-preparar")) {
                    await actualizarEstadoPedido(id, "en preparación");
                } else if (target.classList.contains("btn-enviar")) {
                    await actualizarEstadoPedido(id, "enviado");
                } else if (target.classList.contains("btn-entregar")) {
                    await actualizarEstadoPedido(id, "entregado");
                }
            });

        } catch (error) {
            console.error(error);
            showMessage("Error al cargar los pedidos.", true);
        }
    }

    async function actualizarEstadoPedido(idPedido, nuevoEstado) {
        try {
            const response = await fetch(${apiURL}/actualizarPedido/${idPedido}, {
                method: "PATCH",
                headers: {
                    "Content-Type": "application/json",
                    "x-access-token": token,
                },
                body: JSON.stringify({ estado: nuevoEstado })
            });

            if (!response.ok) throw new Error("Error al actualizar el estado del pedido");

            showMessage(Pedido ${idPedido} actualizado a ${nuevoEstado}.);
            cargarPedidos();
        } catch (error) {
            console.error(error);
            showMessage("Error al actualizar el pedido.", true);
        }
    }

    async function cargarMenus() {
        try {
            const response = await fetch(`${apiURL}/platos/${id_user}`, {
                method: "GET",
                headers: {
                    "Content-Type": "application/json",
                    "x-access-token": token,
                },
            });

            if (!response.ok) throw new Error("Error al obtener los menús");

            const menus = await response.json();
            
            // Limpiar el contenedor antes de agregar nuevos elementos
            menusContainer.innerHTML = '';
            
            // Crear el encabezado de la tabla
            const headerRow = document.createElement("div");
            headerRow.classList.add("header-row");
            headerRow.innerHTML = `
                <div class="id">ID</div>
                <div class="plato">Nombre</div>
                <div class="descripcion">Descripción</div>
                <div class="precio">Precio</div>
                <div class="categoria">Categoría</div>
                <div class="calificacion">Calificación</div>
                <div class="acciones">Acciones</div>
            `;
            menusContainer.appendChild(headerRow);

            // Función para obtener el nombre de la categoría
            function obtenerNombreCategoria(idCategoria) {
                const categoriaEncontrada = categorias.find(cat => cat.id === idCategoria);
                return categoriaEncontrada ? categoriaEncontrada.nombre : 'Sin categoría';
            }

            // Agregar cada menú
            menus.forEach((menu) => {
                const menuItem = document.createElement("div");
                menuItem.classList.add("menu-item");
                menuItem.setAttribute('data-id', menu.id || menu.id_plato);
                
                // Buscar el nombre de la categoría
                const categoriaNombre = obtenerNombreCategoria(menu.id_categoria);
                
                menuItem.innerHTML = `
                    <div class="id">${menu.id || menu.id_plato || 'N/A'}</div>
                    <div class="plato">${menu.nombre}</div>
                    <div class="descripcion">${menu.descripcion}</div>
                    <div class="precio">$${menu.precio.toFixed(2)}</div>
                    <div class="categoria">${categoriaNombre}</div>
                    <div class="calificacion">${menu.calificacion_promedio || 'N/A'}</div>
                    <div class="acciones">
                        <button class="btn-modificar" data-id="${menu.id || menu.id_plato}">Modificar</button>
                        <button class="btn-eliminar" data-id="${menu.id || menu.id_plato}">Eliminar</button>
                    </div>
                `;
                menusContainer.appendChild(menuItem);
            });
            
            showMessage("Menús cargados correctamente.");
        } catch (error) {
            console.error(error);
            showMessage("Error al cargar los menús.", true);
        }
    }

    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        
        const nombre = form.nombre.value.trim();
        const descripcion = form.descripcion.value.trim();
        const precio = parseFloat(form.precio.value);
        const categoriaId = form.categoria.value;
        const calificacion = parseFloat(form.calificacion.value);
    
        if (!nombre || !descripcion || isNaN(precio) || !categoriaId || isNaN(calificacion)) {
            showMessage("Por favor, complete todos los campos correctamente.", true);
            return;
        }
    
        const data = {
            nombre: nombre,
            descripcion: descripcion,
            precio: precio,
            imagen: "",
            id_categoria: parseInt(categoriaId),
            calificacion_promedio: calificacion
        };
    
        try {
            const response = await fetch(${apiURL}/nuevoPlato, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "x-access-token": token,
                },
                body: JSON.stringify(data)
            });
    
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.message || "Error al crear el plato");
            }
    
            const nuevoPlato = await response.json();
            
            showMessage("Plato creado correctamente.");
            
            form.reset();
            
            cargarMenus();
        } catch (error) {
            console.error(error);
            showMessage(error.message, true);
        }
    });
    
    menusContainer.addEventListener("click", async (e) => {
        const target = e.target;
        const id = target.dataset.id;
    
        if (target.classList.contains("btn-eliminar")) {
            if (!confirm("¿Estás seguro de eliminar este menú?")) return;
    
            try {
                const response = await fetch(${apiURL}/borrarPlato/${id}, {
                    method: "DELETE",
                    headers: {
                        "Content-Type": "application/json",
                        "x-access-token": token,
                    },
                });
    
                if (!response.ok) throw new Error("Error al eliminar el menú");
    
                showMessage("Menú eliminado correctamente.");
                cargarMenus();
            } catch (error) {
                console.error(error);
                showMessage("Error al eliminar el menú.", true);
            }
        }
    });

    // Inicialización
    cargarCategorias();
    cargarMenus();
    cargarPedidos();
});

*/