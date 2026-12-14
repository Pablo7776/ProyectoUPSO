-- Usuario de la aplicación (localhost)
CREATE USER IF NOT EXISTS 'pedidos_app'@'localhost' IDENTIFIED BY '12345678';
GRANT ALL PRIVILEGES ON proyectoPedidosDeComidas.* TO 'pedidos_app'@'localhost';

-- Usuario de la aplicación (127.0.0.1)
CREATE USER IF NOT EXISTS 'pedidos_app'@'127.0.0.1' IDENTIFIED BY '12345678';
GRANT ALL PRIVILEGES ON proyectoPedidosDeComidas.* TO 'pedidos_app'@'127.0.0.1';

FLUSH PRIVILEGES;