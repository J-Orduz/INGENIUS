import os
import sys
from typing import Any, Dict, Optional

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import guardar_investigador


def _validar_nombre(nombre: str) -> Dict[str, Any]:
    if nombre is None:
        return {'success': False, 'error': 'El nombre del investigador es obligatorio'}

    nombre_limpio = str(nombre).strip()
    if not nombre_limpio:
        return {'success': False, 'error': 'El nombre del investigador no puede estar vacio'}

    if len(nombre_limpio) > 300:
        return {'success': False, 'error': 'El nombre del investigador no puede superar 300 caracteres'}

    return {'success': True, 'nombre': nombre_limpio}


def _validar_link_cvlac(link_cvlac: Optional[str]) -> Optional[str]:
    if link_cvlac is None or str(link_cvlac).strip() == '':
        return None
    link_limpio = str(link_cvlac).strip()
    if len(link_limpio) > 200:
        return None
    return link_limpio


def obtener_investigadores():
    return guardar_investigador.obtener_todos()


def obtener_investigador_por_id(id_investigador: str):
    return guardar_investigador.obtener_por_id(id_investigador)


def crear_investigador(nombre: str, link_cvlac: Optional[str] = None) -> Dict[str, Any]:
    validacion = _validar_nombre(nombre)
    if not validacion['success']:
        return validacion

    link_limpio = _validar_link_cvlac(link_cvlac)
    return guardar_investigador.crear(validacion['nombre'], link_limpio)


def actualizar_investigador(id_investigador: str, datos: Dict[str, Any]) -> Dict[str, Any]:
    if not datos:
        return {'success': False, 'error': 'No se proporcionaron campos para actualizar'}

    datos_a_actualizar = {}

    if 'nombre' in datos:
        validacion = _validar_nombre(datos.get('nombre'))
        if not validacion['success']:
            return validacion
        datos_a_actualizar['nombre'] = validacion['nombre']

    if 'link_cvlac' in datos:
        datos_a_actualizar['link_cvlac'] = _validar_link_cvlac(datos.get('link_cvlac'))

    if not datos_a_actualizar:
        return {'success': False, 'error': 'No se proporcionaron campos validos para actualizar'}

    return guardar_investigador.actualizar(id_investigador, datos_a_actualizar)


def eliminar_investigador(id_investigador: str) -> Dict[str, Any]:
    return guardar_investigador.eliminar(id_investigador)
