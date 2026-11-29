import React, { useState, useRef, useEffect } from 'react';
import { useAuth } from '../auth/AuthContext';
import '../styles/Ayuda.css';

// Definir tipos manualmente
interface Step {
  target: string;
  title: string;
  content: string;
  placement?: 'top' | 'bottom' | 'left' | 'right' | 'center';
  waitForAction?: boolean;
  actionSelector?: string;
  expectedValue?: string;
  roles?: Array<'INVITADO' | 'ADMIN' | 'SUPERADMIN'>;
}

type RolAyuda = 'INVITADO' | 'ADMIN' | 'SUPERADMIN';

interface TourDef {
  name: string;
  roles?: RolAyuda[];
  steps: Step[];
}

interface AyudaProps {
  isOpen: boolean;
  onClose: () => void;
  onStartTour: (tourId: string) => void;
}

// Definición de los tours disponibles
const tours: { [key: string]: TourDef } = {
  'consultar-productos': {
    name: 'Consultar productos de grupos de investigación',
    roles: ['INVITADO', 'ADMIN', 'SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="filtros-header"]',
        title: 'Abrir Filtros',
        content: 'Haz clic en "Filtros de búsqueda" para desplegar las opciones de filtrado.',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="filtros-header"]',
      },
      {
        target: '[data-tour="proyecto-input"] input',
        title: 'Seleccionar Proyecto Curricular',
        content: 'Escribe o selecciona un proyecto curricular para filtrar los grupos asociados.',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="proyecto-input"] input',
        expectedValue: '.+',
      },
      {
        target: '[data-tour="filtros-contenido"]',
        title: 'Filtros Adicionales',
        content: 'Puedes llenar los filtros que desees: año específico, rango de años, grupo de investigación, tipo de producto, clasificación de artículos o ISSN. No es necesario llenarlos todos, solo los que necesites para tu búsqueda.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="consultar-btn"]',
        title: 'Consultar',
        content: 'Haz clic en "Consultar" para ejecutar la búsqueda con los filtros seleccionados.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="tabla-resultados"]',
        title: 'Resultados',
        content: 'Aquí aparecerán los productos encontrados. Puedes verlos en la tabla.',
        placement: 'top',
        waitForAction: false,
      },
      {
        target: '[data-tour="paginacion-select"]',
        title: 'Cambiar cantidad de resultados',
        content: 'Puedes cambiar cuántos resultados se muestran por página usando este selector.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="exportar-excel-btn"]',
        title: 'Exportar a Excel',
        content: 'Puedes exportar los resultados a Excel haciendo clic en este botón.',
        placement: 'bottom',
        waitForAction: false,
      },
    ],
  },
  'observar-cuadros-maestros': {
    name: 'Observar Cuadros Maestros de proyectos curriculares',
    roles: ['INVITADO', 'ADMIN', 'SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="project-card"]',
        title: 'Seleccionar Proyecto Curricular',
        content: 'Haz clic en cualquiera de las tarjetas de proyectos curriculares para ver su cuadro maestro.',
        placement: 'bottom',
        waitForAction: false,
        actionSelector: '[data-tour="project-card"]',
      },
      {
        target: '[data-tour="table-container"]',
        title: 'Resultados Totales',
        content: 'Aquí se muestran todos los grupos del proyecto con sus indicadores de producción. Puedes ver el total de artículos, libros, software, etc.',
        placement: 'top',
        waitForAction: false,
      },
      {
        target: '[data-tour="filtro-fechas-card"]',
        title: 'Filtrar por Rango de Años',
        content: 'Puedes filtrar los resultados seleccionando un año de inicio (obligatorio) y opcionalmente un año de fin.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="anio-inicio-input"]',
        title: 'Ingresar Año de Inicio',
        content: 'Escribe el año desde el cual quieres ver los productos. Este campo es obligatorio.',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="anio-inicio-input"]',
        expectedValue: '.+',
      },
      {
        target: '[data-tour="consultar-fechas-btn"]',
        title: 'Consultar por Rango',
        content: 'Haz clic en "Consultar por rango" para aplicar el filtro de años.',
        placement: 'bottom',
        waitForAction: false,
        actionSelector: '[data-tour="consultar-fechas-btn"]',
      },
      {
        target: '[data-tour="table-container"]',
        title: 'Resultados Filtrados',
        content: 'Ahora los resultados muestran solo los productos publicados en el rango de años seleccionado.',
        placement: 'top',
        waitForAction: false,
      },
      {
        target: '[data-tour="exportar-excel-btn"]',
        title: 'Exportar a Excel',
        content: 'Puedes exportar los resultados a Excel haciendo clic en este botón.',
        placement: 'bottom',
        waitForAction: false,
      },
    ],
  },
  'consultar-revista-issn': {
    name: 'Consultar revista por ISSN',
    roles: ['INVITADO', 'ADMIN', 'SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="issn-input"]',
        title: 'Ingresar ISSN',
        content: 'Escribe el ISSN de la revista que deseas consultar. Puedes usar el formato con o sin guiones (ej: 2169-3536 o 21693536).',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="issn-input"]',
        expectedValue: '.+',
      },
      {
        target: '[data-tour="btn-buscar"]',
        title: 'Consultar ISSN',
        content: 'Haz clic en "Consultar ISSN" para buscar la información de la revista.',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="btn-buscar"]',
      },
      {
        target: '[data-tour="resultados-header"]',
        title: 'Resultados de la búsqueda',
        content: 'Aquí aparecerá la información de la revista: nombre, clasificación, tipo y vigencia.',
        placement: 'top',
        waitForAction: false,
      },
    ],
  },
  'buscar-grupos-investigacion': {
    name: 'Buscar grupos de investigación',
    roles: ['INVITADO', 'ADMIN', 'SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="search-input-wrapper"]',
        title: 'Buscar grupos',
        content: 'Puedes buscar grupos por su nombre, director o proyecto curricular utilizando este buscador.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="group-card"]',
        title: 'Seleccionar un grupo',
        content: 'Haz clic en cualquiera de las tarjetas para ver la información detallada del grupo.',
        placement: 'bottom',
        waitForAction: false,
        actionSelector: '[data-tour="group-card"]',
      },
      {
        target: '[data-tour="left-column"]',
        title: 'Productos del grupo',
        content: 'En esta columna se muestran todos los productos de investigación del grupo seleccionado: artículos, libros, capítulos, software, prototipos, trabajos dirigidos y eventos científicos.',
        placement: 'right',
        waitForAction: false,
      },
      {
        target: '[data-tour="right-column"]',
        title: 'Datos básicos del grupo',
        content: 'Aquí encontrarás la información básica del grupo: código MinCiencias, director, proyectos curriculares, correo, áreas de conocimiento y líneas de investigación.',
        placement: 'left',
        waitForAction: false,
      },
    ],
  },
  'modificar-datos-grupo': {
    name: 'Modificar datos básicos de grupos de investigación',
    roles: ['ADMIN', 'SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="update-card-manual"]',
        title: 'Modificación Manual',
        content: 'Selecciona la tarjeta "Modificación Manual" para editar los datos básicos de un grupo.',
        placement: 'bottom',
        waitForAction: false,
        actionSelector: '[data-tour="update-card-manual"]',
      },
      {
        target: '[data-tour="search-bar-container"]',
        title: 'Buscar grupo',
        content: 'Puedes buscar el grupo que deseas modificar por su nombre, director o código MinCiencias.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="group-card-edit"]',
        title: 'Seleccionar grupo',
        content: 'Haz clic en la tarjeta del grupo que deseas modificar.',
        placement: 'bottom',
        waitForAction: false,
        actionSelector: '[data-tour="group-card-edit"]',
      },
      {
        target: '[data-tour="formulario-card"]',
        title: 'Formulario de edición',
        content: 'Aquí puedes modificar cualquier campo del grupo: nombre, director, clasificación, proyecto curricular, correo, áreas de conocimiento, líneas de investigación y enlaces.',
        placement: 'top',
        waitForAction: false,
      },
      {
        target: '[data-tour="btn-cancelar"]',
        title: 'Cancelar cambios',
        content: 'Si deseas descartar los cambios y volver a la lista, haz clic en "Cancelar".',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="btn-guardar"]',
        title: 'Guardar cambios',
        content: 'Después de realizar las modificaciones, haz clic en "Guardar Cambios" para actualizar la información del grupo.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="btn-eliminar"]',
        title: 'Eliminar grupo',
        content: 'Si deseas eliminar el grupo y todos sus productos asociados, haz clic en "Eliminar Grupo". Esta acción no se puede deshacer.',
        placement: 'bottom',
        waitForAction: false,
      },
    ],
  },
  'actualizar-productos-grupos': {
    name: 'Actualizar o agregar productos y/o grupos',
    roles: ['ADMIN', 'SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="update-card-productos"]',
        title: 'Modificación de Productos',
        content: 'Selecciona la tarjeta "Modificación de Productos" para actualizar productos desde GrupLAC.',
        placement: 'bottom',
        waitForAction: false,
        actionSelector: '[data-tour="update-card-productos"]',
      },
      {
        target: '[data-tour="file-upload-container"]',
        title: 'Cargar archivo .txt',
        content: 'Puedes subir un archivo .txt que contenga una URL de GrupLAC por línea. Esto es útil para procesar múltiples grupos a la vez.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="url-input-row"]',
        title: 'Ingresar URLs manualmente',
        content: 'También puedes ingresar las URLs de GrupLAC manualmente en estos campos.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="btn-agregar-url"]',
        title: 'Agregar más URLs',
        content: 'Haz clic aquí para agregar más campos de entrada de URLs.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="btn-eliminar-url"]',
        title: 'Eliminar URL',
        content: 'Puedes eliminar cualquier URL que hayas agregado usando este botón.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="btn-actualizar"]',
        title: 'Iniciar actualización',
        content: 'Una vez que tengas todas las URLs que deseas procesar (ya sea por archivo o manualmente), haz clic aquí para comenzar la actualización.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="btn-actualizar"]',
        title: 'Proceso en curso',
        content: 'Este proceso de actualización puede tardar varios MINUTOS. Entre más URLs agregues, más tiempo tomará. No cierres la aplicación durante la actualización.',
        placement: 'center',
        waitForAction: false,
      },
      {
        target: '[data-tour="btn-actualizar"]',
        title: 'Resultados de la actualización',
        content: 'Al finalizar, verás los resultados de cada grupo procesado. Los grupos nuevos requerirán que ingreses manualmente: Sigla, código MinCiencias y proyectos curriculares, ya que esta información no se extrae del GrupLAC.',
        placement: 'center',
        waitForAction: false,
      },
    ],
  },
  'consultar-proyectos-investigacion': {
    name: 'Consultar los Proyectos de Investigación',
    roles: ['INVITADO', 'ADMIN', 'SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="proyectos-investigacion-navbar"]',
        title: 'Abrir menú de Proyectos de Investigación',
        content: 'En la barra de navegación superior, selecciona "Proyectos Investigación ▾" para desplegar el menú.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="detalle-proyectos-menuitem"]',
        title: 'Detalle Proyectos',
        content: 'Selecciona la opción "Detalle Proyectos" del menú desplegado.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.search-input',
        title: 'Buscar proyecto',
        content: 'Puedes buscar un proyecto por nombre, estado, código, convocatoria o nombre del investigador principal usando la barra de búsqueda.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="ver-detalles-btn"]',
        title: 'Ver Detalles',
        content: 'Haz clic en el botón "Ver Detalles →" de la tarjeta del proyecto que deseas consultar.',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '.detalle-card',
      },
      {
        target: '.detalle-card',
        title: 'Información del proyecto',
        content: 'Aquí encontrarás toda la información del Proyecto de Investigación: datos generales, impactos, coinvestigadores, estudiantes, grupos, productos esperados, informes parciales y novedades.',
        placement: 'top',
        waitForAction: false,
      },
    ],
  },
  'consultar-estadisticas-proyectos-investigacion': {
    name: 'Consultar estadísticas de los Proyectos de Investigación',
    roles: ['INVITADO', 'ADMIN', 'SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="proyectos-investigacion-navbar"]',
        title: 'Abrir menú de Proyectos de Investigación',
        content: 'En la barra de navegación superior, selecciona "Proyectos Investigación ▾".',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="estadisticas-menuitem"]',
        title: 'Estadísticas',
        content: 'Selecciona la opción "Estadísticas" del menú desplegado.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.estadisticas-container',
        title: 'Estadísticas generales',
        content: 'Aquí puedes ver las estadísticas generales de los proyectos de investigación.',
        placement: 'top',
        waitForAction: false,
      },
      {
        target: '[data-tour="filtros-header"]',
        title: 'Filtro de búsqueda',
        content: 'Despliega el filtro de búsqueda para filtrar los resultados.',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="filtros-header"]',
      },
      {
        target: '.filtros-contenido .filtro-grupo:nth-child(4) input',
        title: 'Seleccionar proyecto curricular',
        content: 'Selecciona un proyecto curricular para filtrar.',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '.filtros-contenido .filtro-grupo:nth-child(4) input',
        expectedValue: '.+',
      },
      {
        target: '[data-tour="filtros-contenido"]',
        title: 'Filtros adicionales',
        content: 'Puedes seleccionar otros filtros adicionales según tus necesidades.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="consultar-btn"]',
        title: 'Consultar',
        content: 'Haz clic en "Consultar" para ejecutar la búsqueda con los filtros seleccionados.',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="resultados-estadisticas"]',
      },
      {
        target: '[data-tour="resultados-estadisticas"]',
        title: 'Resultados del filtro',
        content: 'Aquí aparecerán los resultados del filtro aplicado.',
        placement: 'top',
        waitForAction: false,
      },
      {
        target: '[data-tour="exportar-excel-btn"]',
        title: 'Exportar a Excel',
        content: 'Puedes exportar los resultados a Excel haciendo clic en este botón.',
        placement: 'bottom',
        waitForAction: false,
        roles: ['ADMIN', 'SUPERADMIN'],
      },
    ],
  },
  'modificacion-proyectos-curriculares': {
    name: 'Modificación de Proyectos Curriculares',
    roles: ['ADMIN', 'SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="actualizar-link"]',
        title: 'Ir a Actualizar',
        content: 'Selecciona "Actualizar" en la barra de navegación.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="update-card-proyectos"]',
        title: 'Modificación de Proyectos Curriculares',
        content: 'Selecciona la tarjeta "Modificación de Proyectos Curriculares".',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="update-card-proyectos"]',
        title: 'Crear Proyecto Curricular',
        content: 'Haz clic en el botón "Modificar Proyecto Curricular".',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="update-card-proyectos"]',
      },
      {
        target: '.search-input',
        title: 'Buscar proyecto curricular',
        content: 'Puedes buscar el proyecto curricular por su nombre en la barra de búsqueda.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.project-card-simple',
        title: 'Seleccionar proyecto',
        content: 'Haz clic en la primera tarjeta (o la del proyecto que deseas modificar).',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.btn-ver-detalles',
        title: 'Modificar',
        content: 'Haz clic en el botón "Modificar Proyecto Curricular →" de la tarjeta seleccionada.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.formulario-card',
        title: 'Formulario de edición',
        content: 'Aquí puedes modificar cualquier campo del proyecto curricular: nombre y cargar la imagen.',
        placement: 'top',
        waitForAction: false,
      },
    ],
  },
  'crear-proyecto-curricular': {
    name: 'Crear Proyecto Curricular',
    roles: ['ADMIN', 'SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="actualizar-link"]',
        title: 'Ir a Actualizar',
        content: 'Selecciona "Actualizar" en la barra de navegación.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="update-card-proyectos"]',
        title: 'Crear Proyecto Curricular',
        content: 'Selecciona la tarjeta "Modificación de Proyectos Curriculares".',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="update-card-proyectos"]',
        title: 'Crear Proyecto Curricular',
        content: 'Haz clic en el botón "Modificar Proyecto Curricular".',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="update-card-proyectos"]',
      },
      {
        target: '[data-tour="btn-crear-nuevo-proyecto"]',
        title: 'Crear nuevo proyecto',
        content: 'Haz clic en el botón "+ Crear Nuevo Proyecto".',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="btn-crear-nuevo-proyecto"]',
      },
      {
        target: '[data-tour="nombre-proyecto-input"]',
        title: 'Nombre del proyecto',
        content: 'Ingresa el nombre del nuevo proyecto curricular en este campo.',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="nombre-proyecto-input"]',
        expectedValue: '.+',
      },
    ],
  },
  'modificacion-semilleros': {
    name: 'Modificación de Semilleros',
    roles: ['ADMIN', 'SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="actualizar-link"]',
        title: 'Ir a Actualizar',
        content: 'Selecciona "Actualizar" en la barra de navegación.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="update-card-semilleros"]',
        title: 'Modificación de Semilleros',
        content: 'Selecciona la tarjeta "Modificación de Semilleros".',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="update-card-semilleros"]',
      },
      {
        target: '[data-tour="update-card-semilleros"] .update-card-button',
        title: 'Modificar Semillero',
        content: 'Haz clic en el botón "Modificar Semillero".',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '.semilleros-grid',
      },
      {
        target: '.search-input',
        title: 'Buscar semillero',
        content: 'Puedes buscar el semillero por su nombre en la barra de búsqueda.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.semillero-card',
        title: 'Seleccionar semillero',
        content: 'Haz clic en la primera tarjeta (o la del semillero que deseas modificar).',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.btn-ver-detalles',
        title: 'Modificar',
        content: 'Haz clic en el botón "Modificar Semillero →" de la tarjeta seleccionada.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.formulario-card',
        title: 'Formulario de edición',
        content: 'Aquí puedes cambiar el nombre del semillero o el grupo de investigación asociado en el desplegable.',
        placement: 'top',
        waitForAction: false,
      },
    ],
  },
  'creacion-semilleros': {
    name: 'Creación de Semilleros',
    roles: ['ADMIN', 'SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="actualizar-link"]',
        title: 'Ir a Actualizar',
        content: 'Selecciona "Actualizar" en la barra de navegación.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="update-card-semilleros"]',
        title: 'Modificación de Semilleros',
        content: 'Selecciona la tarjeta "Modificación de Semilleros".',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="update-card-semilleros"]',
        title: 'Modificar Semillero',
        content: 'Haz clic en el botón "Modificar Semillero".',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="update-card-semilleros"]',
      },
      {
        target: '[data-tour="btn-crear-nuevo-semillero"]',
        title: 'Crear nuevo semillero',
        content: 'Haz clic en el botón "+ Crear Nuevo Semillero".',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="nombre-semillero-input"]',
        title: 'Nombre del semillero',
        content: 'Escribe el nombre del nuevo semillero en este campo.',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="nombre-semillero-input"]',
        expectedValue: '.+',
      },
      {
        target: '[data-tour="proyecto-semillero-select"]',
        title: 'Proyecto de investigación',
        content: 'Selecciona el proyecto de investigación asociado.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="btn-crear-semillero"]',
        title: 'Crear Semillero',
        content: 'Haz clic en el botón "Crear Semillero" para guardar los cambios.',
        placement: 'bottom',
        waitForAction: false,
      },
    ],
  },
  'modificacion-investigadores': {
    name: 'Modificación de Investigadores',
    roles: ['ADMIN', 'SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="actualizar-link"]',
        title: 'Ir a Actualizar',
        content: 'Selecciona "Actualizar" en la barra de navegación.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="update-card-investigadores"]',
        title: 'Modificación de Investigadores',
        content: 'Selecciona la tarjeta "Modificación de Investigadores".',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="update-card-investigadores"]',
        title: 'Modificar Investigadores',
        content: 'Haz clic en el botón "Modificar Investigadores".',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="update-card-investigadores"]',
      },
      {
        target: '.search-input',
        title: 'Buscar investigador',
        content: 'Puedes buscar el investigador por su nombre en la barra de búsqueda.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.investigador-card',
        title: 'Seleccionar investigador',
        content: 'Haz clic en la primera tarjeta (o la del investigador que deseas modificar).',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.btn-ver-detalles',
        title: 'Modificar',
        content: 'Haz clic en el botón "Modificar Investigador" de la tarjeta seleccionada.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="nombre-investigador-input"]',
        title: 'Nombre',
        content: 'Puedes modificar el nombre del investigador.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="cvlac-input"]',
        title: 'Link CvLAC',
        content: 'Puedes modificar el link del CvLAC.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="scholar-input"]',
        title: 'Google Scholar',
        content: 'Puedes modificar el link de Google Scholar.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="orcid-input"]',
        title: 'ORCID',
        content: 'Puedes modificar el link de ORCID.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="btn-guardar-cambios"]',
        title: 'Guardar Cambios',
        content: 'Haz clic en "Guardar Cambios" para actualizar al investigador.',
        placement: 'bottom',
        waitForAction: false,
      },
    ],
  },
  'creacion-investigadores': {
    name: 'Creación de Investigadores',
    roles: ['ADMIN', 'SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="actualizar-link"]',
        title: 'Ir a Actualizar',
        content: 'Selecciona "Actualizar" en la barra de navegación.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="update-card-investigadores"]',
        title: 'Modificación de Investigadores',
        content: 'Selecciona la tarjeta "Modificación de Investigadores".',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="update-card-investigadores"]',
      },
      {
        target: '[data-tour="update-card-investigadores"]',
        title: 'Modificar Investigadores',
        content: 'Haz clic en el botón "Modificar Investigadores".',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="update-card-investigadores"]',
      },
      {
        target: '[data-tour="btn-crear-nuevo-investigador"]',
        title: 'Crear nuevo investigador',
        content: 'Haz clic en el botón "+ Crear Nuevo Investigador".',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="nombre-investigador-input"]',
        title: 'Nombre',
        content: 'Guarda el nombre del investigador (obligatorio).',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="nombre-investigador-input"]',
        expectedValue: '.+',
      },
      {
        target: '[data-tour="cvlac-input"]',
        title: 'CvLAC (opcional)',
        content: 'Opcionalmente puedes agregar el link del CvLAC.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="scholar-input"]',
        title: 'Google Scholar (opcional)',
        content: 'Opcionalmente puedes agregar el link de Google Scholar.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="orcid-input"]',
        title: 'ORCID (opcional)',
        content: 'Opcionalmente puedes agregar el link de ORCID.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="btn-guardar-cambios"]',
        title: 'Crear Investigador',
        content: 'Haz clic en el botón "Crear Investigador" para guardar los cambios.',
        placement: 'bottom',
        waitForAction: false,
      },
    ],
  },
  'modificacion-proyectos-investigacion': {
    name: 'Modificación de Proyectos de Investigación',
    roles: ['ADMIN', 'SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="actualizar-link"]',
        title: 'Ir a Actualizar',
        content: 'Selecciona "Actualizar" en la barra de navegación.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="update-card-proyectos-inv"]',
        title: 'Modificación Proyectos de Investigación',
        content: 'Selecciona la tarjeta "Modificación Proyectos de Investigación".',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="update-card-proyectos-inv"]',
      },
      {
        target: '[data-tour="update-card-proyectos-inv"]',
        title: 'Modificar Proyecto de Investigación',
        content: 'Haz clic en el botón "Modificar Proyecto de Investigación".',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="update-card-proyectos-inv"]',
      },
      {
        target: '.search-input',
        title: 'Buscar proyecto',
        content: 'Puedes buscar el proyecto por nombre, estado, etc.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.proyecto-card',
        title: 'Seleccionar proyecto',
        content: 'Haz clic en la primera tarjeta (o la del proyecto que deseas modificar).',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.btn-ver-detalles',
        title: 'Modificar',
        content: 'Haz clic en el botón "Modificar Proyecto de Investigación →" de la tarjeta seleccionada.',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '.btn-ver-detalles',
      },
      {
        target: '.detalle-card',
        title: 'Información del proyecto',
        content: 'Aquí está toda la información del proyecto de investigación.',
        placement: 'top',
        waitForAction: false,
      },
    ],
  },
  'crear-novedad-proyecto-investigacion': {
    name: 'Crear Novedad de Proyecto de Investigación',
    roles: ['ADMIN', 'SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="actualizar-link"]',
        title: 'Ir a Actualizar',
        content: 'Selecciona "Actualizar" en la barra de navegación.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="update-card-proyectos-inv"]',
        title: 'Modificación Proyectos de Investigación',
        content: 'Selecciona la tarjeta "Modificación Proyectos de Investigación".',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="update-card-proyectos-inv"]',
      },
      {
        target: '[data-tour="update-card-proyectos-inv"]',
        title: 'Modificar Proyecto de Investigación',
        content: 'Haz clic en el botón "Modificar Proyecto de Investigación".',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="update-card-proyectos-inv"]',
      },
      {
        target: '.search-input',
        title: 'Buscar proyecto',
        content: 'Puedes buscar el proyecto por nombre, estado, etc.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.proyecto-card',
        title: 'Seleccionar proyecto',
        content: 'Haz clic en la primera tarjeta (o la del proyecto que deseas modificar).',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.btn-ver-detalles',
        title: 'Modificar',
        content: 'Haz clic en el botón "Modificar Proyecto de Investigación →" de la tarjeta seleccionada.',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '.btn-ver-detalles',
      },
      {
        target: '.btn-novedad',
        waitForAction: true,
        actionSelector: '.btn-novedad',
        title: 'Crear Novedad',
        content: 'Haz clic en el botón "+ Crear Novedad".',
        placement: 'bottom',
      },
      {
        target: '.tipos-novedad-grid',
        title: 'Crear Novedad',
        content: 'Aquí puedes escoger cualquier tipo de las novedades que aparecen (prórrogas, suspensiones, cambio de productos, vinculaciones, cierre, etc.).',
        placement: 'top',
        waitForAction: false,
      },
    ],
  },
  'crear-proyecto-investigacion': {
    name: 'Crear Proyecto de Investigación',
    roles: ['ADMIN', 'SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="actualizar-link"]',
        title: 'Ir a Actualizar',
        content: 'Selecciona "Actualizar" en la barra de navegación.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="update-card-proyectos-inv"]',
        title: 'Modificación Proyectos de Investigación',
        content: 'Selecciona la tarjeta "Modificación Proyectos de Investigación".',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="update-card-proyectos-inv"]',
      },
      {
        target: '[data-tour="update-card-proyectos-inv"]',
        title: 'Modificar Proyecto de Investigación',
        content: 'Haz clic en el botón "Modificar Proyecto de Investigación".',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="update-card-proyectos-inv"]',
      },
      {
        target: '.btn-create',
        title: 'Crear Proyecto de Investigación',
        content: 'Haz clic en el botón "+ Crear Proyecto de Investigación".',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '.btn-precargar',
      },
      {
        target: '.btn-precargar',
        title: 'Pre Cargar Proyecto',
        content: 'Puedes usar el botón "Pre Cargar Proyecto de Investigación" para cargar un PDF con la ficha del proyecto y extraer la mayoría de la información automáticamente.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.formulario-card',
        title: 'Formulario',
        content: 'También puedes ingresar manualmente los datos en el formulario o corregir los que se pre-cargaron.',
        placement: 'top',
        waitForAction: false,
      },
      {
        target: '.form-buttons .btn-guardar',
        title: 'Crear Proyecto',
        content: 'Una vez ingresados los datos, haz clic en "Crear Proyecto" para guardar.',
        placement: 'bottom',
        waitForAction: false,
      },
    ],
  },
  'actualizar-revistas': {
    name: 'Actualizar las Revistas',
    roles: ['ADMIN', 'SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="actualizar-link"]',
        title: 'Ir a Actualizar',
        content: 'Selecciona "Actualizar" en la barra de navegación.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="update-card-vigencia"]',
        title: 'Modificación de Vigencia de Revistas',
        content: 'Selecciona la tarjeta "Modificación de Vigencia de Revistas".',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="update-card-vigencia"] .update-card-button',
        title: 'Modificar Revista',
        content: 'Haz clic en el botón "Modificar Revista".',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '.modvig-selector',
      },
      {
        target: '#tab-nacionales',
        title: 'Actualizar Revistas Nacionales',
        content: 'Puedes actualizar las revistas nacionales seleccionando esta opción.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '#archivo-nacionales',
        title: 'Subir archivo .csv',
        content: 'Aquí puedes subir el archivo .csv para la actualización de revistas nacionales.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '#tab-homologadas',
        title: 'Actualizar Revistas Homologadas',
        content: 'Puedes actualizar las revistas homologadas seleccionando esta opción.',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '#archivo-homologadas',
      },
      {
        target: '#archivo-homologadas',
        title: 'Subir PDF',
        content: 'Aquí puedes subir el PDF para actualizar las revistas homologadas.',
        placement: 'bottom',
        waitForAction: false,
      },
    ],
  },
  'cambiar-paleta-colores': {
    name: 'Cambiar la Paleta de Colores',
    roles: ['ADMIN', 'SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="user-icon"]',
        title: 'Icono de usuario',
        content: 'Haz clic en el icono de usuario en la barra de navegación.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="configuracion-link"]',
        title: 'Configuración',
        content: 'Selecciona "Configuración" del menú.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.cfg-cards .cfg-card:first-child',
        title: 'Paleta de Colores',
        content: 'Selecciona la tarjeta "Paleta de Colores Aplicación".',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '.cfg-paleta',
      },
      {
        target: '.cfg-paleta',
        title: 'Cambiar colores',
        content: 'Aquí puedes cambiar la paleta de colores de la aplicación.',
        placement: 'top',
        waitForAction: false,
      },
      {
        target: '.cfg-acciones .btn-primary',
        title: 'Guardar paleta',
        content: 'Haz clic en "Guardar paleta" para guardar los cambios.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.cfg-acciones .cfg-restablecer',
        title: 'Restablecer',
        content: 'Haz clic en "Restablecer a la original" para restablecer los colores originales de la App.',
        placement: 'bottom',
        waitForAction: false,
      },
    ],
  },
  'cambiar-imagenes': {
    name: 'Cambiar imágenes',
    roles: ['ADMIN', 'SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="user-icon"]',
        title: 'Icono de usuario',
        content: 'Haz clic en el icono de usuario en la barra de navegación.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="configuracion-link"]',
        title: 'Configuración',
        content: 'Selecciona "Configuración" del menú.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.cfg-cards .cfg-card:nth-child(2)',
        title: 'Imágenes generales',
        content: 'En esta sección puedes cambiar las imágenes generales de la aplicación.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.cfg-cards .cfg-card:nth-child(3)',
        title: 'Íconos de Interfaz de Usuario',
        content: 'En esta sección puedes cambiar los íconos de la interfaz de usuario.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.cfg-cards .cfg-card:nth-child(4)',
        title: 'Imágenes Proyectos Curriculares',
        content: 'En esta sección puedes cambiar las imágenes de los proyectos curriculares.',
        placement: 'bottom',
        waitForAction: false,
      },
    ],
  },
  'gestionar-usuarios': {
    name: 'Gestionar usuarios',
    roles: ['SUPERADMIN'],
    steps: [
      {
        target: '[data-tour="user-icon"]',
        title: 'Icono de usuario',
        content: 'Haz clic en el icono de usuario en la barra de navegación.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="configuracion-link"]',
        title: 'Configuración',
        content: 'Selecciona "Configuración" del menú.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.cfg-cards .cfg-card:last-child',
        title: 'Gestión de usuarios',
        content: 'Selecciona la tarjeta "Gestión de usuarios".',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '.cfg-lista',
      },
      {
        target: '.cfg-lista',
        title: 'Lista de usuarios',
        content: 'Aquí se muestra la lista de usuarios. Selecciona el primero.',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '.cfg-detalle',
      },
      {
        target: '.cfg-password',
        title: 'Contraseña',
        content: 'Puedes cambiar la contraseña si el usuario es local (no de Microsoft).',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.cfg-campos select',
        title: 'Rol',
        content: 'Puedes cambiar el rol del usuario en el desplegable.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.cfg-circulo',
        title: 'Imagen del usuario',
        content: 'Puedes cambiar la imagen del usuario haciendo clic en el icono.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.cfg-acciones .btn-primary',
        title: 'Guardar cambios',
        content: 'Haz clic en "Guardar cambios" para actualizar al usuario.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '.cfg-acciones .cfg-eliminar',
        title: 'Eliminar usuario',
        content: 'Haz clic en "Eliminar usuario" si deseas eliminarlo.',
        placement: 'bottom',
        waitForAction: false,
      },
    ],
  },
};

// Función para hacer scroll suave hasta el elemento
const scrollToElement = (selector: string): Promise<boolean> => {
  return new Promise((resolve) => {
    const element = document.querySelector(selector) as HTMLElement;
    if (element) {
      const rect = element.getBoundingClientRect();
      const isAboveViewport = rect.top < 0;
      const isBelowViewport = rect.bottom > window.innerHeight;
      
      // Resaltar el elemento temporalmente
      element.style.transition = 'box-shadow 0.3s';
      element.style.boxShadow = '0 0 0 3px #003366, 0 0 0 6px #ff6600';
      
      setTimeout(() => {
        if (element) {
          element.style.boxShadow = '';
        }
      }, 500);
      
      // Si el elemento está visible, no hacer scroll
      if (!isAboveViewport && !isBelowViewport) {
        resolve(true);
        return;
      }
      
      // Calcular la posición de destino
      let targetPosition;
      
      if (isAboveViewport) {
        // Elemento está por encima: lo llevamos al tope con un pequeño margen
        targetPosition = window.scrollY + rect.top - 20;
      } else {
        // Elemento está por debajo: lo llevamos al centro de la pantalla
        targetPosition = window.scrollY + rect.top - (window.innerHeight / 2) + (rect.height / 2);
      }
      
      // Asegurar que no sea negativo
      targetPosition = Math.max(0, targetPosition);
      
      // Hacer scroll suave
      window.scrollTo({
        top: targetPosition,
        behavior: 'smooth'
      });
      
      // Esperar a que termine el scroll
      let lastScrollY = window.scrollY;
      let attempts = 0;
      const maxAttempts = 30; // 3 segundos máximo
      
      const checkScrollEnd = setInterval(() => {
        const currentScrollY = window.scrollY;
        const scrollEnded = Math.abs(currentScrollY - lastScrollY) < 5;
        
        if (scrollEnded || attempts >= maxAttempts) {
          clearInterval(checkScrollEnd);
          // Actualizar la posición del spotlight después del scroll
          setTimeout(() => {
            if (element) {
              // Actualizar el spotlight si existe
              if (typeof window !== 'undefined') {
                window.dispatchEvent(new Event('scroll'));
              }
            }
            resolve(true);
          }, 50);
        }
        
        lastScrollY = currentScrollY;
        attempts++;
      }, 100);
    } else {
      resolve(false);
    }
  });
};

// Función para esperar a que el usuario complete una acción
const waitForAction = (
  selector: string,
  expectedValue?: string,
  timeout: number = 5000
): Promise<boolean> => {
  return new Promise((resolve) => {
    const startTime = Date.now();
    let intervalId: ReturnType<typeof setTimeout> | null = null;
    let observer: MutationObserver | null = null;
    let seenElement = false;

    const checkCondition = () => {
      const element = document.querySelector(selector) as HTMLElement | HTMLInputElement;
      
      if (!element) {
        // Si el elemento desapareció tras haber estado presente (p. ej. por
        // una navegación al hacer clic), se considera la acción completada.
        if (seenElement) return true;
        return false;
      }
      seenElement = true;
      
      if (expectedValue) {
        // Para inputs, verificar si tiene valor
        if (element instanceof HTMLInputElement) {
          const hasValue = element.value && element.value.trim() !== '';
          if (hasValue) return true;
        }
        // Para otros elementos, verificar texto o atributos
        if (element.textContent && element.textContent.trim() !== '') return true;
        // También verificar que tenga hijos (para divs contenedores)
        if (element.children.length > 0) return true;
        return false;
      }
      
      return true;
    };

    const cleanup = () => {
      if (intervalId) clearInterval(intervalId);
      if (observer) observer.disconnect();
    };

    // Verificar cada 500ms
    intervalId = setInterval(() => {
      if (Date.now() - startTime > timeout) {
        cleanup();
        resolve(false);
        return;
      }
      
      if (checkCondition()) {
        cleanup();
        resolve(true);
      }
    }, 300);

    // También observar cambios en el DOM
    observer = new MutationObserver(() => {
      if (checkCondition()) {
        cleanup();
        resolve(true);
      }
    });
    
    observer.observe(document.body, {
      childList: true,
      subtree: true,
      attributes: true,
      attributeFilter: ['value', 'class', 'style']
    });
  });
};

// Función para mostrar un tooltip temporal
const showTempTooltip = (
  element: HTMLElement, 
  message: string, 
  title: string,
  onNext: () => void,
  waitForActionConfig?: { selector: string; expectedValue?: string },
  placement: string = 'bottom'
): Promise<void> => {
  return new Promise((resolve) => {
    // Crear tooltip
    const tooltip = document.createElement('div');
    tooltip.className = 'temp-tour-tooltip';
    tooltip.innerHTML = `
      <div class="temp-tour-tooltip-content">
        <div class="temp-tour-tooltip-title">${title}</div>
        <div class="temp-tour-tooltip-message">${message}</div>
        <button class="temp-tour-tooltip-next">Siguiente →</button>
      </div>
      <div class="temp-tour-tooltip-arrow"></div>
    `;

    // Agregar clase según la posición
    tooltip.classList.add(`temp-tour-tooltip-${placement}`);

    // Agregar al DOM para poder medir
    document.body.appendChild(tooltip);

    // Obtener dimensiones después de agregar
    const tooltipRect = tooltip.getBoundingClientRect();
    const elementRect = element.getBoundingClientRect();

    // Posicionar según placement
    tooltip.style.position = 'absolute';
    tooltip.style.zIndex = '10000';

    switch (placement) {
      case 'top':       
        // Calcular posición top: encima del elemento
        let topPosition = elementRect.top + window.scrollY - tooltipRect.height - 10;
        
        // Si el tooltip se sale por arriba, ponerlo abajo mejor
        if (topPosition < 0) {
          topPosition = elementRect.bottom + window.scrollY + 10;
        }
        tooltip.style.top = `${topPosition}px`;
        tooltip.style.left = `${elementRect.left + window.scrollX + (elementRect.width / 2)}px`;
        tooltip.style.transform = 'translateX(-50%)';
        break;
      case 'bottom':
        tooltip.style.top = `${elementRect.bottom + window.scrollY + 10}px`;
        tooltip.style.left = `${elementRect.left + window.scrollX + (elementRect.width / 2)}px`;
        tooltip.style.transform = 'translateX(-50%)';
        break;
      case 'left':
        tooltip.style.top = `${elementRect.top + window.scrollY + (elementRect.height / 2)}px`;
        tooltip.style.right = `${window.innerWidth - elementRect.left + window.scrollX + 10}px`;
        tooltip.style.transform = 'translateY(-50%)';
        break;
      case 'right':
        tooltip.style.top = `${elementRect.top + window.scrollY + (elementRect.height / 2)}px`;
        tooltip.style.left = `${elementRect.right + window.scrollX + 10}px`;
        tooltip.style.transform = 'translateY(-50%)';
        break;
      default:
        tooltip.style.top = `${elementRect.bottom + window.scrollY + 10}px`;
        tooltip.style.left = `${elementRect.left + window.scrollX + (elementRect.width / 2)}px`;
        tooltip.style.transform = 'translateX(-50%)';
    }
    
    // Evitar que el tooltip se salga del viewport horizontalmente
    // (caso típico: menús desplegables a la derecha de la pantalla).
    const tooltipWidth = tooltip.getBoundingClientRect().width;
    if (tooltip.style.transform === 'translateX(-50%)' && tooltip.style.left) {
      const center = parseFloat(tooltip.style.left);
      const half = tooltipWidth / 2;
      const minCenter = half + 12;
      const maxCenter = window.innerWidth - half - 12;
      const clamped = Math.max(minCenter, Math.min(maxCenter, center));
      tooltip.style.left = `${clamped}px`;
    }
    
    // Manejar el botón siguiente
    const nextBtn = tooltip.querySelector('.temp-tour-tooltip-next');
    
    const handleNext = async () => {
      tooltip.remove();
      
      // Si el paso requiere esperar acción, esperar
      if (waitForActionConfig) {
        const actionCompleted = await waitForAction(
          waitForActionConfig.selector,
          waitForActionConfig.expectedValue
        );
        if (!actionCompleted) {
          console.warn('Acción no completada en el tiempo esperado');
        }
      }
      
      onNext();
      resolve();
    };
    
    nextBtn?.addEventListener('click', handleNext);
  });
};

// Función para limpiar todos los tooltips
const clearAllTooltips = () => {
  const tooltips = document.querySelectorAll('.temp-tour-tooltip');
  tooltips.forEach(tooltip => tooltip.remove());
};

// Componente simplificado de tour
const SimpleTour: React.FC<{ steps: Step[]; onFinish: () => void; onSkip: () => void }> = ({ 
  steps, 
  onFinish, 
  onSkip 
}) => {
  const [currentStep, setCurrentStep] = useState(0);
  const [isActive, setIsActive] = useState(true);
  const isRunningRef = useRef(true);
  const isProcessingRef = useRef(false);
  const [targetRect, setTargetRect] = useState<DOMRect | null>(null);
  const targetElementRef = useRef<HTMLElement | null>(null);

  // Función para actualizar la posición del spotlight
  const updateSpotlightPosition = () => {
    if (targetElementRef.current) {
      const rect = targetElementRef.current.getBoundingClientRect();
      setTargetRect(rect);
    }
  };

  // Efecto para manejar el scroll y resize - usar requestAnimationFrame para mejor rendimiento
  useEffect(() => {
    if (targetElementRef.current) {
      let ticking = false;
      
      const handleScroll = () => {
        if (!ticking) {
          requestAnimationFrame(() => {
            updateSpotlightPosition();
            ticking = false;
          });
          ticking = true;
        }
      };
      
      window.addEventListener('scroll', handleScroll);
      window.addEventListener('resize', updateSpotlightPosition);
      
      return () => {
        window.removeEventListener('scroll', handleScroll);
        window.removeEventListener('resize', updateSpotlightPosition);
      };
    }
  }, [targetElementRef.current]);

  const stopTour = () => {
    isRunningRef.current = false;
    clearAllTooltips();
    setIsActive(false);
    onSkip();
  };

  const runStep = async (stepIndex: number) => {
    if (!isRunningRef.current || stepIndex >= steps.length || isProcessingRef.current) {
      if (stepIndex >= steps.length && isRunningRef.current) {
        clearAllTooltips();
        setIsActive(false);
        onFinish();
      }
      return;
    }

    isProcessingRef.current = true;
    const step = steps[stepIndex];
    let element = document.querySelector(step.target) as HTMLElement;

    if (step.waitForAction && !element) {
      element = await waitForElement(step.target, 4000) as HTMLElement;
    }

    if (!element && !step.waitForAction) {
      element = await waitForElement(step.target, 4000) as HTMLElement;
    }
    
    if (element) {
      // Guardar referencia al elemento
      targetElementRef.current = element;
      
      // Hacer scroll primero
      await scrollToElement(step.target);
      
      // Pequeña pausa para asegurar que el scroll terminó
      await new Promise(resolve => setTimeout(resolve, 100));
      
      // Ahora obtener la posición actualizada y mostrar el spotlight
      const rect = element.getBoundingClientRect();
      setTargetRect(rect);
      
      if (!isRunningRef.current) {
        isProcessingRef.current = false;
        return;
      }
      
      setCurrentStep(stepIndex);
      
      const waitConfig = step.waitForAction && step.actionSelector
        ? { selector: step.actionSelector, expectedValue: step.expectedValue }
        : undefined;
      
      await showTempTooltip(
        element, 
        step.content, 
        step.title, 
        () => {
          isProcessingRef.current = false;
          if (isRunningRef.current) {
            setTargetRect(null);
            targetElementRef.current = null;
            runStep(stepIndex + 1);
          }
        },
        waitConfig,
        step.placement
      );
    } else {
      console.warn(`Elemento no encontrado: ${step.target}`);
      isProcessingRef.current = false;
      runStep(stepIndex + 1);
    }
  };

  useEffect(() => {   
    if (isActive && steps.length > 0) {
      const timer = setTimeout(() => {
        runStep(0);
      }, 100);
      
      return () => clearTimeout(timer);
    }
    
    return () => {
      clearAllTooltips();
      isRunningRef.current = false;
    };
  }, [isActive, steps]);

  if (!isActive) return null;

  return (
    <>
      {/* Overlay con spotlight */}
      {targetRect && (
        <div className="simple-tour-overlay-spotlight">
          <svg className="spotlight-svg" style={{ position: 'fixed', top: 0, left: 0, width: '100%', height: '100%', zIndex: 9998 }}>
            <defs>
              <mask id="spotlight-mask">
                <rect width="100%" height="100%" fill="white" />
                <rect 
                  x={targetRect.bottom > 0 && targetRect.top < window.innerHeight ? targetRect.left - 8 : -10000} 
                  y={targetRect.bottom > 0 && targetRect.top < window.innerHeight ? targetRect.top - 8 : -10000} 
                  width={targetRect.width + 16} 
                  height={targetRect.height + 16} 
                  fill="black" 
                  rx="8"
                />
              </mask>
            </defs>
            <rect 
              width="100%" 
              height="100%" 
              fill="rgba(0, 0, 0, 0.7)" 
              mask="url(#spotlight-mask)"
            />
          </svg>
          {/* El recuadro naranja solo se dibuja si el elemento está dentro del viewport */}
          {targetRect.bottom > 0 && targetRect.top < window.innerHeight && (
            <div 
              className="spotlight-highlight"
              style={{
                position: 'fixed',
                top: targetRect.top - 8,
                left: targetRect.left - 8,
                width: targetRect.width + 16,
                height: targetRect.height + 16,
                borderRadius: '8px',
                boxShadow: '0 0 0 2px #003366, 0 0 0 4px #ff6600',
                pointerEvents: 'none',
                zIndex: 9999,
                transition: 'all 0.2s ease'
              }}
            />
          )}
        </div>
      )}
      
      {/* Botones de control del tour */}
      <div className="simple-tour-controls">
        <button className="simple-tour-skip" onClick={stopTour}>
          Saltar guía ✕
        </button>
        <div className="simple-tour-progress">
          Paso {currentStep + 1} de {steps.length}
        </div>
      </div>
    </>
  );
};

// Función para esperar a que un elemento aparezca en el DOM
const waitForElement = (selector: string, timeout: number = 15000): Promise<Element | null> => {
  return new Promise((resolve) => {
    const existingElement = document.querySelector(selector);
    if (existingElement) {
      resolve(existingElement);
      return;
    }
    
    const observer = new MutationObserver(() => {
      const element = document.querySelector(selector);
      if (element) {
        observer.disconnect();
        resolve(element);
      }
    });

    observer.observe(document.body, {
      childList: true,
      subtree: true,
    });

    setTimeout(() => {
      observer.disconnect();
      console.warn(`Timeout: ${selector} no apareció después de ${timeout}ms`);
      resolve(null);
    }, timeout);
  });
};

const Ayuda: React.FC<AyudaProps> = ({ isOpen, onClose, onStartTour }) => {
  const auth = useAuth();
  const rol = (auth.sesion?.user?.rol || 'INVITADO') as 'INVITADO' | 'ADMIN' | 'SUPERADMIN';
  const [activeTour, setActiveTour] = useState<{ id: string; steps: Step[] } | null>(null);

  const handleStartTour = (tourId: string) => {
    const tour = tours[tourId];
    if (tour) {
      // Filtrar pasos según el rol del usuario
      const stepsFiltrados = tour.steps.filter((s) => !s.roles || s.roles.includes(rol));
      setActiveTour({ id: tourId, steps: stepsFiltrados });
      onStartTour(tourId);
      onClose();
    }
  };

  const handleFinishTour = () => {
    setActiveTour(null);
  };

  const handleSkipTour = () => {
    setActiveTour(null);
  };

  // Limpiar tooltips al cerrar el modal
  useEffect(() => {
    if (!isOpen && !activeTour) {
      clearAllTooltips();
    }
  }, [isOpen, activeTour]);

  if (!isOpen && !activeTour) return null;

  // Mostrar el tour activo
  if (activeTour) {
    return (
      <SimpleTour
        steps={activeTour.steps}
        onFinish={handleFinishTour}
        onSkip={handleSkipTour}
      />
    );
  }

  // Mostrar el modal de ayuda
  return (
    <div className="ayuda-modal-overlay" onClick={onClose}>
      <div className="ayuda-modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="ayuda-modal-header">
          <h2>Centro de Ayuda</h2>
          <button className="ayuda-modal-close" onClick={onClose}>✕</button>
        </div>
        
        <div className="ayuda-modal-body">
          <p className="ayuda-descripcion">
            Seleccione el proceso que desea aprender. Puede elegir una guía interactiva paso a paso 
            o consultar el manual detallado en PDF.
          </p>
          
          <div className="ayuda-procesos">
            <h3>Procesos disponibles</h3>
            
            {Object.entries(tours)
              .filter(([, tour]) => !tour.roles || tour.roles.includes(rol))
              .map(([id, tour]) => (
              <div key={id} className="ayuda-proceso-card">
                <div className="proceso-info">
                  <h4>{tour.name}</h4>
                  <p>Aprende a realizar esta tarea de manera guiada o consulta el manual.</p>
                </div>
                <div className="proceso-acciones">
                  <button 
                    className="btn-guia-dinamica"
                    onClick={() => handleStartTour(id)}
                  >
                    Guía dinámica
                  </button>
                  <button 
                    className="btn-manual"
                    onClick={() => {
                      const api = (window as any).electron;
                      if (api && api.abrirManual) {
                        api.abrirManual();
                      } else {
                        window.open('./manuales/ManualDeUsuarioIngenius.pdf', '_blank');
                      }
                    }}
                  >
                    Ver manual
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
        
        <div className="ayuda-modal-footer">
          <p className="ayuda-nota">
            💡 La guía dinámica lo llevará a la página correspondiente y le mostrará los pasos a seguir.
            <br />
            Para avanzar al siguiente paso, primero realice la acción indicada y luego haga clic en "Siguiente".
          </p>
        </div>
      </div>
    </div>
  );
};

export default Ayuda;