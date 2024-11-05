-- Usuario en localhost --
-- Crear un nuevo usuario con una contraseña segura
CREATE USER 'pepe'@'localhost' IDENTIFIED BY 'password_de_pepe';

-- Conceder todos los privilegios en la base de datos 
GRANT ALL PRIVILEGES ON proyectoPedidosDeComidas.* TO 'pepe'@'localhost' WITH GRANT OPTION;

-- Aplicar los cambios de privilegios (no es obligatorio en versiones modernas de MySQL)
-- FLUSH PRIVILEGES;

-- Verificar los privilegios del nuevo usuario
SHOW GRANTS FOR 'pepe'@'localhost';

-- Usuario en 127.0.0.1 -- (Esto permite acceder tanto con localhost como la dirección IPv4)
-- Crear un nuevo usuario con una contraseña segura
CREATE USER 'pepe'@'127.0.0.1' IDENTIFIED BY 'password_de_pepe';

-- Conceder todos los privilegios en la base de datos 
GRANT ALL PRIVILEGES ON proyectoPedidosDeComidas.* TO 'pepe'@'127.0.0.1' WITH GRANT OPTION;

-- Aplicar los cambios de privilegios (no es obligatorio en versiones modernas de MySQL)
-- FLUSH PRIVILEGES;

-- Verificar los privilegios del nuevo usuario
SHOW GRANTS FOR 'pepe'@'127.0.0.1';