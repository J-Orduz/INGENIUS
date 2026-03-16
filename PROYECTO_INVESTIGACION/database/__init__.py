from .connection import get_connection, test_connection
from . import guardar_grupo
from . import guardar_articulo
# from . import guardar_capitulo
# from . import guardar_evento
# from . import guardar_libro
# from . import guardar_prototipo
# from . import guardar_software
# from . import guardar_trabajo_dirigido
from . import mainBD

__all__ = [
    'get_connection', 'test_connection',
    'guardar_grupo', 
    'guardar_articulo', 
    # 'guardar_capitulo',
    # 'guardar_evento', 'guardar_libro', 'guardar_prototipo',
    # 'guardar_software', 'guardar_trabajo_dirigido', 
    'mainBD'
]