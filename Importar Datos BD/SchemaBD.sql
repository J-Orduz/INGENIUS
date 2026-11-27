CREATE TABLE PROYECTOS_CURRICULARES( 
     id_proyecto INT PRIMARY KEY AUTO_INCREMENT, 
     nombre_proyecto VARCHAR(50) NOT NULL,
     imagen VARCHAR(2000) NULL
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
     nombre_revista VARCHAR(300),
     tipo_revista INT, 
     clasificacion VARCHAR(4),
     verificacion INT, 
     issn VARCHAR(15),
     estado INT,
     revista_nacional_id INT,
     revista_homologada_id INT,
     FOREIGN KEY (id_grupo) REFERENCES GRUPOINVESTIGACION(id_grupo) ON DELETE CASCADE ON UPDATE CASCADE,
     FOREIGN KEY (revista_nacional_id) REFERENCES revista_nacional(revista_nacional_id) ON DELETE SET NULL ON UPDATE CASCADE,
     FOREIGN KEY (revista_homologada_id) REFERENCES revista_homologada(revista_homologada_id) ON DELETE SET NULL ON UPDATE CASCADE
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

CREATE TABLE INVESTIGADORES(
     id_investigador VARCHAR(36) DEFAULT (UUID()) PRIMARY KEY,
     nombre VARCHAR(300) NOT NULL UNIQUE,
     link_cvlac VARCHAR(200),
     link_google_scholar VARCHAR(200),
     link_orcid VARCHAR(200)
);

CREATE TABLE PROYECTOS_INVESTIGACION(
     id_proyecto_investigacion VARCHAR(36) DEFAULT(UUID()) PRIMARY KEY,
     nombre_proyecto VARCHAR(700) NOT NULL UNIQUE,
     estado VARCHAR(100) CHECK(estado IN('VIGENTE', 'CANCELADO', 'FINALIZADO', 'SUSPENDIDO', 'CRITICO', 'PROCESO DE FINALIZACION')) DEFAULT('VIGENTE'),
     codigo VARCHAR(20) NOT NULL UNIQUE,
     fecha_inicio DATE NOT NULL,
     fecha_finalizacion DATE NOT NULL,
     convocatoria VARCHAR(10),
     fecha_aprob_cierre_comite DATE,
     num_acta_cierre VARCHAR(15),
     valor_total DECIMAL(12,2),
     resumen TEXT,
     problema_investigacion TEXT,
     pregunta_problema TEXT,
     objetivo_general TEXT,
     investigador_principal_id VARCHAR(36),
     tipo_proyecto_id VARCHAR(36),
     subtipo_proyecto_id VARCHAR(36),
     FOREIGN KEY(investigador_principal_id) REFERENCES INVESTIGADORES(id_investigador) ON DELETE RESTRICT ON UPDATE CASCADE,
     FOREIGN KEY(tipo_proyecto_id) REFERENCES TIPOS_PROYECTOS_INVESTIGACION(id_tipo_proyecto) ON DELETE RESTRICT ON UPDATE CASCADE,
     FOREIGN KEY(subtipo_proyecto_id) REFERENCES SUBTIPOS_PROYECTOS_INVESTIGACION(id_subtipo_proyecto) ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE COINVESTIGADORES(
     investigador_id VARCHAR(36),
     proyecto_investigacion_id VARCHAR(36),
     PRIMARY KEY(investigador_id, proyecto_investigacion_id),
     FOREIGN KEY(investigador_id) REFERENCES INVESTIGADORES(id_investigador),
     FOREIGN KEY(proyecto_investigacion_id) REFERENCES PROYECTOS_INVESTIGACION(id_proyecto_investigacion)
);

CREATE TABLE ESTUDIANTES(
     id_estudiante VARCHAR(36) DEFAULT(UUID()) PRIMARY KEY,
     nombre_estudiante VARCHAR(300) NOT NULL UNIQUE
);

CREATE TABLE ESTUDIANTESPROYECTO(
     estudiante_id VARCHAR(36),
     proyecto_investigacion_id VARCHAR(36),
     PRIMARY KEY(estudiante_id, proyecto_investigacion_id),
     FOREIGN KEY(estudiante_id) REFERENCES ESTUDIANTES(id_estudiante),
     FOREIGN KEY(proyecto_investigacion_id) REFERENCES PROYECTOS_INVESTIGACION(id_proyecto_investigacion)
);

CREATE TABLE SEMILLEROS(
     id_semillero VARCHAR(36) DEFAULT(UUID()) PRIMARY KEY,
     nombre_semillero VARCHAR(500) NOT NULL UNIQUE,
     grupo_id INT,
     FOREIGN KEY(grupo_id) REFERENCES GRUPOINVESTIGACION(id_grupo)
);

CREATE TABLE PROYECTOSINVESTIGACIONSEMILLERO(
     semillero_id VARCHAR(36),
     proyecto_investigacion_id VARCHAR(36),
     PRIMARY KEY(semillero_id, proyecto_investigacion_id),
     FOREIGN KEY(semillero_id) REFERENCES SEMILLEROS(id_semillero),
     FOREIGN KEY(proyecto_investigacion_id) REFERENCES PROYECTOS_INVESTIGACION(id_proyecto_investigacion)
);

CREATE TABLE PROYECTOSINVESTIGACIONGRUPO(
     grupo_id INT,
     proyecto_investigacion_id VARCHAR(36),
     PRIMARY KEY(grupo_id, proyecto_investigacion_id),
     FOREIGN KEY(grupo_id) REFERENCES GRUPOINVESTIGACION(id_grupo),
     FOREIGN KEY(proyecto_investigacion_id) REFERENCES PROYECTOS_INVESTIGACION(id_proyecto_investigacion)
);

CREATE TABLE INFORMES_PARCIALES(
     id_informe VARCHAR(36) DEFAULT(UUID()) PRIMARY KEY,
     nombre_informe VARCHAR(300),
     fecha_solicitud DATE,
     estado VARCHAR(100) CHECK(estado IN('PRESENTADO', 'NO SE HA PRESENTADO')) DEFAULT('NO SE HA PRESENTADO'),
     proyecto_investigacion_id VARCHAR(36),
     FOREIGN KEY(proyecto_investigacion_id) REFERENCES PROYECTOS_INVESTIGACION(id_proyecto_investigacion)
);

CREATE TABLE TIPOS_PRODUCTOS(
     id_tipo_producto VARCHAR(36) DEFAULT(UUID()) PRIMARY KEY,
     nombre_tipo_producto VARCHAR(200) NOT NULL UNIQUE
);

CREATE TABLE PRODUCTOS_ESPERADOS(
     proyecto_investigacion_id VARCHAR(36),
     tipo_producto_id VARCHAR(36),
     cantidad INT,
     PRIMARY KEY(proyecto_investigacion_id, tipo_producto_id),
     FOREIGN KEY(proyecto_investigacion_id) REFERENCES PROYECTOS_INVESTIGACION(id_proyecto_investigacion),
     FOREIGN KEY(tipo_producto_id) REFERENCES TIPOS_PRODUCTOS (id_tipo_producto)
);

CREATE TABLE PRODUCTOS_ENTREGADOS(
     proyecto_investigacion_id VARCHAR(36),
     tipo_producto_id VARCHAR(36),
     nombre_producto VARCHAR(700),
     PRIMARY KEY(proyecto_investigacion_id, tipo_producto_id, nombre_producto),
     FOREIGN KEY(proyecto_investigacion_id) REFERENCES PROYECTOS_INVESTIGACION(id_proyecto_investigacion),
     FOREIGN KEY(tipo_producto_id) REFERENCES TIPOS_PRODUCTOS(id_tipo_producto)
);

CREATE TABLE TIPOS_NOVEDAD(
     id_tipo_novedad VARCHAR(36) DEFAULT(UUID()) PRIMARY KEY,
     nombre_tipo_novedad VARCHAR(300) NOT NULL UNIQUE
);

CREATE TABLE NOVEDADES_PROYECTO_INVESTIGACION(
     id_novedad VARCHAR(36) DEFAULT(UUID()) PRIMARY KEY,
     fecha_novedad DATETIME DEFAULT CURRENT_TIMESTAMP,
     motivo VARCHAR(500),
     descripcion VARCHAR(500),
     proyecto_investigacion_id VARCHAR(36),
     tipo_novedad_id VARCHAR(36),
     fecha_aprob_consejo DATE,
     num_acta_consejo VARCHAR(15),
     fecha_aprob_comite DATE,
     num_acta_comite VARCHAR(15),
     FOREIGN KEY(proyecto_investigacion_id) REFERENCES PROYECTOS_INVESTIGACION(id_proyecto_investigacion),
     FOREIGN KEY(tipo_novedad_id) REFERENCES TIPOS_NOVEDAD(id_tipo_novedad)
);

CREATE TABLE ALERTAS(
     id_alerta VARCHAR(36) DEFAULT(UUID()) PRIMARY KEY,
     tipo_alerta VARCHAR(100) CHECK(tipo_alerta IN('FINALIZACION_PROYECTO', 'SOLICITUD_INFORME')) NOT NULL,
     estado VARCHAR(100) CHECK(estado IN('PENDIENTE', 'ENVIADA')) DEFAULT('PENDIENTE'),
     nombre_alerta VARCHAR(300) NOT NULL,
     fecha_programada DATE NOT NULL,
     created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
     actualizado_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
     proyecto_investigacion_id VARCHAR(36),
     FOREIGN KEY(proyecto_investigacion_id) REFERENCES PROYECTOS_INVESTIGACION(id_proyecto_investigacion) ON DELETE CASCADE ON UPDATE CASCADE,
     UNIQUE(proyecto_investigacion_id, tipo_alerta, nombre_alerta)
);

CREATE TABLE TIPOS_PROYECTOS_INVESTIGACION(
     id_tipo_proyecto VARCHAR(36) DEFAULT(UUID()) PRIMARY KEY,
     nombre_tipo VARCHAR(30)
);

CREATE TABLE SUBTIPOS_PROYECTOS_INVESTIGACION(
     id_subtipo_proyecto VARCHAR(36) DEFAULT(UUID()) PRIMARY KEY,
     nombre_subtipo VARCHAR(36)
);

CREATE TABLE PRO_CURRICULARES_PRO_INVESTIGACION(
     proyecto_investigacion_id VARCHAR(36),
     proyecto_curricular_id INT,
     PRIMARY KEY(proyecto_investigacion_id, proyecto_curricular_id),
     FOREIGN KEY(proyecto_investigacion_id) REFERENCES PROYECTOS_INVESTIGACION(id_proyecto_investigacion) ON DELETE RESTRICT ON UPDATE CASCADE,
     FOREIGN KEY(proyecto_curricular_id) REFERENCES PROYECTOS_CURRICULARES(id_proyecto) ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE OBJETIVOS_DESARROLLO_SOSTENIBLE(
     id_ods VARCHAR(36) DEFAULT(UUID()) PRIMARY KEY,
     nombre_ods VARCHAR(300)
);

CREATE TABLE ODS_PROYECTO_INVESTIGACION(
     proyecto_investigacion_id VARCHAR(36),
     ods_id VARCHAR(36),
     PRIMARY KEY(proyecto_investigacion_id, ods_id),
     FOREIGN KEY(proyecto_investigacion_id) REFERENCES PROYECTOS_INVESTIGACION(id_proyecto_investigacion) ON DELETE RESTRICT ON UPDATE CASCADE,
     FOREIGN KEY(ods_id) REFERENCES OBJETIVOS_DESARROLLO_SOSTENIBLE(id_ods) ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE LINEAS_INVESTIGACION(
     id_linea_investigacion VARCHAR(36) DEFAULT(UUID()) PRIMARY KEY,
     nombre_linea_investigacion VARCHAR(300)
);

CREATE TABLE LINEAS_PROYECTO_INVESTIGACION(
     proyecto_investigacion_id VARCHAR(36),
     linea_investigacion_id VARCHAR(36),
     PRIMARY KEY(proyecto_investigacion_id, linea_investigacion_id),
     FOREIGN KEY(proyecto_investigacion_id) REFERENCES PROYECTOS_INVESTIGACION(id_proyecto_investigacion) ON DELETE RESTRICT ON UPDATE CASCADE,
     FOREIGN KEY(linea_investigacion_id) REFERENCES LINEAS_INVESTIGACION(id_linea_investigacion) ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE FINANCIADORES(
     id_financiador VARCHAR(36) DEFAULT(UUID()) PRIMARY KEY,
     nombre_financiador VARCHAR(400)
);

CREATE TABLE FINANCIADORES_PROYECTO_INVESTIGACION(
     proyecto_investigacion_id VARCHAR(36),
     financiador_id VARCHAR(36),
     dinero DECIMAL(12,2),
     especie DECIMAL(12,2),
     monto_total DECIMAL(12,2),
     PRIMARY KEY(proyecto_investigacion_id, financiador_id),
     FOREIGN KEY(proyecto_investigacion_id) REFERENCES PROYECTOS_INVESTIGACION(id_proyecto_investigacion) ON DELETE RESTRICT ON UPDATE CASCADE,
     FOREIGN KEY(financiador_id) REFERENCES FINANCIADORES(id_financiador) ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE USUARIOS (
    id_usuario VARCHAR(36) DEFAULT(UUID()) PRIMARY KEY,
    username VARCHAR(100) NOT NULL,
    email VARCHAR(255) NULL,
    password_hash VARCHAR(100) NULL,
    rol VARCHAR(20) NOT NULL DEFAULT 'INVITADO' CHECK(rol IN('ADMIN', 'INVITADO', 'SUPERADMIN')),
    origen VARCHAR(20) NOT NULL DEFAULT 'LOCAL' CHECK(origen IN('LOCAL','OAUTH')),
    foto_url VARCHAR(500) NULL,
    creado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_usuarios_username (username),
    UNIQUE KEY uq_usuarios_email (email)
);

CREATE TABLE TIPOS_IMPACTO(
     id_tipo_impacto VARCHAR(36) DEFAULT(UUID()) PRIMARY KEY,
     nombre_tipo_impacto VARCHAR(300) NOT NULL UNIQUE
);

CREATE TABLE IMPACTOS_PROYECTO_INVESTIGACION(
     proyecto_investigacion_id VARCHAR(36),
     tipo_impacto_id VARCHAR(36),
     tipo_plazo VARCHAR(100) CHECK(tipo_plazo IN ('Corto Plazo', 'Mediano Plazo', 'Largo Plazo')),
     justificacion TEXT,
     PRIMARY KEY(proyecto_investigacion_id, tipo_impacto_id),
     FOREIGN KEY(proyecto_investigacion_id) REFERENCES PROYECTOS_INVESTIGACION(id_proyecto_investigacion) ON DELETE RESTRICT ON UPDATE CASCADE,
     FOREIGN KEY(tipo_impacto_id) REFERENCES TIPOS_IMPACTO(id_tipo_impacto) ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE revista_nacional (
     revista_nacional_id BIGINT NOT NULL AUTO_INCREMENT,
     nombre VARCHAR(300) NOT NULL,
     PRIMARY KEY (revista_nacional_id)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE revista_homologada (
     revista_homologada_id BIGINT NOT NULL AUTO_INCREMENT,
     nombre VARCHAR(300) NOT NULL,
     PRIMARY KEY (revista_homologada_id)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE issn (
     id_issn BIGINT NOT NULL AUTO_INCREMENT,
     revista_nacional_id BIGINT DEFAULT NULL,
     revista_homologada_id BIGINT DEFAULT NULL,
     issn_normalizado CHAR(8) NOT NULL,
     tipo_issn ENUM('P', 'E', 'L') DEFAULT NULL,
     PRIMARY KEY (id_issn),
     UNIQUE KEY uq_issn_norm (issn_normalizado),
     KEY idx_issn_norm (issn_normalizado),
     KEY fk_issn_rev_nac (revista_nacional_id),
     KEY fk_issn_rev_hom (revista_homologada_id),
     CONSTRAINT fk_issn_rev_nac FOREIGN KEY (revista_nacional_id)
         REFERENCES revista_nacional (revista_nacional_id) ON DELETE CASCADE,
     CONSTRAINT fk_issn_rev_hom FOREIGN KEY (revista_homologada_id)
         REFERENCES revista_homologada (revista_homologada_id) ON DELETE CASCADE,
     CONSTRAINT chk_one_rev CHECK (
         (revista_nacional_id IS NOT NULL AND revista_homologada_id IS NULL)
         OR (revista_nacional_id IS NULL AND revista_homologada_id IS NOT NULL)
     )
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE publicacion (
     id_publicacion BIGINT NOT NULL AUTO_INCREMENT,
     revista_nacional_id BIGINT NOT NULL,
     anio YEAR NOT NULL,
     clasificacion ENUM('A1', 'A2', 'B', 'C') NOT NULL,
     PRIMARY KEY (id_publicacion),
     UNIQUE KEY uq_pub_rev_anio (revista_nacional_id, anio),
     KEY idx_publicacion_rev (revista_nacional_id),
     KEY idx_publicacion_anio (anio),
     CONSTRAINT fk_pub_rev_nac FOREIGN KEY (revista_nacional_id)
         REFERENCES revista_nacional (revista_nacional_id) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE vigencia (
     id_vigencia BIGINT NOT NULL AUTO_INCREMENT,
     revista_homologada_id BIGINT NOT NULL,
     fecha_inicial DATE NOT NULL,
     fecha_final DATE NOT NULL,
     clasificacion ENUM('A1', 'A2', 'B', 'C') NOT NULL,
     PRIMARY KEY (id_vigencia),
     UNIQUE KEY uq_vigencia_rev_periodo (revista_homologada_id, fecha_inicial, fecha_final),
     KEY idx_vigencia_rev (revista_homologada_id),
     KEY idx_vigencia_range (fecha_inicial, fecha_final),
     CONSTRAINT fk_vig_rev_hom FOREIGN KEY (revista_homologada_id)
         REFERENCES revista_homologada (revista_homologada_id) ON DELETE CASCADE,
     CONSTRAINT chk_vig_dates CHECK (fecha_final >= fecha_inicial)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE VERIFICACIONES(
     id_verificacion INT PRIMARY KEY AUTO_INCREMENT,
     nombre_verificacion VARCHAR(200) NOT NULL UNIQUE,
     fecha_verificacion DATE DEFAULT (CURRENT_DATE)
);