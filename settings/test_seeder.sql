-- Indicar que base de datos usamos
USE proyectoPedidosDeComidas;



-- |||||||||||||||||||||||||||||||||||||
-- NO SE PUEDE CARGAR USUARIOS/ administradores POR LA CLAVE SIN HASH
-- |||||||||||||||||||||||||||||||||||||

-- Borramos datos existentes en la tabla Usuarios
-- DELETE FROM Usuarios;



INSERT INTO Categorias (nombre, id_administrador, activo) VALUES 
('Entradas', 1, 1),
('Platos Principales', 1, 1),
('Postres', 1, 1),
('Bebidas', 1, 1),
('Sopas', 1, 1);


INSERT INTO Platos (nombre, descripcion, precio, imagen, id_categoria, id_administrador, suma_calificaciones, cantidad_de_votantes, activo) VALUES 
-- Platos de Entradas (id_categoria = 1)
('Empanadas de Carne', 'Empanadas rellenas con carne cortada a cuchillo y especias.', 120.50, 'https://example.com/empanadas.jpg', 1, 1, 0, 0, 1),
('Bruschetta', 'Tostadas con tomate fresco, albahaca y aceite de oliva.', 90.00, NULL, 1, 1, 0, 0, 1),

-- Platos Principales (id_categoria = 2)
('Milanesa Napolitana', 'Milanesa de carne con salsa de tomate, jamón y queso.', 450.00, 'https://example.com/milanesa.jpg', 2, 1, 0, 0, 1),
('Pizza Margarita', 'Pizza clásica con mozzarella, tomate y albahaca.', 800.00, NULL, 2, 1, 0, 0, 1),

-- Postres (id_categoria = 3)
('Flan Casero', 'Flan de leche con caramelo y opción de crema o dulce de leche.', 300.00, 'https://example.com/flan.jpg', 3, 1, 0, 0, 1),
('Helado Artesanal', 'Helado artesanal con sabores variados.', 250.00, NULL, 3, 1, 0, 0, 1),

-- Bebidas (id_categoria = 4)
('Agua Mineral', 'Botella de agua sin gas.', 120.00, NULL, 4, 1, 0, 0, 1),
('Jugo de Naranja', 'Jugo de naranja exprimido natural.', 200.00, 'https://example.com/jugo.jpg', 4, 1, 0, 0, 1),

-- Sopas (id_categoria = 5)
('Sopa de Calabaza', 'Sopa cremosa de calabaza con especias.', 180.00, NULL, 5, 1, 0, 0, 1),
('Sopa de Pollo', 'Sopa reconfortante con pollo, verduras y fideos.', 200.00, 'https://example.com/sopa.jpg', 5, 1, 0, 0, 1);



INSERT INTO Pedidos (id_usuario, fecha_hora, estado, precio_total, metodo_pago, activo)
VALUES 
(1, NOW(), 'pendiente', 75.00, 'tarjeta', 1);



INSERT INTO Detalle_Pedido (id_pedido, id_plato, cantidad, subtotal)
VALUES
(LAST_INSERT_ID(), 1, 2, 30.00), -- 2 unidades del plato con id 1, subtotal 30.00
(LAST_INSERT_ID(), 3, 3, 45.00); -- 3 unidades del plato con id 3, subtotal 45.00