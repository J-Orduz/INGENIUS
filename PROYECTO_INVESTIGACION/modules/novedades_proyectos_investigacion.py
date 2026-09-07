import os
import sys
from typing import Any, Dict

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import guardar_novedad


def _validar_nombre_tipo(nombre: str) -> Dict[str, Any]:
    if nombre is None:
        return {'success': False, 'error': 'El nombre del tipo de novedad es obligatorio'}
    nombre_limpio = str(nombre).strip()
    if not nombre_limpio:
        return {'success': False, 'error': 'El nombre del tipo de novedad no puede estar vacio'}
    if len(nombre_limpio) > 300:
        return {'success': False, 'error': 'El nombre del tipo de novedad no puede superar 300 caracteres'}
    return {'success': True, 'nombre': nombre_limpio}


# TIPOS DE NOVEDAD

def obtener_tipos_novedad():
    return guardar_novedad.obtener_tipos_novedad()

def obtener_tipo_novedad_por_id(id_tipo: str):
    return guardar_novedad.obtener_tipo_novedad_por_id(id_tipo)

def crear_tipo_novedad(nombre_tipo_novedad: str) -> Dict[str, Any]:
    validacion = _validar_nombre_tipo(nombre_tipo_novedad)
    if not validacion['success']:
        return validacion
    return guardar_novedad.crear_tipo_novedad(validacion['nombre'])

def actualizar_tipo_novedad(id_tipo: str, nombre_tipo_novedad: str) -> Dict[str, Any]:
    validacion = _validar_nombre_tipo(nombre_tipo_novedad)
    if not validacion['success']:
        return validacion
    return guardar_novedad.actualizar_tipo_novedad(id_tipo, validacion['nombre'])

def eliminar_tipo_novedad(id_tipo: str) -> Dict[str, Any]:
    return guardar_novedad.eliminar_tipo_novedad(id_tipo)


# NOVEDADES

def obtener_novedades_por_proyecto(id_proyecto: str):
    return guardar_novedad.obtener_novedades_por_proyecto(id_proyecto)

def obtener_novedad_por_id(id_novedad: str):
    return guardar_novedad.obtener_novedad_por_id(id_novedad)

def crear_novedad(datos: Dict[str, Any]) -> Dict[str, Any]:
    if not datos.get('proyecto_investigacion_id'):
        return {'success': False, 'error': 'El proyecto de investigacion es obligatorio'}
    if not datos.get('tipo_novedad_id'):
        return {'success': False, 'error': 'El tipo de novedad es obligatorio'}
    return guardar_novedad.crear_novedad(datos)

def actualizar_novedad(id_novedad: str, datos: Dict[str, Any]) -> Dict[str, Any]:
    if not datos:
        return {'success': False, 'error': 'No se proporcionaron campos para actualizar'}
    campos_permitidos = ['motivo', 'descripcion', 'tipo_novedad_id', 'fecha_aprob_consejo', 'num_acta_consejo', 'fecha_aprob_comite', 'num_acta_comite']
    campos_a_actualizar = {k: v for k, v in datos.items() if k in campos_permitidos}
    if not campos_a_actualizar:
        return {'success': False, 'error': 'No se proporcionaron campos validos para actualizar'}
    return guardar_novedad.actualizar_novedad(id_novedad, campos_a_actualizar)

def eliminar_novedad(id_novedad: str) -> Dict[str, Any]:
    return guardar_novedad.eliminar_novedad(id_novedad)
