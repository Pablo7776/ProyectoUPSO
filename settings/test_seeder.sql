-- =====================================================================
-- Datos de prueba / demostración
-- Ejecutar sobre una base RECIÉN CREADA con create_db.sql
-- (en phpMyAdmin: seleccionar la base y usar la pestaña SQL).
--
-- Todas las cuentas tienen la contraseña: 1234
-- (se guarda el hash, igual que lo hace la API al registrar)
--
--   Comercios (administradores):
--     ana@comercio.com   -> La Esquina
--     luis@comercio.com  -> Dulce Final
--   Usuarios:
--     pablo@mail.com
--     maria@mail.com
-- =====================================================================

USE proyectoPedidosDeComidas;

SET @hash_1234 = 'pbkdf2:sha256:1000000$smsGLqPQUb0kpm6F$bd08f173e45519645b0c97b6c362b8661539f2f7ff85442fd8403a9ad767d95e';

-- ---------------------------------------------------------------------
-- Comercios
-- ---------------------------------------------------------------------
INSERT INTO Administradores (id_administrador, nombre_del_comercio, imagen, descripcion, direccion, nombre, email, contrasena) VALUES
(1, 'La Esquina', '', 'Comida casera: minutas, pastas y pizzas', 'San Martín 50', 'Ana', 'ana@comercio.com', @hash_1234),
(2, 'Dulce Final', '', 'Postres y cafetería', 'Belgrano 300', 'Luis', 'luis@comercio.com', @hash_1234);

-- ---------------------------------------------------------------------
-- Usuarios
-- ---------------------------------------------------------------------
INSERT INTO Usuarios (id_usuario, nombre, email, direccion, contrasena) VALUES
(1, 'Pablo', 'pablo@mail.com', 'Mitre 100', @hash_1234),
(2, 'María', 'maria@mail.com', 'Sarmiento 200', @hash_1234);

-- ---------------------------------------------------------------------
-- Categorías
-- ---------------------------------------------------------------------
INSERT INTO Categorias (id_categoria, nombre, id_administrador) VALUES
(1, 'Entradas', 1),
(2, 'Platos Principales', 1),
(3, 'Bebidas', 1),
(4, 'Postres', 2),
(5, 'Cafetería', 2);

-- ---------------------------------------------------------------------
-- Platos (las calificaciones coinciden con los comentarios de abajo)
-- ---------------------------------------------------------------------
INSERT INTO Platos (id_plato, nombre, descripcion, precio, imagen, id_categoria, id_administrador, suma_calificaciones, cantidad_de_votantes) VALUES
(1, 'Empanada de carne', 'Carne cortada a cuchillo', 900.00, NULL, 1, 1, 0, 0),
(2, 'Provoleta', 'Con orégano y aceite de oliva', 3200.00, NULL, 1, 1, 0, 0),
(3, 'Milanesa con papas', 'Milanesa de ternera con papas fritas', 4500.00, NULL, 2, 1, 9, 2),
(4, 'Pizza muzzarella', 'Ocho porciones', 8000.00, NULL, 2, 1, 5, 1),
(5, 'Ravioles con tuco', 'Ravioles de ricota y verdura', 5200.00, NULL, 2, 1, 0, 0),
(6, 'Gaseosa 500 ml', 'Línea Coca-Cola', 1500.00, NULL, 3, 1, 0, 0),
(7, 'Agua mineral', 'Sin gas, 500 ml', 1000.00, NULL, 3, 1, 0, 0),
(8, 'Flan casero', 'Con dulce de leche', 3000.00, NULL, 4, 2, 4, 1),
(9, 'Chocotorta', 'Porción individual', 3500.00, NULL, 4, 2, 0, 0),
(10, 'Café con leche', 'Taza grande', 1800.00, NULL, 5, 2, 0, 0);

-- ---------------------------------------------------------------------
-- Pedidos de ejemplo (para que el historial y el panel no arranquen vacíos)
-- ---------------------------------------------------------------------
INSERT INTO Pedidos (id_pedido, id_usuario, id_administrador, fecha_hora, estado, precio_total, metodo_pago, pagado, fecha_pago) VALUES
(1, 1, 1, '2026-12-10 20:15:00', 'entregado', 17000.00, 'efectivo', 1, '2026-12-10 21:00:00'),
(2, 2, 1, '2026-12-11 21:00:00', 'entregado', 4500.00, 'tarjeta', 1, '2026-12-11 21:01:00'),
(3, 1, 2, '2026-12-12 17:30:00', 'entregado', 3000.00, 'efectivo', 1, '2026-12-12 18:00:00'),
(4, 2, 1, '2026-12-13 13:00:00', 'cancelado', 5200.00, 'efectivo', 0, NULL);

INSERT INTO Detalle_Pedido (id_pedido, id_plato, cantidad, subtotal) VALUES
(1, 3, 2, 9000.00),
(1, 4, 1, 8000.00),
(2, 3, 1, 4500.00),
(3, 8, 1, 3000.00),
(4, 5, 1, 5200.00);

-- ---------------------------------------------------------------------
-- Comentarios (solo sobre platos de pedidos entregados)
-- ---------------------------------------------------------------------
INSERT INTO Comentarios (id_usuario, id_plato, comentario, calificacion, fecha_hora) VALUES
(1, 3, 'Abundante y bien caliente', 5, '2026-12-10 21:30:00'),
(1, 4, 'Muy rica la masa', 5, '2026-12-10 21:31:00'),
(2, 3, 'Buena, pero tardó un poco', 4, '2026-12-11 22:00:00'),
(1, 8, 'El mejor flan del barrio', 4, '2026-12-12 18:30:00');

-- ---------------------------------------------------------------------
-- Notificaciones ya leídas (las nuevas se generan al cambiar estados)
-- ---------------------------------------------------------------------
INSERT INTO Notificaciones (id_usuario, id_pedido, mensaje, leida, fecha_hora) VALUES
(1, 1, 'Tu pedido #1 ahora está: entregado', 1, '2026-12-10 21:00:00'),
(2, 2, 'Tu pedido #2 ahora está: entregado', 1, '2026-12-11 21:40:00'),
(1, 3, 'Tu pedido #3 ahora está: entregado', 1, '2026-12-12 18:00:00'),
(2, 4, 'Tu pedido #4 ahora está: cancelado', 1, '2026-12-13 13:05:00');
