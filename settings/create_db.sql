-- Creación de la base de datos
CREATE DATABASE IF NOT EXISTS proyectoPedidosDeComidas
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- Indicar que base de datos usamos
USE proyectoPedidosDeComidas;


CREATE TABLE Administradores (
    id_administrador INT PRIMARY KEY AUTO_INCREMENT,
    nombre_del_comercio VARCHAR(255) NOT NULL,
    imagen VARCHAR(255),
    descripcion TEXT,
    direccion VARCHAR(100) NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    contrasena VARCHAR(255) NOT NULL,
    suma_calificaciones DECIMAL(10, 2) DEFAULT 0,
    cantidad_de_votantes INT DEFAULT 0,
    activo BOOLEAN DEFAULT 1 -- Campo para borrado lógico
);



CREATE TABLE Usuarios (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    direccion VARCHAR(100) NOT NULL,
    contrasena VARCHAR(255) NOT NULL,
    activo BOOLEAN DEFAULT 1 -- Campo para borrado lógico

);

CREATE TABLE Categorias (
    id_categoria INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    id_administrador INT, -- Clave foránea que relaciona la categoría con el usuario creador
    activo BOOLEAN DEFAULT 1, -- Campo para borrado lógico
    FOREIGN KEY (id_administrador) REFERENCES Administradores(id_administrador) ON DELETE SET NULL
);


CREATE TABLE Platos (
    id_plato INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT NOT NULL,
    precio DECIMAL(10, 2) NOT NULL,
    imagen VARCHAR(255), -- Ruta o URL de la imagen
    id_categoria INT NOT NULL,
    id_administrador INT NOT NULL, -- Relación con la tabla Administradores
    suma_calificaciones DECIMAL(10, 2) DEFAULT 0, -- Total acumulado de las valoraciones
    cantidad_de_votantes INT DEFAULT 0, -- Número de votantes
    activo BOOLEAN DEFAULT 1, -- Campo para borrado lógico
    FOREIGN KEY (id_categoria) REFERENCES Categorias(id_categoria),
    FOREIGN KEY (id_administrador) REFERENCES Administradores(id_administrador)
);




CREATE TABLE Pedidos (
    id_pedido INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,
    id_administrador INT NOT NULL, -- Comercio al que se le hace el pedido
    fecha_hora DATETIME DEFAULT CURRENT_TIMESTAMP,
    estado ENUM('pendiente', 'en preparación', 'enviado', 'entregado', 'cancelado') DEFAULT 'pendiente',
    precio_total DECIMAL(10, 2) NOT NULL,
    metodo_pago ENUM('tarjeta', 'efectivo', 'otro') NOT NULL,
    pagado BOOLEAN DEFAULT 0, -- 1 cuando el pago fue registrado
    fecha_pago DATETIME NULL, -- Momento en que se registró el pago
    activo BOOLEAN DEFAULT 1, -- Campo para borrado lógico
    FOREIGN KEY (id_usuario) REFERENCES Usuarios(id_usuario),
    FOREIGN KEY (id_administrador) REFERENCES Administradores(id_administrador)
);


CREATE TABLE Detalle_Pedido (
    id_detalle INT AUTO_INCREMENT PRIMARY KEY,
    id_pedido INT NOT NULL,
    id_plato INT NOT NULL,
    cantidad INT NOT NULL,
    subtotal DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (id_pedido) REFERENCES Pedidos(id_pedido),
    FOREIGN KEY (id_plato) REFERENCES Platos(id_plato)
);



CREATE TABLE Comentarios (
    id_comentario INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,
    id_plato INT NOT NULL,
    comentario TEXT,
    calificacion INT CHECK (calificacion BETWEEN 1 AND 5), -- Escala de 1 a 5
    fecha_hora DATETIME DEFAULT CURRENT_TIMESTAMP,
    activo BOOLEAN DEFAULT 1, -- Campo para borrado lógico
    FOREIGN KEY (id_usuario) REFERENCES Usuarios(id_usuario),
    FOREIGN KEY (id_plato) REFERENCES Platos(id_plato)
);

-- EXTRA PARA CORREGIR
CREATE TABLE Calificaciones (
    id_calificacion INT PRIMARY KEY AUTO_INCREMENT,
    id_usuario INT NOT NULL,
    id_administrador INT NOT NULL,
    calificacion DECIMAL(3, 2) NOT NULL,
    fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
    activo BOOLEAN DEFAULT 1, -- Campo para borrado lógico
    UNIQUE (id_usuario, id_administrador), -- Evita calificaciones duplicadas
    FOREIGN KEY (id_usuario) REFERENCES Usuarios(id_usuario) ON DELETE CASCADE,
    FOREIGN KEY (id_administrador) REFERENCES Administradores(id_administrador) ON DELETE CASCADE
);



CREATE TABLE Notificaciones (
    id_notificacion INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,          -- A quién se le avisa
    id_pedido INT NOT NULL,           -- Sobre qué pedido
    mensaje VARCHAR(255) NOT NULL,
    leida BOOLEAN DEFAULT 0,          -- 0 = nueva, 1 = ya vista
    fecha_hora DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_usuario) REFERENCES Usuarios(id_usuario),
    FOREIGN KEY (id_pedido) REFERENCES Pedidos(id_pedido)
);