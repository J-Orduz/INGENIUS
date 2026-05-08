CREATE TABLE PROYECTOS_CURRICULARES( 
     id_proyecto INT PRIMARY KEY AUTO_INCREMENT, 
     nombre_proyecto VARCHAR(50) NOT NULL 
); 

CREATE TABLE GRUPOINVESTIGACION( 
     id_grupo INT PRIMARY KEY NOT NULL AUTO_INCREMENT, 
     id_proyecto INT, 
     cod_minciencias VARCHAR(30), 
     nombre_grupo VARCHAR(150) NOT NULL, 
     sigla VARCHAR(25) NOT NULL, 
     director VARCHAR(100) NOT NULL, 
     clasificacion VARCHAR(25) NOT NULL, 
     lineas_investigacion VARCHAR(1000) NOT NULL, 
     num_proyectos_recursos_especie INT, 
     correo VARCHAR(100),
     areas_conocimiento VARCHAR(400),
     link_gruplac VARCHAR(200),
     link_pagina_web VARCHAR(200),
     estado int NOT NULL, 
     varios_proyectos_curriculares BOOL DEFAULT 0,
	FOREIGN KEY (id_proyecto) REFERENCES PROYECTOS_CURRICULARES(id_proyecto) 
); 

CREATE TABLE PROYECTOS_GRUPO(
     id_proyecto INT,
     id_grupo INT,
     PRIMARY KEY (id_proyecto, id_grupo),
     FOREIGN KEY (id_proyecto) REFERENCES PROYECTOS_CURRICULARES(id_proyecto),
     FOREIGN KEY (id_grupo) REFERENCES GRUPOINVESTIGACION (id_grupo)
);

CREATE TABLE ARTICULOS( 
     id_articulo INT PRIMARY KEY AUTO_INCREMENT, 
     id_grupo INT, 
     tipo_produccion INT DEFAULT 1, 
     titulo VARCHAR(300) NOT NULL, 
     anio YEAR, 
     doi VARCHAR(50), 
     autores VARCHAR(300), 
     nombre_revista VARCHAR(200),
     tipo_revista INT, 
     clasificacion VARCHAR(4),
     verificacion INT, 
     issn VARCHAR(15),
     estado INT, 
     FOREIGN KEY (id_grupo) REFERENCES GRUPOINVESTIGACION(id_grupo) ON DELETE CASCADE ON UPDATE CASCADE
); 

CREATE TABLE SOFTWARE( 
     id_software INT PRIMARY KEY AUTO_INCREMENT, 
     id_grupo INT, 
     tipo_produccion INT DEFAULT 2, 
     nombre_software VARCHAR(250) NOT NULL, 
     anio YEAR, 
     disponibilidad VARCHAR(70), 
     sitio_web VARCHAR(150), 
     nombre_comercial VARCHAR(150), 
     nombre_proyecto VARCHAR(150), 
     institucion VARCHAR(100), 
     autores VARCHAR(150), 
     verificacion INT, 
     estado INT, 
     FOREIGN KEY (id_grupo) REFERENCES GRUPOINVESTIGACION(id_grupo) ON DELETE CASCADE ON UPDATE CASCADE
); 

CREATE TABLE TRABAJOS_DIRIGIDOS( 
     id_trabajo INT PRIMARY KEY AUTO_INCREMENT, 
     id_grupo INT, 
     tipo_produccion INT DEFAULT 4, 
     titulo VARCHAR(400), 
     duracion VARCHAR(70), 
     tipo_orientacion VARCHAR(50), 
     estudiantes VARCHAR(200), 
     institucion VARCHAR(150), 
     tutor VARCHAR(200), 
     verificacion INT, 
     estado INT, 
     FOREIGN KEY (id_grupo) REFERENCES GRUPOINVESTIGACION(id_grupo) ON DELETE CASCADE ON UPDATE CASCADE
); 

CREATE TABLE EVENTOS_CIENTIFICOS( 
     id_evento INT PRIMARY KEY AUTO_INCREMENT, 
     id_grupo INT, 
     tipo_produccion INT DEFAULT 3, 
     tipo VARCHAR(50), 
     titulo VARCHAR(300), 
     ciudad VARCHAR(100), 
     duracion VARCHAR(50), 
     ambito VARCHAR(100), 
     tipo_participacion VARCHAR(200), 
     institucion VARCHAR(500), 
     tipo_vinculacion VARCHAR(200), 
     verificacion INT, 
     estado INT, 
     FOREIGN KEY (id_grupo) REFERENCES GRUPOINVESTIGACION(id_grupo) ON DELETE CASCADE ON UPDATE CASCADE
); 

CREATE TABLE CAPITULOS_LIBROS( 
     id_capitulo INT PRIMARY KEY AUTO_INCREMENT, 
     id_grupo INT, 
     tipo_produccion INT DEFAULT 1, 
     titulo VARCHAR(300), 
     anio YEAR, 
     libro VARCHAR(120), 
     isbn VARCHAR(20), 
     editorial VARCHAR(50), 
     autores VARCHAR(150), 
     verificacion INT, 
     estado INT, 
     FOREIGN KEY (id_grupo) REFERENCES GRUPOINVESTIGACION(id_grupo) ON DELETE CASCADE ON UPDATE CASCADE
); 

CREATE TABLE LIBROS( 
     id_libro INT PRIMARY KEY AUTO_INCREMENT, 
     id_grupo INT, 
     tipo_produccion INT DEFAULT 1, 
     titulo VARCHAR(150), 
     anio YEAR, 
     isbn VARCHAR(20), 
     editorial VARCHAR(50), 
     autores VARCHAR(150), 
     verificacion INT, 
     estado INT, 
     FOREIGN KEY (id_grupo) REFERENCES GRUPOINVESTIGACION(id_grupo) ON DELETE CASCADE ON UPDATE CASCADE
); 

CREATE TABLE PROTOTIPOS( 
     id_prototipo INT PRIMARY KEY AUTO_INCREMENT, 
     id_grupo INT, 
     nombre_prototipo VARCHAR(200), 
     tipo_produccion INT DEFAULT 2, 
     anio YEAR, 
     disponibilidad VARCHAR(50), 
     autores VARCHAR(150), 
     FOREIGN KEY (id_grupo) REFERENCES GRUPOINVESTIGACION(id_grupo) ON DELETE CASCADE ON UPDATE CASCADE
); 