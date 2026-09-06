import os
import sys
from typing import Any, Dict, Optional

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import guardar_semillero


def _validar_nombre(nombre_semillero: str) -> Dict[str, Any]:
    if nombre_semillero is None:
        return {'success': False, 'error': 'El nombre del semillero es obligatorio'}

    nombre_limpio = str(nombre_semillero).strip()
    if not nombre_limpio:
        return {'success': False, 'error': 'El nombre del semillero no puede estar vacio'}

    if len(nombre_limpio) > 500:
        return {'success': False, 'error': 'El nombre del semillero no puede superar 500 caracteres'}

    return {'success': True, 'nombre_semillero': nombre_limpio}


def obtener_semilleros():
    return guardar_semillero.obtener_todos()


def obtener_semillero_por_id(id_semillero: str):
    return guardar_semillero.obtener_por_id(id_semillero)


def crear_semillero(nombre_semillero: str, grupo_id: Optional[int] = None) -> Dict[str, Any]:
    validacion = _validar_nombre(nombre_semillero)
    if not validacion['success']:
        return validacion

    return guardar_semillero.crear(validacion['nombre_semillero'], grupo_id)


def actualizar_semillero(id_semillero: str, datos: Dict[str, Any]) -> Dict[str, Any]:
    if not datos:
        return {'success': False, 'error': 'No se proporcionaron campos para actualizar'}

    datos_a_actualizar = {}

    if 'nombre_semillero' in datos:
        validacion = _validar_nombre(datos.get('nombre_semillero'))
        if not validacion['success']:
            return validacion
        datos_a_actualizar['nombre_semillero'] = validacion['nombre_semillero']

    if 'grupo_id' in datos:
        datos_a_actualizar['grupo_id'] = datos['grupo_id']

    if not datos_a_actualizar:
        return {'success': False, 'error': 'No se proporcionaron campos validos para actualizar'}

    return guardar_semillero.actualizar(id_semillero, datos_a_actualizar)


def eliminar_semillero(id_semillero: str) -> Dict[str, Any]:
    return guardar_semillero.eliminar(id_semillero)
