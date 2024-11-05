-- Indicar que base de datos usamos
USE proyectoPedidosDeComidas;

-- Borramos datos existentes en la tabla
DELETE FROM gestionMenu;

/* Insertar datos de prueba */
INSERT INTO gestionMenu (plato, descripcion, precio) VALUES
('pan', 'integral con masa madre', 1100),
('pizza', 'cuatro quesos', 2222),
('milanga', 'tipo napolitana', 3333),
('fdeos', 'tipo oriental', 4444);
