import os
import sys
from typing import Any, Dict, List

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import guardar_productos_proyectos_investigacion


def _validar_nombre_tipo(nombre: str) -> Dict[str, Any]:
    if nombre is None:
        return {'success': False, 'error': 'El nombre del tipo de producto es obligatorio'}
    nombre_limpio = str(nombre).strip()
    if not nombre_limpio:
        return {'success': False, 'error': 'El nombre del tipo de producto no puede estar vacio'}
    if len(nombre_limpio) > 200:
        return {'success': False, 'error': 'El nombre del tipo de producto no puede superar 200 caracteres'}
    return {'success': True, 'nombre': nombre_limpio}


# TIPOS DE PRODUCTOS

def obtener_tipos_productos():
    return guardar_productos_proyectos_investigacion.obtener_tipos_productos()


def obtener_tipo_producto_por_id(id_tipo: str):
    return guardar_productos_proyectos_investigacion.obtener_tipo_producto_por_id(id_tipo)


def crear_tipo_producto(nombre_tipo_producto: str) -> Dict[str, Any]:
    validacion = _validar_nombre_tipo(nombre_tipo_producto)
    if not validacion['success']:
        return validacion
    return guardar_productos_proyectos_investigacion.crear_tipo_producto(validacion['nombre'])


def actualizar_tipo_producto(id_tipo: str, nombre_tipo_producto: str) -> Dict[str, Any]:
    validacion = _validar_nombre_tipo(nombre_tipo_producto)
    if not validacion['success']:
        return validacion
    return guardar_productos_proyectos_investigacion.actualizar_tipo_producto(id_tipo, validacion['nombre'])


def eliminar_tipo_producto(id_tipo: str) -> Dict[str, Any]:
    return guardar_productos_proyectos_investigacion.eliminar_tipo_producto(id_tipo)


# PRODUCTOS ESPERADOS

def obtener_productos_esperados(id_proyecto: str):
    return guardar_productos_proyectos_investigacion.obtener_productos_esperados(id_proyecto)


def guardar_productos_esperados(id_proyecto: str, productos: List[Dict[str, Any]]) -> Dict[str, Any]:
    for i, prod in enumerate(productos):
        if not prod.get('tipo_producto_id'):
            return {'success': False, 'error': f'El producto esperado en la posicion {i+1} no tiene tipo_producto_id'}
        if prod.get('cantidad') is None or int(prod.get('cantidad', 0)) < 0:
            return {'success': False, 'error': f'El producto esperado en la posicion {i+1} tiene cantidad invalida'}
    return guardar_productos_proyectos_investigacion.guardar_productos_esperados(id_proyecto, productos)


# PRODUCTOS ENTREGADOS

def obtener_productos_entregados(id_proyecto: str):
    return guardar_productos_proyectos_investigacion.obtener_productos_entregados(id_proyecto)


def guardar_productos_entregados(id_proyecto: str, productos: List[Dict[str, Any]]) -> Dict[str, Any]:
    for i, prod in enumerate(productos):
        if not prod.get('tipo_producto_id'):
            return {'success': False, 'error': f'El producto entregado en la posicion {i+1} no tiene tipo_producto_id'}
        if not prod.get('nombre_producto') or not str(prod.get('nombre_producto', '')).strip():
            return {'success': False, 'error': f'El producto entregado en la posicion {i+1} no tiene nombre'}
    return guardar_productos_proyectos_investigacion.guardar_productos_entregados(id_proyecto, productos)
