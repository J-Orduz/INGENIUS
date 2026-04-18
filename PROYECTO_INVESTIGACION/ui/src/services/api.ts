const API_BASE_URL = 'http://localhost:8000';

export interface GrupoCuadroMaestro {
  nombre_grupo: string;
  cod_minciencias: string;
  clasificacion: string;
  num_proyectos_recursos_especie: number;
  articulos_nacionales: number;
  articulos_internacionales: number;
  libros_capitulos: number;
  software: number;
  total_productos: number;
}

export interface ApiResponse<T> {
  status: string;
  total_grupos?: number;
  data: T;
  message?: string;
}

export interface ExportarRequest {
  ruta: string;
  nombre_excel: string;
}

export interface ExportarResponse {
  status: string;
  message: string;
  ruta_archivo: string;
  nombre_archivo: string;
}

// Obtener el cuadro maestro completo
export async function obtenerCuadroMaestro(): Promise<ApiResponse<GrupoCuadroMaestro[]>> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/cuadro-maestro`);
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo cuadro maestro:', error);
    throw error;
  }
}

// Obtener cuadro maestro de un grupo específico
export async function obtenerCuadroMaestroPorGrupo(idGrupo: number): Promise<ApiResponse<GrupoCuadroMaestro>> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/cuadro-maestro/grupo/${idGrupo}`);
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo cuadro maestro del grupo:', error);
    throw error;
  }
}

// Exportar cuadro maestro a Excel (con POST y body)
export async function exportarCuadroMaestroExcel(request: ExportarRequest): Promise<ExportarResponse> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/cuadro-maestro/exportar/excel`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error exportando cuadro maestro:', error);
    throw error;
  }
}

export interface Grupo {
  id_grupo: number;
  nombre_grupo: string;
  cod_minciencias: string;
  sigla: string;
  director: string;
  clasificacion: string;
  proyecto: string;
}

// Obtener lista de grupos para la vista "Por Grupo"
export async function obtenerGrupos(): Promise<ApiResponse<Grupo[]>> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/grupos`);
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo grupos:', error);
    throw error;
  }
}

export interface Proyecto {
  id_proyecto: number;
  nombre_proyecto: string;
}

export interface ProyectoConGrupos {
  id_proyecto: number;
  nombre_proyecto: string;
  total_grupos: number;
  grupos: GrupoCuadroMaestro[];
  totales: {
    articulos_nacionales: number;
    articulos_internacionales: number;
    libros_capitulos: number;
    software: number;
    total_productos: number;
  };
}

// Obtener lista de proyectos curriculares
export async function obtenerProyectos(): Promise<ApiResponse<Proyecto[]>> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/proyectos`);
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo proyectos:', error);
    throw error;
  }
}

// Obtener cuadro maestro de un proyecto específico
export async function obtenerCuadroMaestroPorProyecto(id_proyecto: number): Promise<ApiResponse<ProyectoConGrupos>> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/cuadro-maestro/proyecto`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ id_proyecto }),
    });
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo cuadro maestro del proyecto:', error);
    throw error;
  }
}

// Exportar cuadro maestro de un proyecto a Excel
export async function exportarCuadroMaestroProyectoExcel(
  id_proyecto: number,
  ruta: string,
  nombre_excel: string
): Promise<any> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/cuadro-maestro/proyecto/exportar`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ id_proyecto, ruta, nombre_excel }),
    });
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error exportando cuadro maestro del proyecto:', error);
    throw error;
  }
}

export interface ProyectoConGruposCount {
  id_proyecto: number;
  nombre_proyecto: string;
  total_grupos: number;
}

// Obtener proyectos con su total de grupos
export async function obtenerProyectosConGrupos(): Promise<ApiResponse<ProyectoConGruposCount[]>> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/proyectos-con-grupos`);
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo proyectos con grupos:', error);
    throw error;
  }
}

export interface GrupoCompleto {
  id_grupo: number;
  id_proyecto: number;
  proyecto_curricular: string;
  cod_minciencias: string;
  nombre_grupo: string;
  sigla: string;
  director: string;
  clasificacion: string;
  lineas_investigacion: string;
  num_proyectos_recursos_especie: number;
  correo: string;
  areas_conocimiento: string;
  link_gruplac: string;
  link_pagina_web: string;
  estado: number;
}

export interface ProductosGrupo {
  articulos_nacionales: number;
  articulos_internacionales: number;
  eventos_cientificos: number;
  capitulos_libros: number;
  libros: number;
  prototipos: number;
  software: number;
  trabajos_dirigidos: number;
  total_productos: number;
}

// Obtener todos los grupos con información completa
export async function obtenerTodosLosGrupos(): Promise<ApiResponse<GrupoCompleto[]>> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/grupos/todos`);
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo todos los grupos:', error);
    throw error;
  }
}

// Obtener productos de un grupo específico (para las cards laterales)
export async function obtenerProductosPorGrupo(idGrupo: number): Promise<ApiResponse<ProductosGrupo>> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/cuadro-maestro/grupo/${idGrupo}`);
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    
    // Transformar la respuesta al formato esperado
    if (data.status === 'success' && data.data) {
      const productos: ProductosGrupo = {
        articulos_nacionales: data.data.articulos_nacionales,
        articulos_internacionales: data.data.articulos_internacionales,
        eventos_cientificos: 0, // Pendiente
        capitulos_libros: data.data.libros_capitulos || 0,
        libros: 0, // Pendiente
        prototipos: 0, // Pendiente
        software: data.data.software,
        trabajos_dirigidos: 0, // Pendiente
        total_productos: data.data.total_productos
      };
      return { status: 'success', data: productos };
    }
    
    return { status: 'error', data: null as any };
  } catch (error) {
    console.error('Error obteniendo productos del grupo:', error);
    throw error;
  }
}

export interface ProductosGrupoDetallado {
  articulos_nacionales: number;
  articulos_internacionales: number;
  eventos_cientificos: number;
  capitulos_libros: number;
  libros: number;
  prototipos: number;
  software: number;
  trabajos_dirigidos: number;
  total_productos: number;
}

// Obtener productos detallados de un grupo específico
export async function obtenerProductosPorGrupoDetallado(idGrupo: number): Promise<ApiResponse<ProductosGrupoDetallado>> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/grupos/productos`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ id_grupo: idGrupo }),
    });
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo productos del grupo:', error);
    throw error;
  }
}

export interface CuadroMaestroFechasResponse {
  id_proyecto: number;
  nombre_proyecto: string;
  total_grupos: number;
  grupos: GrupoCuadroMaestro[];
  totales: {
    articulos_nacionales: number;
    articulos_internacionales: number;
    libros_capitulos: number;
    software: number;
    total_productos: number;
  };
  filtros: {
    anio_inicio: number | null;
    anio_fin: number | null;
  };
}

// Obtener cuadro maestro por proyecto con filtro de fechas
export async function obtenerCuadroMaestroPorProyectoConFechas(
  id_proyecto: number,
  anio_inicio?: number,
  anio_fin?: number
): Promise<ApiResponse<CuadroMaestroFechasResponse>> {
  try {
    const body: any = { id_proyecto };
    if (anio_inicio !== undefined) body.anio_inicio = anio_inicio;
    if (anio_fin !== undefined) body.anio_fin = anio_fin;
    
    const response = await fetch(`${API_BASE_URL}/api/cuadro-maestro/proyecto/fechas`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
    });
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo cuadro maestro con fechas:', error);
    throw error;
  }
}

// Exportar cuadro maestro por proyecto con filtro de fechas
export async function exportarCuadroMaestroProyectoConFechasExcel(
  id_proyecto: number,
  ruta: string,
  nombre_excel: string,
  anio_inicio?: number,
  anio_fin?: number
): Promise<any> {
  try {
    const body: any = { id_proyecto, ruta, nombre_excel };
    if (anio_inicio !== undefined) body.anio_inicio = anio_inicio;
    if (anio_fin !== undefined) body.anio_fin = anio_fin;
    
    const response = await fetch(`${API_BASE_URL}/api/cuadro-maestro/proyecto/fechas/exportar`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
    });
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error exportando cuadro maestro con fechas:', error);
    throw error;
  }
}

export interface RevistaInfo {
  nombre: string;
  tipo: string;  // 'Nacional' o 'Internacional'
  clasificacion: string;
  anio_vigencia?: number | null;
  fecha_vigencia?: string | null;
  revista_id?: number;
}

// Obtener información de una revista por ISSN
export async function obtenerInfoRevistaPorISSN(issn: string): Promise<ApiResponse<RevistaInfo>> {
  try {
    // Limpiar el ISSN (eliminar guiones y espacios)
    const issnLimpio = issn.replace(/-/g, '').replace(/\s/g, '');
    
    const response = await fetch(`${API_BASE_URL}/api/clasificador-issn/${issnLimpio}`);
    
    if (!response.ok) {
      if (response.status === 404) {
        throw new Error('No se encontró información para este ISSN');
      }
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo información de la revista:', error);
    throw error;
  }
}