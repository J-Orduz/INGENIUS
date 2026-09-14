import os
import sys
from typing import Any, Dict

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import guardar_estudiante


def _validar_nombre(nombre_estudiante: str) -> Dict[str, Any]:
    if nombre_estudiante is None:
        return {'success': False, 'error': 'El nombre del estudiante es obligatorio'}

    nombre_limpio = str(nombre_estudiante).strip()
    if not nombre_limpio:
        return {'success': False, 'error': 'El nombre del estudiante no puede estar vacio'}

    if len(nombre_limpio) > 300:
        return {'success': False, 'error': 'El nombre del estudiante no puede superar 300 caracteres'}

    return {'success': True, 'nombre_estudiante': nombre_limpio}


def obtener_estudiantes():
    return guardar_estudiante.obtener_todos()


def obtener_estudiante_por_id(id_estudiante: str):
    return guardar_estudiante.obtener_por_id(id_estudiante)


def crear_estudiante(nombre_estudiante: str) -> Dict[str, Any]:
    validacion = _validar_nombre(nombre_estudiante)
    if not validacion['success']:
        return validacion

    return guardar_estudiante.crear(validacion['nombre_estudiante'])


def actualizar_estudiante(id_estudiante: str, datos: Dict[str, Any]) -> Dict[str, Any]:
    if not datos or 'nombre_estudiante' not in datos:
        return {'success': False, 'error': 'No se proporcionaron campos validos para actualizar'}

    validacion = _validar_nombre(datos.get('nombre_estudiante'))
    if not validacion['success']:
        return validacion

    return guardar_estudiante.actualizar(id_estudiante, validacion['nombre_estudiante'])


def eliminar_estudiante(id_estudiante: str) -> Dict[str, Any]:
    return guardar_estudiante.eliminar(id_estudiante)
