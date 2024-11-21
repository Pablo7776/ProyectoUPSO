-- Creación de la base de datos
CREATE DATABASE IF NOT EXISTS proyectoPedidosDeComidas
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- Indicar que base de datos usamos
USE proyectoPedidosDeComidas;

-- Crear una tabla
-- Crear una tabla con categorías
CREATE TABLE IF NOT EXISTS gestionMenu (
    id INT AUTO_INCREMENT PRIMARY KEY,
    plato VARCHAR(100) NOT NULL,
    descripcion VARCHAR(100) NOT NULL,
    precio INT(8) NOT NULL,
    categoria ENUM('entrada', 'plato principal', 'postre') NOT NULL
);


CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);
