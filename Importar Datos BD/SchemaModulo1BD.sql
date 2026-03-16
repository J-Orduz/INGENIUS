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
     lineas_investigacion VARCHAR(400) NOT NULL, 
     num_proyectos_recursos_internos INT, 
     estado int NOT NULL, 
	FOREIGN KEY (id_proyecto) REFERENCES PROYECTOS_CURRICULARES(id_proyecto) 
); 

CREATE TABLE ARTICULOS( 
     id_articulo INT PRIMARY KEY AUTO_INCREMENT, 
     id_grupo INT, 
     tipo_produccion INT DEFAULT 1, 
     titulo VARCHAR(120) NOT NULL, 
     anio YEAR, 
     doi VARCHAR(50), 
     autores VARCHAR(150),
     nombre_revista VARCHAR(200),
     tipo_revista INT, 
     verificacion INT, 
     estado INT, 
     FOREIGN KEY (id_grupo) REFERENCES GRUPOINVESTIGACION(id_grupo) 
); 
 
CREATE TABLE SOFTWARE( 
     id_software INT PRIMARY KEY AUTO_INCREMENT, 
     id_grupo INT, 
     tipo_produccion INT DEFAULT 2, 
     nombre_software VARCHAR(50) NOT NULL, 
     anio YEAR, 
     disponibilidad VARCHAR(50), 
     sitio_web VARCHAR(90), 
     nombre_comercial VARCHAR(50), 
     nombre_proyecto VARCHAR(50), 
     institucion VARCHAR(70), 
     autores VARCHAR(150), 
     verificacion INT, 
     estado INT, 
     FOREIGN KEY (id_grupo) REFERENCES GRUPOINVESTIGACION(id_grupo) 
); 
 
CREATE TABLE TRABAJOS_DIRIGIDOS( 
     id_trabajo INT PRIMARY KEY AUTO_INCREMENT, 
     id_grupo INT, 
     tipo_produccion INT DEFAULT 4, 
     titulo VARCHAR(80), 
     duracion VARCHAR(25), 
     tipo_orientacion VARCHAR(25), 
     estudiantes VARCHAR(150), 
     institucion VARCHAR(70), 
     tutor VARCHAR(100), 
     verificacion INT, 
     estado INT, 
     FOREIGN KEY (id_grupo) REFERENCES GRUPOINVESTIGACION(id_grupo) 
); 

CREATE TABLE EVENTOS_CIENTIFICOS( 
     id_evento INT PRIMARY KEY AUTO_INCREMENT, 
     id_grupo INT, 
     tipo_produccion INT DEFAULT 3, 
     tipo VARCHAR(20), 
     titulo VARCHAR(80), 
     ciudad VARCHAR(40), 
     duracion VARCHAR(25), 
     ambito VARCHAR(25), 
     tipo_participacion VARCHAR(25), 
     institucion VARCHAR(70), 
     tipo_vinculacion VARCHAR(30), 
     verificacion INT, 
     estado INT, 
     FOREIGN KEY (id_grupo) REFERENCES GRUPOINVESTIGACION(id_grupo) 
); 

CREATE TABLE CAPITULOS_LIBROS( 
     id_capitulo INT PRIMARY KEY AUTO_INCREMENT, 
     id_grupo INT, 
     tipo_produccion INT DEFAULT 1, 
     titulo VARCHAR(80), 
     anio YEAR, 
     libro VARCHAR(50), 
     isbn VARCHAR(20), 
     editorial VARCHAR(50), 
     autores VARCHAR(150), 
     verificacion INT, 
     estado INT, 
     FOREIGN KEY (id_grupo) REFERENCES GRUPOINVESTIGACION(id_grupo) 
); 

CREATE TABLE LIBROS( 
     id_libro INT PRIMARY KEY AUTO_INCREMENT, 
     id_grupo INT, 
     tipo_produccion INT DEFAULT 1, 
     titulo VARCHAR(80), 
     anio YEAR, 
     isbn VARCHAR(20), 
     editorial VARCHAR(50), 
     autores VARCHAR(150), 
     verificacion INT, 
     estado INT, 
     FOREIGN KEY (id_grupo) REFERENCES GRUPOINVESTIGACION(id_grupo) 
); 

CREATE TABLE PROTOTIPOS( 
     id_prototipo INT PRIMARY KEY AUTO_INCREMENT, 
     id_grupo INT, 
     nombre_prototipo VARCHAR(50), 
     tipo_produccion INT DEFAULT 2, 
     anio YEAR, 
     disponibilidad VARCHAR(50), 
     autores VARCHAR(150), 
     FOREIGN KEY (id_grupo) REFERENCES GRUPOINVESTIGACION(id_grupo) 
); 