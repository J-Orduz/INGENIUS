"""Composición del backend. Los routers piden servicios aquí vía Depends;
ningún router instancia adaptadores concretos a nivel de módulo."""

from functools import lru_cache
from backend.alertas.application.service import AlertaService
from backend.alertas.infrastructure.adapters.mysql_repository import MySQLAlertaRepository
from backend.alertas.infrastructure.adapters.brevo_mailer import BrevoMailer
from backend.auth.application.service import AuthService
from backend.auth.infrastructure.adapters.bcrypt_hasher import BcryptPasswordHasher
from backend.auth.infrastructure.adapters.jwt_token_service import JwtTokenService
from backend.auth.infrastructure.adapters.keyring_msal_cache import KeyringMsalCache
from backend.auth.infrastructure.adapters.microsoft_verifier import MicrosoftIdTokenVerifier
from backend.auth.infrastructure.adapters.mysql_usuario_repository import MySQLUsuarioRepository
from backend.actualizacion_productos.application.importador_excel import ImportadorExcelService
from backend.actualizacion_productos.application.service import ActualizacionProductosService
from backend.actualizacion_productos.infrastructure.grup_lac.actualizador import GrupLacActualizador
from backend.actualizacion_productos.infrastructure.adapters.excel_importer import ExcelGrupoImporter
from backend.catalogos.application.service import CatalogoNovedadesService, CatalogoProductosService
from backend.catalogos.infrastructure.adapters.mysql_repository import (
    MySQLTiposNovedadRepository,
    MySQLTiposProductoRepository,
)
from backend.clasificacion_issn.application.service import ClasificacionISSNService
from backend.clasificacion_issn.infrastructure.adapters.mysql_repository import MySQLRevistaRepository
from backend.cuadro_maestro.application.service import CuadroMaestroService
from backend.cuadro_maestro.infrastructure.exports.excel_exporter import ExcelCuadroMaestroExporter
from backend.cuadro_maestro.infrastructure.adapters.mysql_consultas import MySQLCuadroMaestroQuery
from backend.grupos_investigacion.application.service import GrupoService
from backend.grupos_investigacion.infrastructure.adapters.mysql_repository import MySQLGrupoRepository
from backend.novedades.application.service import NovedadService
from backend.novedades.infrastructure.adapters.mysql_repository import MySQLNovedadRepository
from backend.personas.application.service import EstudianteService, InvestigadorService
from backend.personas.infrastructure.adapters.mysql_repository import (
    MySQLEstudianteRepository,
    MySQLInvestigadorRepository,
)
from backend.estadisticas_proyectos.application.service import EstadisticasProyectosService
from backend.estadisticas_proyectos.infrastructure.exports.excel_exporter import (
    ExcelEstadisticasProyectosExporter,
)
from backend.estadisticas_proyectos.infrastructure.adapters.estadisticas_mysql import (
    EstadisticasProyectoMySQLQuery,
)
from backend.productividad.application.service import ProductividadService
from backend.productividad.infrastructure.exports.excel_exporter import ExcelProductividadExporter
from backend.productividad.infrastructure.adapters.mysql_consultas import MySQLProductividadQuery
from backend.proyectos_curriculares.application.service import ProyectoCurricularService
from backend.proyectos_curriculares.infrastructure.adapters.mysql_repository import (
    MySQLProyectoCurricularRepository,
)
from backend.proyectos_investigacion.application.service import ProyectoInvestigacionService
from backend.proyectos_investigacion.infrastructure.pdf.extractor_adapter import PdfProyectoExtractor
from backend.proyectos_investigacion.infrastructure.adapters.mysql_repository import (
    MySQLProyectoInvestigacionRepository,
)
from backend.revistas.application.service import RevistasService
from backend.revistas.infrastructure.adapters.catalogo_mysql import MySQLCatalogoRevistas
from backend.revistas.infrastructure.adapters.indice_nacional_csv import (
    IndiceNacionalCSVParser,
)
from backend.configuracion.application.service import ConfiguracionService
from backend.configuracion.infrastructure.adapters.archivo_paleta import (
    ArchivoPaletaRepository,
)
from backend.configuracion.infrastructure.adapters.imagenes_app import ImagenesAppAdapter
from backend.revistas.infrastructure.adapters.publindex_pdf import PublindexPDFParser
from backend.semilleros.application.service import SemilleroService
from backend.semilleros.infrastructure.adapters.mysql_repository import MySQLSemilleroRepository
from backend.verificaciones.application.service import VerificacionService
from backend.verificaciones.infrastructure.adapters.mysql_repository import (
    MySQLVerificacionRepository,
)

class Container:
    """Fábrica de adaptadores + casos de uso. Un singleton por proceso está bien
    porque los adaptadores no guardan estado (abren conexión por operación)."""

    def proyectos_curriculares(self) -> ProyectoCurricularService:
        return ProyectoCurricularService(MySQLProyectoCurricularRepository())

    def clasificacion_issn(self) -> ClasificacionISSNService:
        return ClasificacionISSNService(MySQLRevistaRepository(), self.catalogo_revistas())

    def investigadores(self) -> InvestigadorService:
        return InvestigadorService(MySQLInvestigadorRepository())

    def estudiantes(self) -> EstudianteService:
        return EstudianteService(MySQLEstudianteRepository())

    def semilleros(self) -> SemilleroService:
        return SemilleroService(MySQLSemilleroRepository())

    def novedades(self) -> NovedadService:
        return NovedadService(MySQLNovedadRepository())

    def grupos(self) -> GrupoService:
        return GrupoService(MySQLGrupoRepository())

    def proyectos_investigacion(self) -> ProyectoInvestigacionService:
        repository = MySQLProyectoInvestigacionRepository()
        return ProyectoInvestigacionService(
            repository,
            repository,
            repository,
            MySQLNovedadRepository(),
            PdfProyectoExtractor(),
            self.alertas(),
        )

    def alertas(self) -> AlertaService:
        return AlertaService(MySQLAlertaRepository(), BrevoMailer())

    def productividad(self) -> ProductividadService:
        return ProductividadService(MySQLProductividadQuery(), ExcelProductividadExporter())

    def estadisticas_proyectos(self) -> EstadisticasProyectosService:
        return EstadisticasProyectosService(
            EstadisticasProyectoMySQLQuery(), ExcelEstadisticasProyectosExporter()
        )

    def cuadro_maestro(self) -> CuadroMaestroService:
        return CuadroMaestroService(MySQLCuadroMaestroQuery(), ExcelCuadroMaestroExporter())

    def catalogo_productos(self) -> CatalogoProductosService:
        return CatalogoProductosService(MySQLTiposProductoRepository())

    def catalogo_novedades(self) -> CatalogoNovedadesService:
        return CatalogoNovedadesService(MySQLTiposNovedadRepository())

    def actualizacion_productos(self) -> ActualizacionProductosService:
        return ActualizacionProductosService(GrupLacActualizador())

    def importador_excel(self) -> ImportadorExcelService:
        return ImportadorExcelService(ExcelGrupoImporter())

    def catalogo_revistas(self) -> MySQLCatalogoRevistas:
        return MySQLCatalogoRevistas()

    def revistas(self) -> RevistasService:
        return RevistasService(
            self.catalogo_revistas(),
            IndiceNacionalCSVParser(),
            PublindexPDFParser(),
            MySQLVerificacionRepository(),
        )

    def verificaciones(self) -> VerificacionService:
        return VerificacionService(MySQLVerificacionRepository())

    def auth(self) -> AuthService:
        """Login local, registro, Microsoft y gestión de usuarios."""
        return AuthService(
            MySQLUsuarioRepository(),
            BcryptPasswordHasher(),
            JwtTokenService(),
            MicrosoftIdTokenVerifier(),
        )

    def configuracion(self) -> ConfiguracionService:
        """Paleta de colores (JSON) + imágenes de ui/public."""
        return ConfiguracionService(ArchivoPaletaRepository(), ImagenesAppAdapter())

    def msal_cache(self) -> KeyringMsalCache:
        """Caché MSAL en el almacén seguro del SO (Credential Manager)."""
        return KeyringMsalCache()


@lru_cache(maxsize=1)
def get_container() -> Container:
    return Container()


# Dependencias FastAPI (una por servicio para tipado claro en los routers).
def get_clasificacion_issn_service() -> ClasificacionISSNService:
    return get_container().clasificacion_issn()


def get_proyecto_curricular_service() -> ProyectoCurricularService:
    return get_container().proyectos_curriculares()


def get_investigador_service() -> InvestigadorService:
    return get_container().investigadores()


def get_estudiante_service() -> EstudianteService:
    return get_container().estudiantes()


def get_semillero_service() -> SemilleroService:
    return get_container().semilleros()


def get_novedad_service() -> NovedadService:
    return get_container().novedades()


def get_grupo_service() -> GrupoService:
    return get_container().grupos()


def get_proyecto_investigacion_service() -> ProyectoInvestigacionService:
    return get_container().proyectos_investigacion()


def get_alerta_service() -> AlertaService:
    return get_container().alertas()


def get_productividad_service() -> ProductividadService:
    return get_container().productividad()


def get_estadisticas_proyectos_service() -> EstadisticasProyectosService:
    return get_container().estadisticas_proyectos()


def get_cuadro_maestro_service() -> CuadroMaestroService:
    return get_container().cuadro_maestro()


def get_catalogo_productos_service() -> CatalogoProductosService:
    return get_container().catalogo_productos()


def get_catalogo_novedades_service() -> CatalogoNovedadesService:
    return get_container().catalogo_novedades()


def get_actualizacion_productos_service() -> ActualizacionProductosService:
    return get_container().actualizacion_productos()


def get_revistas_service() -> RevistasService:
    return get_container().revistas()


def get_verificacion_service() -> VerificacionService:
    return get_container().verificaciones()


def get_auth_service() -> AuthService:
    return get_container().auth()


def get_msal_cache() -> KeyringMsalCache:
    return get_container().msal_cache()


def get_configuracion_service() -> ConfiguracionService:
    return get_container().configuracion()


container = get_container()
