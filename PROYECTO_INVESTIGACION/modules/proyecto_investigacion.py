import os
import sys
from typing import Any, Dict, List, Optional

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import guardar_proyectos_investigacion
from database import guardar_informes_parciales


ESTADOS_VALIDOS = {'VIGENTE', 'CANCELADO', 'FINALIZADO', 'SUSPENDIDO', 'CRITICO', 'PROCESO DE FINALIZACION'}


def _validar_campos_obligatorios(datos: Dict[str, Any]) -> Dict[str, Any]:
    nombre = datos.get('nombre_proyecto')
    if not nombre or not str(nombre).strip():
        return {'success': False, 'error': 'El nombre del proyecto de investigacion es obligatorio'}
    if len(str(nombre).strip()) > 700:
        return {'success': False, 'error': 'El nombre del proyecto no puede superar 700 caracteres'}

    codigo = datos.get('codigo')
    if not codigo or not str(codigo).strip():
        return {'success': False, 'error': 'El codigo del proyecto es obligatorio'}
    if len(str(codigo).strip()) > 20:
        return {'success': False, 'error': 'El codigo no puede superar 20 caracteres'}

    if not datos.get('fecha_inicio'):
        return {'success': False, 'error': 'La fecha de inicio es obligatoria'}
    if not datos.get('fecha_finalizacion'):
        return {'success': False, 'error': 'La fecha de finalizacion es obligatoria'}

    estado = datos.get('estado', 'VIGENTE')
    if estado not in ESTADOS_VALIDOS:
        return {'success': False, 'error': f'Estado no valido. Valores permitidos: {", ".join(sorted(ESTADOS_VALIDOS))}'}

    return {'success': True}


def obtener_proyectos_investigacion():
    return guardar_proyectos_investigacion.obtener_todos()


def obtener_proyecto_por_id(id_proyecto: str):
    return guardar_proyectos_investigacion.obtener_por_id(id_proyecto)


def crear_proyecto_investigacion(datos: Dict[str, Any]) -> Dict[str, Any]:
    validacion = _validar_campos_obligatorios(datos)
    if not validacion['success']:
        return validacion

    datos_limpios = {
        'nombre_proyecto': str(datos['nombre_proyecto']).strip(),
        'estado': datos.get('estado', 'VIGENTE'),
        'codigo': str(datos['codigo']).strip(),
        'fecha_inicio': datos['fecha_inicio'],
        'fecha_finalizacion': datos['fecha_finalizacion'],
        'convocatoria': datos.get('convocatoria'),
        'fecha_aprob_cierre_comite': datos.get('fecha_aprob_cierre_comite'),
        'num_acta_cierre': datos.get('num_acta_cierre'),
        'investigador_principal_id': datos.get('investigador_principal_id'),
    }

    resultado = guardar_proyectos_investigacion.crear(datos_limpios)

    if resultado['success']:
        datos_resp = resultado.get('data') or {}
        id_proyecto = datos_resp.get('id_proyecto_investigacion')
        if not id_proyecto:
            # Respaldo: el código es único, se recupera el ID recién creado
            try:
                for p in guardar_proyectos_investigacion.obtener_todos():
                    if str(p.get('codigo', '')).lower() == str(datos_limpios['codigo']).lower():
                        id_proyecto = p.get('id_proyecto_investigacion')
                        break
            except Exception:
                id_proyecto = None
        if id_proyecto:
            datos_resp['id_proyecto_investigacion'] = id_proyecto
            resultado['data'] = datos_resp
            try:
                sync = guardar_informes_parciales.sincronizar_por_fechas(
                    id_proyecto,
                    datos_limpios['fecha_inicio'],
                    datos_limpios['fecha_finalizacion']
                )
                if not sync.get('success'):
                    print(f"Advertencia sincronizando informes del proyecto {id_proyecto}: {sync.get('error')}")
            except Exception as e:
                # No se tumba la creación: se deja constancia en el log del servidor
                print(f"Advertencia sincronizando informes del proyecto {id_proyecto}: {e}")

    return resultado


def actualizar_proyecto_investigacion(id_proyecto: str, datos: Dict[str, Any]) -> Dict[str, Any]:
    if not datos:
        return {'success': False, 'error': 'No se proporcionaron campos para actualizar'}

    if 'nombre_proyecto' in datos:
        if not datos['nombre_proyecto'] or not str(datos['nombre_proyecto']).strip():
            return {'success': False, 'error': 'El nombre del proyecto no puede estar vacio'}
        if len(str(datos['nombre_proyecto']).strip()) > 700:
            return {'success': False, 'error': 'El nombre del proyecto no puede superar 700 caracteres'}
        datos['nombre_proyecto'] = str(datos['nombre_proyecto']).strip()

    if 'codigo' in datos:
        if not datos['codigo'] or not str(datos['codigo']).strip():
            return {'success': False, 'error': 'El codigo no puede estar vacio'}
        if len(str(datos['codigo']).strip()) > 20:
            return {'success': False, 'error': 'El codigo no puede superar 20 caracteres'}
        datos['codigo'] = str(datos['codigo']).strip()

    if 'estado' in datos and datos['estado']:
        if datos['estado'] not in ESTADOS_VALIDOS:
            return {'success': False, 'error': f'Estado no valido. Valores permitidos: {", ".join(sorted(ESTADOS_VALIDOS))}'}

    resultado = guardar_proyectos_investigacion.actualizar(id_proyecto, datos)

    if resultado['success'] and ('fecha_inicio' in datos or 'fecha_finalizacion' in datos):
        proyecto = guardar_proyectos_investigacion.obtener_por_id(id_proyecto)
        if proyecto:
            guardar_informes_parciales.sincronizar_por_fechas(
                id_proyecto,
                str(proyecto['fecha_inicio']),
                str(proyecto['fecha_finalizacion'])
            )

    return resultado


def eliminar_proyecto_investigacion(id_proyecto: str) -> Dict[str, Any]:
    return guardar_proyectos_investigacion.eliminar(id_proyecto)


def asociar_semilleros(id_proyecto: str, semillero_ids: List[str]) -> Dict[str, Any]:
    return guardar_proyectos_investigacion.asociar_semilleros(id_proyecto, semillero_ids)


def obtener_semilleros(id_proyecto: str):
    return guardar_proyectos_investigacion.obtener_semilleros(id_proyecto)


def asociar_coinvestigadores(id_proyecto: str, investigador_ids: List[str]) -> Dict[str, Any]:
    return guardar_proyectos_investigacion.asociar_coinvestigadores(id_proyecto, investigador_ids)


def obtener_coinvestigadores(id_proyecto: str):
    return guardar_proyectos_investigacion.obtener_coinvestigadores(id_proyecto)


def asociar_estudiantes(id_proyecto: str, estudiante_ids: List[str]) -> Dict[str, Any]:
    return guardar_proyectos_investigacion.asociar_estudiantes(id_proyecto, estudiante_ids)


def obtener_estudiantes(id_proyecto: str):
    return guardar_proyectos_investigacion.obtener_estudiantes(id_proyecto)


def asociar_grupos(id_proyecto: str, grupo_ids: List[int]) -> Dict[str, Any]:
    return guardar_proyectos_investigacion.asociar_grupos(id_proyecto, grupo_ids)


def obtener_grupos(id_proyecto: str):
    return guardar_proyectos_investigacion.obtener_grupos(id_proyecto)


def obtener_informes_parciales(id_proyecto: str):
    return guardar_informes_parciales.obtener_por_proyecto(id_proyecto)


def actualizar_informe_parcial(id_informe: str, datos: Dict[str, Any]) -> Dict[str, Any]:
    if not datos:
        return {'success': False, 'error': 'No se proporcionaron campos para actualizar'}

    campos_permitidos = ['nombre_informe', 'fecha_solicitud', 'estado']
    campos_a_actualizar = {k: v for k, v in datos.items() if k in campos_permitidos}
    if not campos_a_actualizar:
        return {'success': False, 'error': 'No se proporcionaron campos validos para actualizar'}

    return guardar_informes_parciales.actualizar(id_informe, campos_a_actualizar)
