import os
import sys
from typing import Any, Dict

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import guardar_proyecto


def _validar_nombre(nombre_proyecto: str) -> Dict[str, Any]:
    if nombre_proyecto is None:
        return {'success': False, 'error': 'El nombre del proyecto curricular es obligatorio'}

    nombre_limpio = str(nombre_proyecto).strip()
    if not nombre_limpio:
        return {'success': False, 'error': 'El nombre del proyecto curricular no puede estar vacio'}

    if len(nombre_limpio) > 255:
        return {'success': False, 'error': 'El nombre del proyecto curricular no puede superar 255 caracteres'}

    return {'success': True, 'nombre_proyecto': nombre_limpio}


def obtener_proyectos():
    """Obtiene todos los proyectos curriculares"""
    return guardar_proyecto.obtener_todos()


def obtener_proyecto_por_id(id_proyecto: int):
    """Obtiene un proyecto curricular por ID"""
    return guardar_proyecto.obtener_por_id(id_proyecto)


def crear_proyecto(nombre_proyecto: str) -> Dict[str, Any]:
    """Valida y crea un proyecto curricular"""
    validacion = _validar_nombre(nombre_proyecto)
    if not validacion['success']:
        return validacion

    return guardar_proyecto.crear(validacion['nombre_proyecto'])


def actualizar_proyecto(id_proyecto: int, datos: Dict[str, Any]) -> Dict[str, Any]:
    """Valida y actualiza un proyecto curricular"""
    if not datos or 'nombre_proyecto' not in datos:
        return {'success': False, 'error': 'No se proporcionaron campos validos para actualizar'}

    validacion = _validar_nombre(datos.get('nombre_proyecto'))
    if not validacion['success']:
        return validacion

    return guardar_proyecto.actualizar(id_proyecto, validacion['nombre_proyecto'])


def eliminar_proyecto(id_proyecto: int) -> Dict[str, Any]:
    """Elimina un proyecto curricular si no tiene asociaciones"""
    return guardar_proyecto.eliminar(id_proyecto)


def subir_imagen(id_proyecto: int, nombre_archivo: str) -> Dict[str, Any]:
    """Guarda la ruta de la imagen en la base de datos"""
    proyecto = guardar_proyecto.obtener_por_id(id_proyecto)
    if not proyecto:
        return {'success': False, 'error': f'No existe un proyecto curricular con ID: {id_proyecto}'}
    return guardar_proyecto.guardar_imagen(id_proyecto, nombre_archivo)


def eliminar_imagen(id_proyecto: int) -> Dict[str, Any]:
    """Elimina la imagen de un proyecto curricular"""
    return guardar_proyecto.eliminar_imagen(id_proyecto)
