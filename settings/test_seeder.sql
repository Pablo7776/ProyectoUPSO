-- Indicar que base de datos usamos
USE proyectoPedidosDeComidas;



-- |||||||||||||||||||||||||||||||||||||
-- NO SE PUEDE CARGAR USUARIOS/ administradores POR LA CLAVE SIN HASH
-- |||||||||||||||||||||||||||||||||||||

-- Borramos datos existentes en la tabla Usuarios
-- DELETE FROM Usuarios;

-- Insertar datos de prueba en la tabla Usuarios
-- INSERT INTO Usuarios (nombre, email, contraseña, rol) VALUES
-- ('Juan Pérez', 'juan.perez@example.com', 'contraseña123', 'usuario'),
-- ('María Gómez', 'maria.gomez@example.com', 'segura456', 'administrador'),
-- ('Carlos López', 'carlos.lopez@example.com', 'clave789', 'usuario'),
-- 'Ana Torres', 'ana.torres@example.com', 'ana2024', 'usuario');


INSERT INTO Categorias (nombre) VALUES
('ensaladas'),
('entradas'),
('plato principal'),
('menu del día'),
('bebidas');


INSERT INTO Platos (nombre, descripcion, precio, imagen, id_categoria, calificacion_promedio) VALUES
('Pizza Margherita', 'Pizza clásica con tomate, mozzarella, albahaca y aceite de oliva.', 10.50, 'ruta_imagen/pizza_margherita.jpg', 1, 4.5),
('Paella Valenciana', 'Plato típico de la región de Valencia, con arroz, mariscos y verduras.', 15.00, 'ruta_imagen/paella_valenciana.jpg', 2, 4.7),
('Hamburguesa Americana', 'Hamburguesa con carne de res, queso cheddar, bacon, lechuga, tomate y cebolla.', 8.75, 'ruta_imagen/hamburguesa_americana.jpg', 1, 4.6),
('Sushi Roll', 'Rollos de sushi con atún, aguacate, pepino y arroz con vinagre.', 12.00, 'ruta_imagen/sushi_roll.jpg', 3, 4.8),
('Tacos al Pastor', 'Tacos de cerdo marinado al estilo mexicano, con piña, cebolla y cilantro.', 6.50, 'ruta_imagen/tacos_al_pastor.jpg', 4, 4.3);
