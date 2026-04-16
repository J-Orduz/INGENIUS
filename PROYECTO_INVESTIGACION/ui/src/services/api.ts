const API_BASE_URL = 'http://localhost:8000';

export interface GrupoCuadroMaestro {
  nombre_grupo: string;
  cod_minciencias: string;
  clasificacion: string;
  num_proyectos_recursos_internos: number;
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