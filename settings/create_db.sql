-- Creación de la base de datos
CREATE DATABASE IF NOT EXISTS proyectoPedidosDeComidas
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- Indicar que base de datos usamos
USE proyectoPedidosDeComidas;


CREATE TABLE Usuarios (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    contraseña VARCHAR(255) NOT NULL,
    rol ENUM('usuario', 'administrador') DEFAULT 'usuario' NOT NULL -- Define si es cliente o admin

);

CREATE TABLE Categorias (
    id_categoria INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL
);


CREATE TABLE Platos (
    id_plato INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT NOT NULL,
    precio DECIMAL(10, 2) NOT NULL,
    imagen VARCHAR(255), -- Ruta o URL de la imagen
    id_categoria INT NOT NULL,
    calificacion_promedio DECIMAL(3, 2) DEFAULT 0, -- Promedio de las valoraciones
    FOREIGN KEY (id_categoria) REFERENCES Categorias(id_categoria)
);
