CREATE DATABASE IF NOT EXISTS heladeria
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE heladeria;

CREATE TABLE IF NOT EXISTS helados (
    id INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(80) NOT NULL,
    sabor VARCHAR(30) NOT NULL,
    presentacion VARCHAR(20),
    precio DECIMAL(10,2) NOT NULL,
    stock INT NOT NULL DEFAULT 0,
    imagen VARCHAR(80) NOT NULL,
    disponible BOOLEAN NOT NULL DEFAULT TRUE,
    registro_helado TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT precio_positivo CHECK (precio > 0),
    CONSTRAINT stock_no_negativo CHECK (stock >= 0)
);
