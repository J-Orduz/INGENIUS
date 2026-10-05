# Arquitectura Backend — Hexagonal + Vertical Slicing

Para el backend de INGENIUS se optó por utilizar la arquitectura Hexagonal con vertical slicing.

**Hexagonal** significa que la lógica del negocio vive en el centro, aislada del mundo exterior, pues el centro no sabe qué es HTTP ni qué base de datos existe. Todo lo externo (la API, MySQL, los Excel, el scraping) se conecta al centro a través de puertos (contratos) y adaptadores (implementaciones). Si mañana se cambia la base de datos o el framework web, solo se reescribe el adaptador; el negocio no se toca.

**Vertical slicing** significa que el código se organiza por temas de negocio y no por capas técnicas globales. En vez de tener una carpeta de "controladores" y otra de "repositorios" mezclando todos los temas, cada tema (proyectos, personas, semilleros…) es una rebanada vertical completa con sus propias capas adentro. Un cambio en semilleros se hace solo dentro de **`semilleros/`**.

## ¿Por qué esta arquitectura para este proyecto? 
Porque el sistema creció como un monolito donde la validación, el SQL y el HTTP estaban entremezclados, donde cualquier cambio era riesgoso y nada se podía probar sin base de datos. Con esta estructura cada tema se entiende, se prueba y se modifica por separado, y las dependencias apuntan siempre hacia adentro (la infraestructura depende de la aplicación, la aplicación del dominio, y el dominio de nadie).

## ¿Qué hay en cada slice?
Las slices tienen siempre la misma forma:

- **`domain/`** — Lo que el negocio dice: la entidad (el objeto y sus reglas) y los puertos (lo que se puede hacer con ella, sin decir cómo).
- **`application/`** — Lo que pasa cuando alguien hace algo: los casos de uso que validan con el dominio y ejecutan el flujo usando los puertos.
- **`infrastructure/`** — el cómo y la puerta: `api/` recibe el HTTP, y `adapters/` ejecuta (SQL, Excel, PDF, scraping).

Y transversalmente: **`bootstrap/controlador.py`** arma y conecta las piezas una sola vez, `shared/` guarda lo común (respuestas, errores, conexión MySQL) y `main.py` solo monta los routers.

Punto de entrada: `backend.main:app` (uvicorn `backend.main:app`).
 Cada slice expone su router; `shared/infrastructure/api/legacy_app.py` solo conserva `/` y `/health`.

## 1. Las capas (vista horizontal) y los slices (vista vertical)

Cada slice atraviesa las 4 capas. Se muestran 3 slices completos; los otros
(`clasificacion_issn`, `revistas`, `catalogos`, `actualizacion_productos`, `cuadro_maestro`,
`novedades`, `semilleros`, `proyectos_curriculares`, `grupos_investigacion`, `...`)
repiten exactamente la misma estructura.

```mermaid
flowchart TB
    subgraph L1["CAPA DRIVING · infrastructure/api — adaptadores de entrada (FastAPI)"]
        direction LR
        A1[PI router<br/>20 rutas]
        A2[personas router<br/>10 rutas]
        A3[productividad router<br/>7 rutas]
        A4["…otros 8 routers"]
    end

    subgraph L2["CAPA APPLICATION — casos de uso (orquestan, no conocen HTTP ni SQL)"]
        direction LR
        B1[ProyectoInvestigacionService]
        B2[InvestigadorService<br/>EstudianteService]
        B3[ProductividadService]
        B4["…otros 8 servicios"]
    end

    subgraph L3["CAPA DOMAIN — núcleo (entidades, value objects, puertos Protocol, errores)"]
        direction LR
        C1[entities + ports<br/>ProyectoInvestigacionRepository<br/>InformeParcialRepository<br/>ExtractorProyectoPDF]
        C2[entities + ports<br/>InvestigadorRepository<br/>EstudianteRepository]
        C3[constants + ports<br/>ProductividadQuery<br/>ProductividadExporter]
        C4["…puertos de los otros 8"]
    end

    subgraph L4["CAPA DRIVEN · infrastructure/adapters, pdf, grup_lac, exports — adaptadores de salida"]
        direction LR
        D1[guardar_proyectos.py<br/>guardar_informes.py<br/>pdf/extractor.py]
        D2[guardar_investigador.py<br/>guardar_estudiante.py]
        D3[productividad_mysql.py<br/>excel_exporter.py]
        D4["…adaptadores de los otros 8"]
    end

    DB[(MySQL<br/>shared connection)]

    A1 --> B1 --> C1
    A2 --> B2 --> C2
    A3 --> B3 --> C3
    D1 -.->|implementa el Protocol| C1
    D2 -.->|implementa el Protocol| C2
    D3 -.->|implementa el Protocol| C3
    B1 ==>|llamada en ejecucion| D1
    D1 & D2 & D3 --> DB

    style L3 fill:#1d4ed8,color:#fff
    style L2 fill:#3b82f6,color:#fff
    style L1 fill:#16a34a,color:#fff
    style L4 fill:#ea580c,color:#fff
```

Lectura vertical = un slice (ej. columna 1: todo lo de proyectos_investigación).
Lectura horizontal = una capa (ej. banda azul oscura: todo el dominio).
**Vertical slicing** significa que un cambio en semilleros toca solo su columna.

## 2. Anatomía de un hexágono (detalle por capas y puertos)

```mermaid
flowchart TB
    subgraph OUT1["INFRASTRUCTURE · DRIVING (afuera → adentro)"]
        R[api/router.py<br/>FastAPI + Depends<br/>traduce HTTP ↔ servicio]
        X[pdf/extractor_adapter.py<br/>pdfplumber: bytes → datos]
    end

    subgraph APP["APPLICATION (casos de uso)"]
        S[ProyectoInvestigacionService<br/>crear / actualizar / asociar_* /<br/>obtener_detalle / extraer_desde_pdf]
    end

    subgraph DOM["DOMAIN (núcleo, sin dependencias externas)"]
        E[entities.py<br/>validar_creacion<br/>validar_actualizacion<br/>validar_informe<br/>ESTADOS_VALIDOS]
        P[ports.py<br/>ProyectoInvestigacionRepository<br/>InformeParcialRepository<br/>ProductoProyectoRepository<br/>ExtractorProyectoPDF]
    end

    subgraph OUT2["INFRASTRUCTURE · DRIVEN (adentro → afuera)"]
        M[mysql_repository.py<br/>implementa los 3 puertos]
        G[guardar_proyectos.py<br/>SQL CRUD + asociaciones]
        GI[guardar_informes.py<br/>SQL informes]
    end

    R --> S
    X --> S
    S --> E
    S -.->|usa Protocol| P
    M -.->|implementa| P
    M --> G & GI
    G & GI --> DB[(MySQL)]

    style DOM fill:#1d4ed8,color:#fff
    style APP fill:#3b82f6,color:#fff
    style OUT1 fill:#16a34a,color:#fff
    style OUT2 fill:#ea580c,color:#fff
```

- **`domain/`**: Define las entities (representación del modelo de un objeto del negocio) y lo que se puede hacer con esa entidad (puertos que definen el método o promesa, el tipo que recibe y el que devuelve).
- **`application/`**: Service ejecuta los casos de uso, recibe los datos (del router) los valida contra la entity y sigue el flujo permitido por el puerto (usando el adapter inyectado). Define el flujo pero no las herramientas.
- **`infrastructure/api/` + `pdf/`**: Adaptadores de entrada, convierten el mundo exterior en llamadas al servicio.
- **`infrastructure/adapters/`**: Adaptadores (repositorys) de salida que implementan los puertos y definen el cómo se va a hacer lo propuesto por el puerto en dominio respecto a la entidad, interactúan directamente con la BD. 
- **`infrastructure/api/router`**: Recibe la request HTTP, arma el dict y devuelve la respuesta.
- **`bootstrap/controlador.py`**: controlador que hace la inyección de dependencias a los Casos de Uso (services) de application.


### En ese orden de ideas, un flujo general en el backend es el siguiente:

```mermaid
graph TD
    %% Estilos de los nodos (Fondos muy claros y texto negro puro para máxima legibilidad)
    style A fill:#FFFFFF,stroke:#333333,stroke-width:2px,color:#000000
    style B fill:#E3F2FD,stroke:#0D47A1,stroke-width:2px,color:#000000
    style C fill:#E8F5E9,stroke:#1B5E20,stroke-width:2px,color:#000000
    style D fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#000000
    style E fill:#FFEBEE,stroke:#B71C1C,stroke-width:2px,color:#000000
    style F fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#000000
    style G fill:#E8F5E9,stroke:#1B5E20,stroke-width:2px,color:#000000

    A[Frontend request HTTP] 
    --> 
    B[Backend.main:app<br><i>Enruta al router correspondiente</i>]

    B --> C[infrastructure/api/router.py<br><i>Obtiene los datos de la request, le inyecta el servicio ya armado con el repository usando el bootstrap/controlador.py y ejecuta los casos de uso del service. El router pide servicios al controlador, y es el controlador quien previamente metió los repositorios dentro de esos servicios.</i>]

    C --> D[application/service.py<br><i>Recibe los datos y el repository, el cual usa para ejecutar el flujo de los casos de uso basado en las entities validando y ports.</i>]

    D --> E[infrastructure/adapters<br><i>Hace el cambio o la consulta directamente sobre la BD, y devuelve el resultado.</i>]

    E --> F[application/service.py<br><i>Obtiene el resultado y se lo pasa al router, en ocasiones puede hacer otro procesamiento antes de devolver al router.</i>]

    F --> G[infrastructure/api/router.py<br><i>Responde la request con status code y lo solicitado.</i>]
```


## 3. Flujo de una request (ej: `POST /api/proyectos-investigacion`)

```mermaid
sequenceDiagram
    participant UI as Frontend
    participant RT as PI router<br/>DRIVING
    participant DI as controlador<br/>bootstrap (arma servicios)
    participant SVC as Service<br/>APPLICATION
    participant DOM as entities<br/>DOMAIN
    participant REPO as MySQL repository<br/>DRIVEN
    participant DB as MySQL

    UI->>RT: POST /api/proyectos-investigacion {datos}
    RT->>DI: Depends(get_proyecto_investigacion_service)
    DI-->>RT: service(repo, informes, productos, novedades, pdf)
    RT->>SVC: crear(datos)
    SVC->>DOM: validar_creacion(datos)
    DOM-->>SVC: datos limpios o ValidationError
    SVC->>REPO: crear(limpios)
    REPO->>DB: INSERT ...
    DB-->>REPO: {success, data}
    REPO-->>SVC: resultado
    SVC->>REPO: sincronizar_informes(id, fechas)
    REPO->>DB: sync informes
    SVC-->>RT: {success, message, data}
    RT-->>UI: 200 {status: success, ...} / 400 {detail}
```

El router solo traduce; la decisión (validar, sincronizar informes, completar el
ID) vive en `APPLICATION` + `DOMAIN`.

## 4. Regla de dependencias

```mermaid
flowchart BT
    INF["INFRASTRUCTURE<br/>FastAPI, MySQL, pandas, pyppeteer, pdfplumber"]
    APP["APPLICATION<br/>casos de uso"]
    DOM["DOMAIN<br/>entidades, puertos, errores"]

    INF --> APP
    APP --> DOM

    BOOT["bootstrap/controlador<br/>arma cada servicio con su adaptador"] -.-> INF
    BOOT -.-> APP
```

- `domain/` → nada (solo stdlib + `shared.domain`).
- `application/` → solo `domain/`. Nunca frameworks, SQL, `modules/`, ni otros slices.
- `infrastructure/` → implementa puertos; sus routers llaman a `application` con `Depends`.
- Reutilización permitida solo a nivel `infrastructure/` (ej.
  `proyectos_investigacion` usa `catalogos/.../guardar_tipos.py`); jamás entre `application/`.

## 5. Los 12 slices por capas

| Slice | DOMAIN | APPLICATION | DRIVING | DRIVEN |
|---|---|---|---|---|
| proyectos_investigacion | entities + 4 ports | Service (CRUD, 4 assocs, informes, productos, PDF) | router 20 rutas, pdf adapter | guardar_proyectos/informes.py, pdf/extractor.py |
| proyectos_curriculares | entities + ports | Service (+imágenes) | router 8 rutas | guardar_proyecto.py, shared/files.py |
| grupos_investigacion | entities + ports | GrupoService | router 6 rutas | grupos_mysql.py |
| personas | entities + 2 ports | Investigador/EstudianteService | router 10 rutas | guardar_investigador/estudiante.py |
| semilleros | entities + ports | SemilleroService | router 5 rutas | guardar_semillero.py |
| productividad | constants + 2 ports | ProductividadService | router 7 rutas | productividad_mysql.py, excel_exporter.py |
| cuadro_maestro | ports (query+export) | CuadroMaestroService | router 8 rutas | cuadro_maestro_mysql.py, excel_exporter.py |
| clasificacion_issn | ISSN + Revista + ports | Service (Result) | router 4 rutas | mysql_repository.py (SQL propio) |
| revistas | entities (registros) | RevistasService (sincronizar / reclasificar / resolver) | router 4 rutas, PDF/CSV adapters | catalogo_mysql.py (5 tablas) |
| catalogos | entities + ports | 2 servicios | router 10 rutas | mysql_repository.py, guardar_tipos.py |
| novedades | entities + ports | NovedadService | router 4 rutas | guardar_novedad.py |
| actualizacion_productos | 2 ports | Service + ImportadorExcelService | router URLs | grup_lac/extractor.py, excel_importer.py, 8 guardar_*.py |

### El slice `revistas`

`revistas` es el dueño del catálogo de revistas (Índice Nacional en CSV +
Publindex homologado en PDF) y el que implementa el puerto compartido
`CatalogoRevistas` (`shared/domain/ports.py`). Ese puerto lo consumen:

- `clasificacion_issn`, para resolver la vigencia de un ISSN en un año concreto.
- `actualizacion_productos/guardar_articulo.py`, que al importar un artículo
  resuelve ISSN → nombre canónico → `RINI/RNNI` y guarda el nombre que devuelve
  el catálogo.

El value object `ISSN` y el de `NombreRevista` viven en
`shared/domain/value_objects.py` porque los usan tres slices.

El DDL de las cinco tablas (`revista_nacional`, `revista_homologada`, `issn`,
`publicacion`, `vigencia`) está en `Importar Datos BD/SchemaRevistas.sql`.
`vigencia` tiene `UNIQUE (revista_homologada_id, fecha_inicial, fecha_final)`
para que reprocesar un listado no duplique periodos.

### Endpoints del slice

| Método | Ruta | Qué hace |
|---|---|---|
| POST | `/api/revistas/sincronizar-indice-nacional` | Sube el CSV del Índice Nacional y sincroniza revistas, ISSN y `publicacion`. |
| POST | `/api/revistas/sincronizar-homologadas` | Sube el PDF de homologadas y sincroniza revistas, ISSN y `vigencia`. |
| POST | `/api/revistas/reclasificar-articulos` | Recalcula `tipo_revista` y `clasificacion` de `ARTICULOS`. |
| POST | `/api/revistas/resolver` | Consulta la clasificación por ISSN o nombre para un año. |

## 6. Diagrama interactivo (generado con Archify)

El archivo [diagrama-hexagonal.html](diagrama-hexagonal.html) se generó con el repositorio [tt-a1i/archify](https://github.com/tt-a1i/archify): a partir de una especificación tipada del sistema se validó en perfil showcase y pasó el chequeo visual automatizado. Muestra uno de los hexágonos principales (proyectos_investigacion) con sus capas, los otros slices, el shared kernel y el flujo numerado 1-4, con 2 vistas guiadas: *flujo de una request* y *capas del hexágono*. Al abrirlo en el navegador se puede cambiar entre tema claro y oscuro y exportar a SVG/PNG.

![Diagrama hexagonal del tema claro](diagrama-hexagonal-light.png)

![Diagrama hexagonal del tema oscuro](diagrama-hexagonal-dark.png)
