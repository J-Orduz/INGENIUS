import { API_BASE_URL } from '../auth/config';
import { fetchAuth } from '../auth/http';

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
    const response = await fetchAuth(`${API_BASE_URL}/api/cuadro-maestro`);
    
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
    const response = await fetchAuth(`${API_BASE_URL}/api/cuadro-maestro/grupo/${idGrupo}`);
    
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
    const response = await fetchAuth(`${API_BASE_URL}/api/cuadro-maestro/exportar/excel`, {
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
    const response = await fetchAuth(`${API_BASE_URL}/api/grupos`);
    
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
  imagen: string | null;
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
    const response = await fetchAuth(`${API_BASE_URL}/api/proyectos`);
    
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
    const response = await fetchAuth(`${API_BASE_URL}/api/cuadro-maestro/proyecto`, {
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
    const response = await fetchAuth(`${API_BASE_URL}/api/cuadro-maestro/proyecto/exportar`, {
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
  imagen: string | null;
  total_grupos: number;
}

// Obtener proyectos con su total de grupos
export async function obtenerProyectosConGrupos(): Promise<ApiResponse<ProyectoConGruposCount[]>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/proyectos-con-grupos`);
    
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
  varios_proyectos_curriculares?: boolean;
  proyectos_adicionales?: { id_proyecto: number; nombre_proyecto: string }[];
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
    const response = await fetchAuth(`${API_BASE_URL}/api/grupos/todos`);
    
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
    const response = await fetchAuth(`${API_BASE_URL}/api/cuadro-maestro/grupo/${idGrupo}`);
    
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
    const response = await fetchAuth(`${API_BASE_URL}/api/grupos/productos`, {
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
    
    const response = await fetchAuth(`${API_BASE_URL}/api/cuadro-maestro/proyecto/fechas`, {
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
    
    const response = await fetchAuth(`${API_BASE_URL}/api/cuadro-maestro/proyecto/fechas/exportar`, {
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
    
    const response = await fetchAuth(`${API_BASE_URL}/api/clasificador-issn/${issnLimpio}`);
    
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

export interface DatoProyectoPastel {
  id_proyecto: number;
  nombre: string;
  total_productos: number;
}

export interface RespuestaGraficoPastel {
  proyectos: DatoProyectoPastel[];
  total_general: number;
}

export interface DatoGrupoBarras {
  id_grupo: number;
  nombre: string;
  total_productos: number;
}

export interface RespuestaGraficoBarras {
  proyecto: string;
  id_proyecto: number;
  grupos: DatoGrupoBarras[];
  total_proyecto: number;
}

// Obtener datos para gráfico de pastel
export async function obtenerGraficoPastel(
  anioInicio?: number,
  anioFin?: number
): Promise<ApiResponse<RespuestaGraficoPastel>> {
  try {
    const body: any = {};
    if (anioInicio !== undefined) body.anio_inicio = anioInicio;
    if (anioFin !== undefined) body.anio_fin = anioFin;
    
    const response = await fetchAuth(`${API_BASE_URL}/api/productividad/grafico-pastel`, {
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
    console.error('Error obteniendo datos del gráfico de pastel:', error);
    throw error;
  }
}

// Obtener datos para gráfico de barras
export async function obtenerGraficoBarras(
  idProyecto: number,
  anioInicio?: number,
  anioFin?: number
): Promise<ApiResponse<RespuestaGraficoBarras>> {
  try {
    const body: any = { id_proyecto: idProyecto };
    if (anioInicio !== undefined) body.anio_inicio = anioInicio;
    if (anioFin !== undefined) body.anio_fin = anioFin;
    
    const response = await fetchAuth(`${API_BASE_URL}/api/productividad/grafico-barras`, {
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
    console.error('Error obteniendo datos del gráfico de barras:', error);
    throw error;
  }
}

export interface DatoTipoProductoPastel {
  tipo: string;
  total: number;
  color: string;
  icono: string;
}

export interface RespuestaGraficoPastel {
  tipos_producto: DatoTipoProductoPastel[];
  total_general: number;
}

export interface RespuestaGraficoBarras {
  proyectos: string[];
  tipos_producto: string[];
  datos: Array<{
    proyecto: string;
    Artículos: number;
    Libros: number;
    Capítulos: number;
    Software: number;
    Prototipos: number;
    'Trabajos Dirigidos': number;
    'Eventos Científicos': number;
  }>;
}

// Obtener datos para gráfico de pastel (por tipo de producto)
export async function obtenerGraficoPastelPorTipo(
  anioInicio?: number,
  anioFin?: number
): Promise<ApiResponse<RespuestaGraficoPastel>> {
  try {
    const body: any = {};
    if (anioInicio !== undefined) body.anio_inicio = anioInicio;
    if (anioFin !== undefined) body.anio_fin = anioFin;
    
    const response = await fetchAuth(`${API_BASE_URL}/api/productividad/grafico-pastel`, {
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
    console.error('Error obteniendo datos del gráfico de pastel:', error);
    throw error;
  }
}

// Obtener datos para gráfico de barras (por proyectos y tipos)
export async function obtenerGraficoBarrasPorProyectos(
  anioInicio?: number,
  anioFin?: number
): Promise<ApiResponse<RespuestaGraficoBarras>> {
  try {
    const body: any = {};
    if (anioInicio !== undefined) body.anio_inicio = anioInicio;
    if (anioFin !== undefined) body.anio_fin = anioFin;
    
    const response = await fetchAuth(`${API_BASE_URL}/api/productividad/grafico-barras`, {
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
    console.error('Error obteniendo datos del gráfico de barras:', error);
    throw error;
  }
}

export interface GrupoSimple {
  id_grupo: number;
  nombre_grupo: string;
  proyecto: string;
  varios_proyectos_curriculares?: boolean;
  proyectos_adicionales?: { id_proyecto: number; nombre_proyecto: string }[]; 
  tipo_asociacion?: 'principal' | 'adicional';
}

export interface ProyectoSimple {
  id_proyecto: number;
  nombre_proyecto: string;
}

// Obtener lista de grupos para el filtro
export async function obtenerGruposFiltro(): Promise<ApiResponse<GrupoSimple[]>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/grupos`);
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo grupos para filtro:', error);
    throw error;
  }
}

// Obtener lista de proyectos para el filtro
export async function obtenerProyectosFiltro(): Promise<ApiResponse<ProyectoSimple[]>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/proyectos`);
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo proyectos para filtro:', error);
    throw error;
  }
}

// Obtener lista de tipos de producto para el filtro
export async function obtenerTiposProductoFiltro(): Promise<ApiResponse<{ valor: string; label: string }[]>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/tipos-producto`);
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo tipos de producto para filtro:', error);
    throw error;
  }
}

// Obtener lista de clasificaciones para el filtro
export async function obtenerClasificacionesFiltro(): Promise<ApiResponse<string[]>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/clasificaciones`);
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo clasificaciones para filtro:', error);
    throw error;
  }
}

export interface FiltrosProductividad {
  proyecto?: string;
  nombre_grupo?: string;
  tipo_producto?: string;
  nombre_producto?: string;
  anio?: number;
  anio_inicio?: number;
  anio_fin?: number;
  clasificacion?: string;
  issn?: string;
  tipo_revista?: string;
  nombre_revista?: string;
}

export interface RevistaFiltro {
  valor: string;
  label: string;
  tipo: string;
}

// Obtener lista de tipos de revista para el filtro
export async function obtenerTiposRevistaFiltro(): Promise<ApiResponse<string[]>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/productividad/tipos-revista`);
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo tipos de revista para filtro:', error);
    throw error;
  }
}

// Obtener lista de revistas del catálogo (para autocompletado del filtro por nombre)
export async function obtenerRevistasFiltro(
  tipo?: string,
  q?: string,
  limite?: number
): Promise<ApiResponse<RevistaFiltro[]>> {
  try {
    const params = new URLSearchParams();
    if (tipo) params.append('tipo', tipo);
    if (q) params.append('q', q);
    if (limite) params.append('limite', String(limite));
    
    const response = await fetchAuth(`${API_BASE_URL}/api/productividad/revistas?${params.toString()}`);
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo revistas para filtro:', error);
    throw error;
  }
}

export interface ProductoResultado {
  id_grupo: number;
  nombre_grupo: string;
  cod_minciencias: string;
  proyecto: string;
  tipo_producto: string;
  nombre_producto: string;
  anio: number | null;
  autores: string;
  clasificacion?: string;
}

export interface RespuestaProductividad {
  tipo: string;
  datos: ProductoResultado[];
  total_grupos: number;
  total: number;
  productos_individuales?: any[]; 
  filtros_aplicados?: FiltrosProductividad;
  estadisticas_por_tipo?: { 
    articulos: number;
    libros: number;
    capitulos: number;
    software: number;
    prototipos: number;
    trabajos_dirigidos: number;
    eventos_cientificos: number;
  };
}

// Consultar productividad con filtros
export async function consultarProductividad(filtros: FiltrosProductividad): Promise<ApiResponse<RespuestaProductividad>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/productividad/consultar`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(filtros),
    });
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error consultando productividad:', error);
    throw error;
  }
}

// Exportar resultados de productividad a Excel
export async function exportarResultadosProductividad(
  filtros: FiltrosProductividad,
  ruta: string,
  nombre_excel: string
): Promise<any> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/productividad/exportar`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ filtros, ruta, nombre_excel }),
    });
    
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.detail || `Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error exportando resultados:', error);
    throw error;
  }
}

// Obtener grupos filtrados por proyecto
export async function obtenerGruposPorProyecto(proyecto: string): Promise<ApiResponse<GrupoSimple[]>> {
  try {
    // Buscar el ID del proyecto primero
    const proyectosResponse = await obtenerProyectosFiltro();
    const proyectoEncontrado = proyectosResponse.data?.find(p => p.nombre_proyecto === proyecto);
    
    if (!proyectoEncontrado) {
      // Si no se encuentra el proyecto, devolver todos los grupos
      return obtenerGruposFiltro();
    }
    
    const response = await fetchAuth(`${API_BASE_URL}/api/grupos/proyecto`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ id_proyecto: proyectoEncontrado.id_proyecto }),
    });
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo grupos por proyecto:', error);
    throw error;
  }
}

// Actualizar un grupo de investigación (PATCH)
export async function actualizarGrupo(
  idGrupo: number,
  datos: Partial<GrupoCompleto>
): Promise<any> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/grupos/${idGrupo}`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(datos),
    });
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error actualizando grupo:', error);
    throw error;
  }
}

// Eliminar un grupo de investigación
export async function eliminarGrupo(idGrupo: number): Promise<any> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/grupos/${idGrupo}`, {
      method: 'DELETE',
      headers: {
        'Content-Type': 'application/json',
      },
    });
    
    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error eliminando grupo:', error);
    throw error;
  }
}

export interface ResultadoActualizacionProductos {
  url: string;
  nombre_grupo: string;
  existia: boolean;
  id_grupo?: number | null;
  error?: string;
  error_bd?: string;
  nuevos_productos?: {
    articulos?: number;
    libros?: number;
    capitulos?: number;
    software?: number;
    prototipos?: number;
    trabajos_dirigidos?: number;
    eventos_cientificos?: number;
  };
  total_nuevos?: number;
}

export interface ProyectoCurricular {
  id_proyecto: number;
  nombre_proyecto: string;
  imagen: string | null;
}

export async function obtenerTodosLosProyectos(): Promise<ApiResponse<ProyectoCurricular[]>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/proyectos`);
    if (!response.ok) throw new Error(`Error HTTP: ${response.status}`);
    return await response.json();
  } catch (error) {
    console.error('Error obteniendo todos los proyectos:', error);
    throw error;
  }
}

export async function obtenerProyectoPorId(id: number): Promise<ApiResponse<ProyectoCurricular>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/proyectos/${id}`);
    if (!response.ok) throw new Error(`Error HTTP: ${response.status}`);
    return await response.json();
  } catch (error) {
    console.error(`Error obteniendo proyecto ${id}:`, error);
    throw error;
  }
}

export async function crearProyecto(nombreProyecto: string): Promise<any> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/proyectos`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ nombre_proyecto: nombreProyecto }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || `Error HTTP: ${response.status}`);
    return data;
  } catch (error) {
    console.error('Error creando proyecto:', error);
    throw error;
  }
}

export async function actualizarProyecto(id: number, nombreProyecto: string): Promise<any> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/proyectos/${id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ nombre_proyecto: nombreProyecto }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || `Error HTTP: ${response.status}`);
    return data;
  } catch (error) {
    console.error(`Error actualizando proyecto ${id}:`, error);
    throw error;
  }
}

export async function eliminarProyecto(id: number): Promise<any> {
  const response = await fetchAuth(`${API_BASE_URL}/api/proyectos/${id}`, {
    method: 'DELETE',
    headers: { 'Content-Type': 'application/json' },
  });
  const data = await response.json();
  if (!response.ok) {
    const err: any = new Error(data.detail?.message || data.detail || `Error HTTP: ${response.status}`);
    err.detail = data.detail;
    throw err;
  }
  return data;
}

export async function subirImagenProyecto(id: number, archivo: File): Promise<any> {
  const formData = new FormData();
  formData.append('archivo', archivo);
  const response = await fetchAuth(`${API_BASE_URL}/api/proyectos/${id}/imagen`, {
    method: 'POST',
    body: formData,
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.detail || `Error HTTP: ${response.status}`);
  return data;
}

export async function eliminarImagenProyecto(id: number): Promise<any> {
  const response = await fetchAuth(`${API_BASE_URL}/api/proyectos/${id}/imagen`, {
    method: 'DELETE',
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.detail || `Error HTTP: ${response.status}`);
  return data;
}

// Actualizar productos de uno o varios grupos desde sus URLs de GrupLAC
export async function actualizarProductosPorUrl(urls: string[]): Promise<ApiResponse<any>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/productividad/actualizar-productos`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ urls }), // Asegurar que es { urls: [...] }
    });
    
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.detail || `Error HTTP: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error actualizando productos:', error);
    throw error;
  }
}

// SEMILLEROS

export interface Semillero {
  id_semillero: string;
  nombre_semillero: string;
  grupo_id: number | null;
  nombre_grupo: string | null;
}

export async function obtenerSemilleros(): Promise<ApiResponse<Semillero[]>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/semilleros`);
    if (!response.ok) throw new Error(`Error HTTP: ${response.status}`);
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo semilleros:', error);
    throw error;
  }
}

export async function obtenerSemilleroPorId(id: string): Promise<ApiResponse<Semillero>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/semilleros/${id}`);
    if (!response.ok) throw new Error(`Error HTTP: ${response.status}`);
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo semillero:', error);
    throw error;
  }
}

export async function crearSemillero(nombre_semillero: string, grupo_id: number | null = null): Promise<ApiResponse<any>> {
  try {
    const body: any = { nombre_semillero };
    if (grupo_id !== null) body.grupo_id = grupo_id;
    const response = await fetchAuth(`${API_BASE_URL}/api/semilleros`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    const data = await response.json();
    if (!response.ok) throw { message: data.detail || `Error HTTP: ${response.status}` };
    return data;
  } catch (error: any) {
    console.error('Error creando semillero:', error);
    throw error;
  }
}

export async function actualizarSemillero(id: string, nombre_semillero?: string, grupo_id?: number | null): Promise<ApiResponse<any>> {
  try {
    const body: any = {};
    if (nombre_semillero !== undefined) body.nombre_semillero = nombre_semillero;
    if (grupo_id !== undefined) body.grupo_id = grupo_id;
    const response = await fetchAuth(`${API_BASE_URL}/api/semilleros/${id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    const data = await response.json();
    if (!response.ok) throw { message: data.detail || `Error HTTP: ${response.status}` };
    return data;
  } catch (error: any) {
    console.error('Error actualizando semillero:', error);
    throw error;
  }
}

export async function eliminarSemillero(id: string): Promise<any> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/semilleros/${id}`, {
      method: 'DELETE',
    });
    const data = await response.json();
    if (!response.ok) throw { detail: data.detail, message: data.detail?.message || data.message || `Error HTTP: ${response.status}` };
    return data;
  } catch (error: any) {
    console.error('Error eliminando semillero:', error);
    throw error;
  }
}

// INVESTIGADORES

export interface Investigador {
  id_investigador: string;
  nombre: string;
  link_cvlac: string | null;
  link_google_scholar: string | null;
  link_orcid: string | null;
}

export async function obtenerInvestigadores(): Promise<ApiResponse<Investigador[]>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/investigadores`);
    if (!response.ok) throw new Error(`Error HTTP: ${response.status}`);
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo investigadores:', error);
    throw error;
  }
}

export async function obtenerInvestigadorPorId(id: string): Promise<ApiResponse<Investigador>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/investigadores/${id}`);
    if (!response.ok) throw new Error(`Error HTTP: ${response.status}`);
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo investigador:', error);
    throw error;
  }
}

export async function crearInvestigador(nombre: string, link_cvlac: string | null = null, link_google_scholar: string | null = null, link_orcid: string | null = null): Promise<ApiResponse<any>> {
  try {
    const body: any = { nombre };
    if (link_cvlac !== null) body.link_cvlac = link_cvlac;
    if (link_google_scholar !== null) body.link_google_scholar = link_google_scholar;
    if (link_orcid !== null) body.link_orcid = link_orcid;
    const response = await fetchAuth(`${API_BASE_URL}/api/investigadores`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    const data = await response.json();
    if (!response.ok) throw { message: data.detail || `Error HTTP: ${response.status}` };
    return data;
  } catch (error: any) {
    console.error('Error creando investigador:', error);
    throw error;
  }
}

export async function actualizarInvestigador(id: string, nombre?: string, link_cvlac?: string | null, link_google_scholar?: string | null, link_orcid?: string | null): Promise<ApiResponse<any>> {
  try {
    const body: any = {};
    if (nombre !== undefined) body.nombre = nombre;
    if (link_cvlac !== undefined) body.link_cvlac = link_cvlac;
    if (link_google_scholar !== undefined) body.link_google_scholar = link_google_scholar;
    if (link_orcid !== undefined) body.link_orcid = link_orcid;
    const response = await fetchAuth(`${API_BASE_URL}/api/investigadores/${id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    const data = await response.json();
    if (!response.ok) throw { message: data.detail || `Error HTTP: ${response.status}` };
    return data;
  } catch (error: any) {
    console.error('Error actualizando investigador:', error);
    throw error;
  }
}

export async function eliminarInvestigador(id: string): Promise<any> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/investigadores/${id}`, {
      method: 'DELETE',
    });
    const data = await response.json();
    if (!response.ok) throw { detail: data.detail, message: data.detail?.message || data.message || `Error HTTP: ${response.status}` };
    return data;
  } catch (error: any) {
    console.error('Error eliminando investigador:', error);
    throw error;
  }
}

// PROYECTOS DE INVESTIGACION

export interface ProyectoInvestigacion {
  id_proyecto_investigacion: string;
  nombre_proyecto: string;
  estado: string;
  codigo: string;
  fecha_inicio: string;
  fecha_finalizacion: string;
  convocatoria: string | null;
  fecha_aprob_cierre_comite: string | null;
  num_acta_cierre: string | null;
  investigador_principal_id: string | null;
  nombre_investigador: string | null;
  valor_total?: number | string | null;
  resumen?: string | null;
  problema_investigacion?: string | null;
  pregunta_problema?: string | null;
  objetivo_general?: string | null;
  tipo_proyecto_id?: string | null;
  nombre_tipo_proyecto?: string | null;
  subtipo_proyecto_id?: string | null;
  nombre_subtipo_proyecto?: string | null;
  semilleros?: any[];
  coinvestigadores?: any[];
  estudiantes?: any[];
  grupos?: any[];
  informes_parciales?: any[];
  productos_esperados?: any[];
  productos_entregados?: any[];
  novedades?: any[];
  ods?: OdsItem[];
  lineas_investigacion?: LineaInvestigacionItem[];
  financiadores?: FinanciadorProyecto[];
  proyectos_curriculares?: ProyectoCurricularAsociado[];
  impactos?: ImpactoProyecto[];
}

export async function obtenerProyectosInvestigacion(): Promise<ApiResponse<ProyectoInvestigacion[]>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/proyectos-investigacion`);
    if (!response.ok) throw new Error(`Error HTTP: ${response.status}`);
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo proyectos de investigación:', error);
    throw error;
  }
}

// ESTADÍSTICAS DE PROYECTOS DE INVESTIGACIÓN (gráficas, tablas y exportación)

// Filtros de la consulta de estadísticas (todos opcionales y excluyentes
// entre año específico y rango de años — lo valida el backend con 400).
export interface FiltrosEstadisticasProyecto {
  anio_especifico?: number;
  anio_inicio?: number;
  anio_fin?: number;
  proyecto_curricular_id?: number;
  grupo_id?: number;
}

export interface DatoAnillo {
  nombre: string;
  cantidad: number;
  porcentaje: number;
}

export interface DatoEstadoAnillo {
  estado: string;
  nombre: string;
  cantidad: number;
  porcentaje: number;
}

export interface ResumenSubtipos {
  total_pi: number;
  proyectos_internos: number;
  interno_especie: number;
  interno_dinero: number;
  proyectos_externos: number;
  externo_especie: number;
  externo_dinero: number;
}

export interface DesgloseTipo {
  nombre: string;
  cantidad: number;
  porcentaje: number;
  especie: number;
  dinero: number;
}

export interface FinanciadorEstadistica {
  nombre_financiador: string;
  cantidad_proyectos: number;
  monto_especie: number;
  monto_dinero: number;
}

export interface ProyectoListaEstadistica {
  id_proyecto_investigacion: string;
  nombre_proyecto: string;
  estado: string;
  nombre_tipo: string;
  nombre_subtipo: string;
  fecha_inicio: string;
  fecha_finalizacion: string;
}

export interface DatosEstadisticasProyecto {
  filtros: FiltrosEstadisticasProyecto;
  total_proyectos: number;
  subtipos: {
    donut: DatoAnillo[];
    resumen: ResumenSubtipos;
    desglose: DesgloseTipo[];
  };
  tipos: DatoAnillo[];
  estados: DatoEstadoAnillo[];
  financiadores: FinanciadorEstadistica[];
  proyectos: ProyectoListaEstadistica[];
}

// Consultar estadísticas de proyectos (sin filtros devuelve todos los PI)
export async function consultarEstadisticasProyecto(
  filtros: FiltrosEstadisticasProyecto
): Promise<ApiResponse<DatosEstadisticasProyecto>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/proyectos-investigacion/estadisticas`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(filtros || {})
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(data.detail || `Error HTTP: ${response.status}`);
    }
    return data;
  } catch (error) {
    console.error('Error consultando estadísticas de proyectos:', error);
    throw error;
  }
}

// Exportar estadísticas de proyectos a Excel (4 hojas: Subtipos, Estados,
// Financiadores y Proyectos), con o sin filtros.
export async function exportarEstadisticasProyecto(
  filtros: FiltrosEstadisticasProyecto,
  ruta: string,
  nombre_excel: string
): Promise<any> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/proyectos-investigacion/estadisticas/exportar-excel`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ filtros, ruta, nombre_excel })
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(data.detail || `Error HTTP: ${response.status}`);
    }
    return data;
  } catch (error) {
    console.error('Error exportando estadísticas de proyectos:', error);
    throw error;
  }
}

export interface ProductoEsperadoExtraccion {
  categoria: string;
  cantidad: number;
}

// ODS / líneas de investigación / financiadores / proyectos curriculares
// (catálogos y vínculos del proyecto de investigación)

export interface OdsItem {
  id_ods: string;
  nombre_ods: string;
}

export interface LineaInvestigacionItem {
  id_linea_investigacion: string;
  nombre_linea_investigacion: string;
}

export interface FinanciadorProyecto {
  id_financiador?: string;
  nombre_financiador: string;
  dinero: number | string | null;
  especie: number | string | null;
  monto_total: number | string | null;
}

// Entrada del catálogo maestro de FINANCIADORES (para autocompletado/evitar duplicados)
export interface FinanciadorCatalogo {
  id_financiador: string;
  nombre_financiador: string;
}

export interface FinanciadorExtraccion {
  nombre: string;
  dinero: number;
  especie: number;
  monto_total: number;
}

// Impactos del proyecto (sección 13): catálogo TIPOS_IMPACTO y vínculos
export interface TipoImpactoCatalogo {
  id_tipo_impacto: string;
  nombre_tipo_impacto: string;
}

export interface ImpactoProyecto {
  id_tipo_impacto?: string;
  nombre_tipo_impacto: string;
  tipo_plazo: string | null;
  justificacion: string | null;
}

// Fila tal como sale del extractor del PDF (tipo ya comparado en el back)
export interface ImpactoExtraccion {
  tipo_impacto: string;
  tipo_plazo: string;
  justificacion: string;
}

export interface ProyectoCurricularAsociado {
  id_proyecto: number;
  nombre_proyecto: string;
}

export interface ExtraccionPdfProyecto {
  nombre_proyecto: string | null;
  codigo: string | null;
  fecha_inicio: string | null;
  fecha_finalizacion: string | null;
  convocatoria: string | null;
  investigador_principal_nombre: string | null;
  coinvestigadores_nombres: string[];
  estudiantes_nombres: string[];
  grupos_nombres: string[];
  semilleros_nombres: string[];
  productos_esperados: ProductoEsperadoExtraccion[];
  valor_total: number | null;
  resumen: string | null;
  problema_investigacion: string | null;
  pregunta_problema: string | null;
  objetivo_general: string | null;
  tipo_proyecto: string | null;
  subtipo_proyecto: string | null;
  ods_nombres: string[];
  lineas_investigacion_nombres: string[];
  financiadores: FinanciadorExtraccion[];
  impactos: ImpactoExtraccion[];
}

export async function extraerProyectoDesdePdf(archivo: File): Promise<ApiResponse<ExtraccionPdfProyecto>> {
  const fd = new FormData();
  fd.append('archivo', archivo);
  const response = await fetchAuth(`${API_BASE_URL}/api/proyectos-investigacion/extraer-pdf`, {
    method: 'POST',
    body: fd,
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || `Error HTTP: ${response.status}`);
  return data;
}

export async function obtenerProyectoInvestigacionPorId(id: string): Promise<ApiResponse<ProyectoInvestigacion>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/proyectos-investigacion/${id}`);
    if (!response.ok) throw new Error(`Error HTTP: ${response.status}`);
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo proyecto de investigación:', error);
    throw error;
  }
}

export interface CrearProyectoInvestigacionPayload {
  nombre_proyecto: string;
  codigo: string;
  fecha_inicio: string;
  fecha_finalizacion: string;
  estado?: string;
  convocatoria?: string | null;
  investigador_principal_id?: string | null;
  valor_total?: number | null;
  resumen?: string | null;
  problema_investigacion?: string | null;
  pregunta_problema?: string | null;
  objetivo_general?: string | null;
  tipo_proyecto?: string | null;
  subtipo_proyecto?: string | null;
}

export async function crearProyectoInvestigacion(payload: CrearProyectoInvestigacionPayload): Promise<any> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/proyectos-investigacion`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || `Error HTTP: ${response.status}`);
    return data;
  } catch (error) {
    console.error('Error creando proyecto de investigación:', error);
    throw error;
  }
}

export async function actualizarProyectoInvestigacion(id: string, datos: Record<string, any>): Promise<any> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/proyectos-investigacion/${id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(datos),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || `Error HTTP: ${response.status}`);
    return data;
  } catch (error) {
    console.error('Error actualizando proyecto de investigación:', error);
    throw error;
  }
}

async function asociarLista(idProyecto: string, recurso: string, body: Record<string, any>): Promise<any> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/proyectos-investigacion/${idProyecto}/${recurso}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || `Error HTTP: ${response.status}`);
    return data;
  } catch (error) {
    console.error(`Error asociando ${recurso}:`, error);
    throw error;
  }
}

export async function asociarCoinvestigadores(idProyecto: string, investigador_ids: string[]): Promise<any> {
  return asociarLista(idProyecto, 'coinvestigadores', { investigador_ids });
}

export async function asociarEstudiantes(idProyecto: string, estudiante_ids: string[]): Promise<any> {
  return asociarLista(idProyecto, 'estudiantes', { estudiante_ids });
}

export async function asociarSemilleros(idProyecto: string, semillero_ids: string[]): Promise<any> {
  return asociarLista(idProyecto, 'semilleros', { semillero_ids });
}

export async function asociarGrupos(idProyecto: string, grupo_ids: number[]): Promise<any> {
  return asociarLista(idProyecto, 'grupos', { grupo_ids });
}

// ODS / LÍNEAS DE INVESTIGACIÓN / FINANCIADORES / PROYECTOS CURRICULARES

async function obtenerAsociacion<T>(idProyecto: string, recurso: string): Promise<ApiResponse<T[]>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/proyectos-investigacion/${idProyecto}/${recurso}`);
    if (!response.ok) throw new Error(`Error HTTP: ${response.status}`);
    return await response.json();
  } catch (error) {
    console.error(`Error obteniendo ${recurso} del proyecto:`, error);
    throw error;
  }
}

export async function obtenerCatalogoOds(): Promise<ApiResponse<OdsItem[]>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/ods`);
    if (!response.ok) throw new Error(`Error HTTP: ${response.status}`);
    return await response.json();
  } catch (error) {
    console.error('Error obteniendo el catálogo de ODS:', error);
    throw error;
  }
}

export async function obtenerCatalogoLineasInvestigacion(): Promise<ApiResponse<LineaInvestigacionItem[]>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/lineas-investigacion`);
    if (!response.ok) throw new Error(`Error HTTP: ${response.status}`);
    return await response.json();
  } catch (error) {
    console.error('Error obteniendo el catálogo de líneas de investigación:', error);
    throw error;
  }
}

export async function obtenerOdsProyecto(idProyecto: string): Promise<ApiResponse<OdsItem[]>> {
  return obtenerAsociacion<OdsItem>(idProyecto, 'ods');
}

export async function asociarOds(idProyecto: string, ods_nombres: string[]): Promise<any> {
  return asociarLista(idProyecto, 'ods', { ods_nombres });
}

export async function obtenerLineasProyecto(idProyecto: string): Promise<ApiResponse<LineaInvestigacionItem[]>> {
  return obtenerAsociacion<LineaInvestigacionItem>(idProyecto, 'lineas-investigacion');
}

export async function asociarLineasInvestigacion(idProyecto: string, lineas_nombres: string[]): Promise<any> {
  return asociarLista(idProyecto, 'lineas-investigacion', { lineas_nombres });
}

export async function obtenerFinanciadoresProyecto(idProyecto: string): Promise<ApiResponse<FinanciadorProyecto[]>> {
  return obtenerAsociacion<FinanciadorProyecto>(idProyecto, 'financiadores');
}

export async function asociarFinanciadores(idProyecto: string, financiadores: Array<{ nombre_financiador: string; dinero: number | null; especie: number | null; monto_total: number | null }>): Promise<any> {
  return asociarLista(idProyecto, 'financiadores', { financiadores });
}

export async function obtenerCatalogoFinanciadores(): Promise<ApiResponse<FinanciadorCatalogo[]>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/financiadores`);
    if (!response.ok) throw new Error(`Error HTTP: ${response.status}`);
    return await response.json();
  } catch (error) {
    console.error('Error obteniendo el catálogo de financiadores:', error);
    throw error;
  }
}

// Si el financiador ya existe (aunque venga con otras mayúsculas o sin espacios),
// el backend devuelve el existente en vez de duplicarlo (creado: false).
export async function crearFinanciador(nombre: string): Promise<{ status: string; message: string; creado: boolean; data: FinanciadorCatalogo }> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/financiadores`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ nombre_financiador: nombre })
    });
    const json = await response.json();
    if (!response.ok) throw new Error(json?.detail || `Error HTTP: ${response.status}`);
    return json;
  } catch (error) {
    console.error('Error creando el financiador:', error);
    throw error;
  }
}

export async function obtenerProyectosCurricularesProyecto(idProyecto: string): Promise<ApiResponse<ProyectoCurricularAsociado[]>> {
  return obtenerAsociacion<ProyectoCurricularAsociado>(idProyecto, 'proyectos-curriculares');
}

export async function asociarProyectosCurriculares(idProyecto: string, proyecto_curricular_ids: number[]): Promise<any> {
  return asociarLista(idProyecto, 'proyectos-curriculares', { proyecto_curricular_ids });
}

// IMPACTOS DEL PROYECTO (sección 13)

export async function obtenerCatalogoTiposImpacto(): Promise<ApiResponse<TipoImpactoCatalogo[]>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/tipos-impacto`);
    if (!response.ok) throw new Error(`Error HTTP: ${response.status}`);
    return await response.json();
  } catch (error) {
    console.error('Error obteniendo el catálogo de tipos de impacto:', error);
    throw error;
  }
}

export async function obtenerImpactosProyecto(idProyecto: string): Promise<ApiResponse<ImpactoProyecto[]>> {
  return obtenerAsociacion<ImpactoProyecto>(idProyecto, 'impactos');
}

export async function asociarImpactos(
  idProyecto: string,
  impactos: Array<{ tipo_impacto: string; tipo_plazo: string | null; justificacion: string | null }>
): Promise<any> {
  return asociarLista(idProyecto, 'impactos', { impactos });
}

// TIPOS DE PRODUCTOS (proyectos de investigación)

export interface TipoProductoInv {
  id_tipo_producto: string;
  nombre_tipo_producto: string;
}

export async function obtenerTiposProductosInv(): Promise<ApiResponse<TipoProductoInv[]>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/tipos-productos`);
    if (!response.ok) throw new Error(`Error HTTP: ${response.status}`);
    return await response.json();
  } catch (error) {
    console.error('Error obteniendo tipos de productos:', error);
    throw error;
  }
}

export async function crearTipoProductoInv(nombre_tipo_producto: string): Promise<any> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/tipos-productos`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ nombre_tipo_producto }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || `Error HTTP: ${response.status}`);
    return data;
  } catch (error) {
    console.error('Error creando tipo de producto:', error);
    throw error;
  }
}

export interface ProductoEsperadoPayload {
  tipo_producto_id: string;
  cantidad: number;
}

export async function guardarProductosEsperados(idProyecto: string, productos: ProductoEsperadoPayload[]): Promise<any> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/proyectos-investigacion/${idProyecto}/productos-esperados`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ productos }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || `Error HTTP: ${response.status}`);
    return data;
  } catch (error) {
    console.error('Error guardando productos esperados:', error);
    throw error;
  }
}

export interface ProductoEntregadoPayload {
  tipo_producto_id: string;
  nombre_producto: string;
}

export async function guardarProductosEntregados(idProyecto: string, productos: ProductoEntregadoPayload[]): Promise<any> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/proyectos-investigacion/${idProyecto}/productos-entregados`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ productos }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || `Error HTTP: ${response.status}`);
    return data;
  } catch (error) {
    console.error('Error guardando productos entregados:', error);
    throw error;
  }
}

// TIPOS DE NOVEDAD Y NOVEDADES

export interface TipoNovedad {
  id_tipo_novedad: string;
  nombre_tipo_novedad: string;
}

export async function obtenerTiposNovedad(): Promise<ApiResponse<TipoNovedad[]>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/tipos-novedad`);
    if (!response.ok) throw new Error(`Error HTTP: ${response.status}`);
    return await response.json();
  } catch (error) {
    console.error('Error obteniendo tipos de novedad:', error);
    throw error;
  }
}

export interface CrearNovedadPayload {
  proyecto_investigacion_id: string;
  tipo_novedad_id: string;
  motivo?: string | null;
  descripcion?: string | null;
  fecha_aprob_consejo?: string | null;
  num_acta_consejo?: string | null;
  fecha_aprob_comite?: string | null;
  num_acta_comite?: string | null;
}

export async function crearNovedad(payload: CrearNovedadPayload): Promise<any> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/novedades`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || `Error HTTP: ${response.status}`);
    return data;
  } catch (error) {
    console.error('Error creando novedad:', error);
    throw error;
  }
}

// INFORMES PARCIALES

export async function actualizarInformeParcial(idInforme: string, datos: { estado?: string; nombre_informe?: string; fecha_solicitud?: string }): Promise<any> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/informes/${idInforme}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(datos),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || `Error HTTP: ${response.status}`);
    return data;
  } catch (error) {
    console.error('Error actualizando informe parcial:', error);
    throw error;
  }
}

// ESTUDIANTES

export interface Estudiante {
  id_estudiante: string;
  nombre_estudiante: string;
}

export async function obtenerEstudiantes(): Promise<ApiResponse<Estudiante[]>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/estudiantes`);
    if (!response.ok) throw new Error(`Error HTTP: ${response.status}`);
    return await response.json();
  } catch (error) {
    console.error('Error obteniendo estudiantes:', error);
    throw error;
  }
}

export async function crearEstudiante(nombre_estudiante: string): Promise<any> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/estudiantes`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ nombre_estudiante }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || `Error HTTP: ${response.status}`);
    return data;
  } catch (error) {
    console.error('Error creando estudiante:', error);
    throw error;
  }
}

// VERIFICACIONES DE REVISTAS

export interface VerificacionRevista {
  id_verificacion: number | null;
  fuente: string;
  etiqueta: string;
  nombre_archivo: string;
  fecha_verificacion: string | null;
}

export interface ResumenVerificacionesRevistas {
  revistas_nacionales: VerificacionRevista | null;
  revistas_homologadas: VerificacionRevista | null;
}

export interface ParseoRevistas {
  filas_leidas: number;
  filas_validas: number;
  filas_invalidas: number;
  motivo_invalidas: Record<string, number>;
  conflictos: Array<Record<string, unknown>>;
}

export interface ResultadoSincronizacionRevistas {
  tipo: string;
  revistas_insertadas: number;
  revistas_actualizadas: number;
  issn_insertados: number;
  issn_actualizados: number;
  publicacion_insertadas: number;
  vigencia_insertadas: number;
  vigencia_actualizadas: number;
  omitidos: number;
  conflictos_issn: Array<Record<string, unknown>>;
  parseo?: ParseoRevistas;
  verificacion?: VerificacionRevista | { registrada: boolean; error?: string } | null;
}

function obtenerMensajeError(datos: unknown, respaldo: string): string {
  if (typeof datos === 'object' && datos !== null && 'detail' in datos) {
    const detalle = (datos as { detail?: unknown }).detail;
    if (typeof detalle === 'string' && detalle.trim() !== '') return detalle;
  }
  return respaldo;
}

export async function obtenerVerificacionesRevistas(): Promise<ApiResponse<ResumenVerificacionesRevistas>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/verificaciones/revistas`);
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(obtenerMensajeError(data, `Error HTTP: ${response.status}`));
    return data;
  } catch (error) {
    console.error('Error obteniendo verificaciones de revistas:', error);
    throw error;
  }
}

async function sincronizarRevistas(archivo: File, ruta: string, descripcion: string): Promise<ApiResponse<ResultadoSincronizacionRevistas>> {
  try {
    const formulario = new FormData();
    formulario.append('archivo', archivo);
    const response = await fetchAuth(`${API_BASE_URL}${ruta}`, {
      method: 'POST',
      body: formulario,
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(obtenerMensajeError(data, `Error HTTP: ${response.status}`));
    return data;
  } catch (error) {
    console.error(descripcion, error);
    throw error;
  }
}

export async function sincronizarIndiceNacional(archivo: File): Promise<ApiResponse<ResultadoSincronizacionRevistas>> {
  return sincronizarRevistas(archivo, '/api/revistas/sincronizar-indice-nacional', 'Error sincronizando el Índice Nacional:');
}

export async function sincronizarRevistasHomologadas(archivo: File): Promise<ApiResponse<ResultadoSincronizacionRevistas>> {
  return sincronizarRevistas(archivo, '/api/revistas/sincronizar-homologadas', 'Error sincronizando las revistas homologadas:');
}
// ============================================================================
// Alertas (campana de notificaciones)
// ============================================================================

export interface Alerta {
  id_alerta: string;
  tipo_alerta: 'FINALIZACION_PROYECTO' | 'SOLICITUD_INFORME';
  estado: 'PENDIENTE' | 'ENVIADA';
  nombre_alerta: string;
  fecha_programada: string;
  created_at?: string | null;
  actualizado_at?: string | null;
  proyecto_investigacion_id: string | null;
  nombre_proyecto?: string | null;
  codigo?: string | null;
}

export interface DetalleVerificacion {
  id_alerta: string;
  nombre_alerta: string;
  proyecto: string | null;
  fecha_programada: string;
  enviada: boolean;
  error: string | null;
}

export interface ResultadoVerificacion {
  success: boolean;
  verificadas: number;
  enviadas: number;
  fallidas: number;
  ventana_dias: number;
  detalles: DetalleVerificacion[];
}

export interface FiltrosAlertas {
  estado?: 'PENDIENTE' | 'ENVIADA';
  dias?: number;
  enviadas_dias?: number;
  limite?: number;
}

// Obtener lista de alertas para la campana
export async function obtenerAlertas(filtros: FiltrosAlertas = {}): Promise<ApiResponse<Alerta[]>> {
  try {
    const params = new URLSearchParams();
    if (filtros.estado) params.append('estado', filtros.estado);
    if (filtros.dias !== undefined) params.append('dias', String(filtros.dias));
    if (filtros.enviadas_dias !== undefined) params.append('enviadas_dias', String(filtros.enviadas_dias));
    if (filtros.limite !== undefined) params.append('limite', String(filtros.limite));

    const response = await fetchAuth(`${API_BASE_URL}/api/alertas?${params.toString()}`);
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(obtenerMensajeError(data, `Error HTTP: ${response.status}`));
    return data;
  } catch (error) {
    console.error('Error obteniendo alertas:', error);
    throw error;
  }
}

// Correr el verificador de alertas pendientes (envío de correos)
export async function verificarAlertas(dias = 30): Promise<ApiResponse<ResultadoVerificacion>> {
  try {
    const response = await fetchAuth(`${API_BASE_URL}/api/alertas/verificar`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ dias }),
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(obtenerMensajeError(data, `Error HTTP: ${response.status}`));
    return data;
  } catch (error) {
    console.error('Error verificando alertas:', error);
    throw error;
  }
}
