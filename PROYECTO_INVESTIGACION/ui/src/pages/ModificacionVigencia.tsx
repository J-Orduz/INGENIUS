import React, { useCallback, useEffect, useRef, useState } from 'react';
import {
  obtenerVerificacionesRevistas,
  sincronizarIndiceNacional,
  sincronizarRevistasHomologadas,
  type ApiResponse,
  type ResultadoSincronizacionRevistas,
  type ResumenVerificacionesRevistas,
  type VerificacionRevista,
} from '../services/api';
import '../styles/ModificacionVigencia.css';

type FuenteRevistas = 'nacionales' | 'homologadas';

interface ConfiguracionFuente {
  id: FuenteRevistas;
  claveRespuesta: keyof ResumenVerificacionesRevistas;
  titulo: string;
  resumen: string;
  formato: '.csv' | '.pdf';
  accept: string;
  urlFuente: string;
  textoFuente: string;
  explicacionFuente: string;
  subir: (archivo: File) => Promise<ApiResponse<ResultadoSincronizacionRevistas>>;
}

const URL_DATOS_ABIERTOS = 'https://www.datos.gov.co/Ciencia-Tecnolog-a-e-Innovaci-n/Revistas-Indexadas-ndice-Nacional-Publindex/mwmn-inyg/about_data';
const URL_PUBLINDEX_HISTORICO = 'https://scienti.minciencias.gov.co/publindex/#/revistasHomologadas/buscador';


const CONFIGURACIONES: ConfiguracionFuente[] = [
  {
    id: 'nacionales',
    claveRespuesta: 'revistas_nacionales',
    titulo: 'Actualizar Revistas Nacionales',
    resumen: 'Carga el CSV oficial del Índice Nacional y actualiza revistas, ISSN y clasificaciones por año.',
    formato: '.csv',
    accept: '.csv,text/csv',
    urlFuente: URL_DATOS_ABIERTOS,
    textoFuente: 'Abrir la fuente oficial en Datos Abiertos Colombia',
    explicacionFuente: 'Descargue el archivo .csv del Índice Nacional de Revistas en Datos Abiertos Colombia y súbalo aquí. El sistema registrará automáticamente el nombre de esa copia.',
    subir: sincronizarIndiceNacional,
  },
  {
    id: 'homologadas',
    claveRespuesta: 'revistas_homologadas',
    titulo: 'Actualizar Revistas Homologadas',
    resumen: 'Carga el PDF oficial de revistas homologadas y actualiza revistas, ISSN y periodos de vigencia.',
    formato: '.pdf',
    accept: '.pdf,application/pdf',
    urlFuente: URL_PUBLINDEX_HISTORICO,
    textoFuente: 'Abrir el histórico de revistas en Publindex',
    explicacionFuente: 'Descargue el archivo PDF del listado oficial de revistas homologadas en el histórico de Publindex y súbalo aquí. El sistema registrará automáticamente el nombre de esa copia.',
    subir: sincronizarRevistasHomologadas,
  },
];

interface ModificacionVigenciaProps {
  onNavigate: (page: string) => void;
}

function formatearFecha(valor: string | null | undefined): string {
  if (!valor) return 'Fecha no disponible';
  const coincidencia = /^(\d{4})-(\d{2})-(\d{2})/.exec(valor);
  if (coincidencia) {
    const fecha = new Date(Number(coincidencia[1]), Number(coincidencia[2]) - 1, Number(coincidencia[3]));
    if (!Number.isNaN(fecha.getTime())) {
      return fecha.toLocaleDateString('es-CO', { day: 'numeric', month: 'long', year: 'numeric' });
    }
  }
  const fecha = new Date(valor);
  return Number.isNaN(fecha.getTime()) ? valor : fecha.toLocaleDateString('es-CO');
}

function esVerificacion(valor: unknown): valor is VerificacionRevista {
  return (
    typeof valor === 'object' &&
    valor !== null &&
    'nombre_archivo' in valor &&
    typeof (valor as { nombre_archivo?: unknown }).nombre_archivo === 'string'
  );
}

function comoTexto(valor: unknown): string {
  if (typeof valor === 'string') return valor;
  if (typeof valor === 'number' || typeof valor === 'boolean') return String(valor);
  if (valor === null || valor === undefined) return 'No disponible';
  if (Array.isArray(valor)) return valor.map(comoTexto).join(', ');
  return JSON.stringify(valor);
}

const ModificacionVigencia: React.FC<ModificacionVigenciaProps> = ({ onNavigate }) => {
  const [fuenteActiva, setFuenteActiva] = useState<FuenteRevistas>('nacionales');
  const [versiones, setVersiones] = useState<ResumenVerificacionesRevistas | null>(null);
  const [cargandoVersiones, setCargandoVersiones] = useState(true);
  const [errorVersiones, setErrorVersiones] = useState<string | null>(null);
  const [archivos, setArchivos] = useState<Record<FuenteRevistas, File | null>>({
    nacionales: null,
    homologadas: null,
  });
  const [subiendo, setSubiendo] = useState<Record<FuenteRevistas, boolean>>({
    nacionales: false,
    homologadas: false,
  });
  const [errores, setErrores] = useState<Record<FuenteRevistas, string | null>>({
    nacionales: null,
    homologadas: null,
  });
  const [resultados, setResultados] = useState<Record<FuenteRevistas, ResultadoSincronizacionRevistas | null>>({
    nacionales: null,
    homologadas: null,
  });
  const entradasArchivo = useRef<Record<FuenteRevistas, HTMLInputElement | null>>({
    nacionales: null,
    homologadas: null,
  });
  const montado = useRef(true);

  const cargarVersiones = useCallback(async () => {
    setCargandoVersiones(true);
    try {
      const respuesta = await obtenerVerificacionesRevistas();
      if (montado.current) {
        setVersiones(respuesta.data);
        setErrorVersiones(null);
      }
    } catch (error) {
      if (montado.current) {
        setErrorVersiones(error instanceof Error ? error.message : 'No se pudieron consultar las últimas versiones cargadas.');
      }
    } finally {
      if (montado.current) setCargandoVersiones(false);
    }
  }, []);

  useEffect(() => {
    montado.current = true;
    void cargarVersiones();
    return () => {
      montado.current = false;
    };
  }, [cargarVersiones]);

  const manejarArchivo = (configuracion: ConfiguracionFuente, lista: FileList | null) => {
    const archivo = lista?.[0] ?? null;
    if (!archivo) return;
    if (!archivo.name.toLowerCase().endsWith(configuracion.formato)) {
      setErrores((anterior) => ({ ...anterior, [configuracion.id]: `Seleccione un archivo con formato ${configuracion.formato}.` }));
      setArchivos((anterior) => ({ ...anterior, [configuracion.id]: null }));
      const entradaArchivo = entradasArchivo.current[configuracion.id];
      if (entradaArchivo) entradaArchivo.value = '';
      return;
    }
    setErrores((anterior) => ({ ...anterior, [configuracion.id]: null }));
    setArchivos((anterior) => ({ ...anterior, [configuracion.id]: archivo }));
  };

  const subirArchivo = async (configuracion: ConfiguracionFuente) => {
    const archivo = archivos[configuracion.id];
    if (!archivo || subiendo[configuracion.id]) {
      if (!archivo) {
        setErrores((anterior) => ({ ...anterior, [configuracion.id]: `Seleccione primero el archivo ${configuracion.formato} que desea cargar.` }));
      }
      return;
    }

    setSubiendo((anterior) => ({ ...anterior, [configuracion.id]: true }));
    setErrores((anterior) => ({ ...anterior, [configuracion.id]: null }));
    setResultados((anterior) => ({ ...anterior, [configuracion.id]: null }));
    try {
      const respuesta = await configuracion.subir(archivo);
      if (!montado.current) return;
      setResultados((anterior) => ({ ...anterior, [configuracion.id]: respuesta.data }));
      setArchivos((anterior) => ({ ...anterior, [configuracion.id]: null }));
      const entradaArchivo = entradasArchivo.current[configuracion.id];
      if (entradaArchivo) entradaArchivo.value = '';
      try {
        await cargarVersiones();
      } catch {
        if (montado.current) {
          setErrorVersiones('La actualización terminó, pero no se pudo refrescar la última versión registrada.');
        }
      }
    } catch (error) {
      if (!montado.current) return;
      setErrores((anterior) => ({
        ...anterior,
        [configuracion.id]: error instanceof Error ? error.message : 'No se pudo completar la actualización.',
      }));
    } finally {
      if (montado.current) setSubiendo((anterior) => ({ ...anterior, [configuracion.id]: false }));
    }
  };

  const obtenerMetricas = (configuracion: ConfiguracionFuente, resultado: ResultadoSincronizacionRevistas): Array<[string, number]> => {
    if (configuracion.id === 'nacionales') {
      return [
        ['Revistas insertadas', resultado.revistas_insertadas],
        ['Revistas actualizadas', resultado.revistas_actualizadas],
        ['ISSN registrados', resultado.issn_insertados + resultado.issn_actualizados],
        ['Años publicados', resultado.publicacion_insertadas],
      ];
    }
    return [
      ['Revistas insertadas', resultado.revistas_insertadas],
      ['Revistas actualizadas', resultado.revistas_actualizadas],
      ['ISSN registrados', resultado.issn_insertados + resultado.issn_actualizados],
      ['Vigencias registradas', resultado.vigencia_insertadas + resultado.vigencia_actualizadas],
    ];
  };

  const configuracionActiva = CONFIGURACIONES.find((configuracion) => configuracion.id === fuenteActiva) ?? CONFIGURACIONES[0];
  const resultadoActivo = resultados[configuracionActiva.id];

  return (
    <div className="modvig-container">
      <div className="container">
        <div className="modvig-header">
          <button type="button" onClick={() => onNavigate('actualiza')} className="modvig-back">
            ← Volver a Actualización
          </button>
          <h1>Modificación de Vigencia de Revistas</h1>
        </div>

        <div className="modvig-intro">
          <p>
            Este apartado es para actualizar y modificar las revistas almacenadas nacionales u homologadas.
            Seleccione el tipo de revista, descargue el archivo oficial correspondiente, súbalo y revise la última copia
            registrada en Ingenius antes de decidir si debe volver a cargarlo.
          </p>
        </div>

        <div className="modvig-selector" role="tablist" aria-label="Tipos de revistas">
          {CONFIGURACIONES.map((configuracion) => {
            const version = versiones?.[configuracion.claveRespuesta] ?? null;
            const activa = configuracion.id === fuenteActiva;
            return (
              <button
                key={configuracion.id}
                type="button"
                role="tab"
                id={`tab-${configuracion.id}`}
                aria-selected={activa}
                aria-controls={`panel-${configuracion.id}`}
                className={`modvig-opcion${activa ? ' modvig-opcion-activa' : ''}`}
                onClick={() => setFuenteActiva(configuracion.id)}
              >
                <h2>{configuracion.titulo}</h2>
                <p>{configuracion.resumen}</p>
                <span className="modvig-ultima-mini">
                  <strong>Última copia en Ingenius: </strong>
                  {cargandoVersiones && !versiones ? 'Consultando…' : version ? version.nombre_archivo : 'Aún no registrada'}
                </span>
              </button>
            );
          })}
        </div>

        <section
          key={configuracionActiva.id}
          role="tabpanel"
          id={`panel-${configuracionActiva.id}`}
          aria-labelledby={`tab-${configuracionActiva.id}`}
          className="modvig-panel"
        >
          <h2>{configuracionActiva.titulo}</h2>
          <p className="modvig-fuente">
            {configuracionActiva.explicacionFuente}{' '}
            <a href={configuracionActiva.urlFuente} target="_blank" rel="noreferrer">
              {configuracionActiva.textoFuente}
            </a>
            .
          </p>

          <div className="modvig-ultima" aria-live="polite">
            <strong>Última copia cargada en Ingenius: </strong>
            {cargandoVersiones && !versiones ? (
              'Consultando…'
            ) : (
              <>
                {versiones?.[configuracionActiva.claveRespuesta]?.nombre_archivo ?? 'Aún no registrada'}
                {versiones?.[configuracionActiva.claveRespuesta]?.fecha_verificacion
                  ? ` · ${formatearFecha(versiones?.[configuracionActiva.claveRespuesta]?.fecha_verificacion)}`
                  : ''}
              </>
            )}
          </div>
          {errorVersiones && (
            <p className="modvig-error">
              {errorVersiones}{' '}
              <button type="button" className="modvig-boton" onClick={() => void cargarVersiones()}>
                Reintentar consulta
              </button>
            </p>
          )}

          <div className="modvig-archivo">
            <label htmlFor={`archivo-${configuracionActiva.id}`}>
              Seleccione el archivo {configuracionActiva.formato} descargado de la fuente oficial
            </label>
            <input
              id={`archivo-${configuracionActiva.id}`}
              type="file"
              accept={configuracionActiva.accept}
              ref={(elemento) => {
                entradasArchivo.current[configuracionActiva.id] = elemento;
              }}
              onChange={(evento) => manejarArchivo(configuracionActiva, evento.target.files)}
              disabled={subiendo[configuracionActiva.id]}
            />
            <p className="modvig-archivo-seleccionado">
              Archivo seleccionado: {archivos[configuracionActiva.id]?.name ?? 'Ninguno'}
            </p>
          </div>

          <button
            type="button"
            className="modvig-boton"
            disabled={!archivos[configuracionActiva.id] || subiendo[configuracionActiva.id]}
            onClick={() => void subirArchivo(configuracionActiva)}
          >
            {subiendo[configuracionActiva.id] ? 'Actualizando…' : configuracionActiva.titulo}
          </button>

          {subiendo[configuracionActiva.id] && (
            <div className="modvig-cargando" aria-live="polite">
              <div className="modvig-spinner" />
              <p>Procesando el archivo. Los listados extensos pueden tardar varios minutos.</p>
            </div>
          )}

          {errores[configuracionActiva.id] && (
            <p className="modvig-error" role="alert">{errores[configuracionActiva.id]}</p>
          )}

          {resultadoActivo && (
            <div className="modvig-exito" aria-live="polite">
              <p><strong>Actualización completada.</strong></p>
              <div className="modvig-metricas">
                {obtenerMetricas(configuracionActiva, resultadoActivo).map(([etiqueta, valor]) => (
                  <div key={etiqueta} className="modvig-metrica">
                    <strong>{valor}</strong>
                    <span>{etiqueta}</span>
                  </div>
                ))}
              </div>

              {resultadoActivo.verificacion ? (
                esVerificacion(resultadoActivo.verificacion) ? (
                  <p>
                    <strong>Copia registrada:</strong> {resultadoActivo.verificacion.nombre_archivo}
                    {resultadoActivo.verificacion.fecha_verificacion
                      ? ` · ${formatearFecha(resultadoActivo.verificacion.fecha_verificacion)}`
                      : ''}
                  </p>
                ) : (
                  <p className="modvig-aviso">
                    La actualización terminó, pero la copia no quedó registrada automáticamente.
                    {resultadoActivo.verificacion.error ? ` Detalle: ${resultadoActivo.verificacion.error}` : ''}
                  </p>
                )
              ) : (
                <p className="modvig-aviso">La actualización terminó sin información de registro automático.</p>
              )}

              {resultadoActivo.parseo && (
                <>
                  <p>
                    <strong>Control del archivo:</strong> {resultadoActivo.parseo.filas_validas} filas válidas de{' '}
                    {resultadoActivo.parseo.filas_leidas} leídas; {resultadoActivo.parseo.filas_invalidas} descartadas.
                  </p>
                  {Object.entries(resultadoActivo.parseo.motivo_invalidas).length > 0 && (
                    <ul className="modvig-lista">
                      {Object.entries(resultadoActivo.parseo.motivo_invalidas).map(([motivo, total]) => (
                        <li key={motivo}>{motivo}: {total}</li>
                      ))}
                    </ul>
                  )}
                </>
              )}

              {resultadoActivo.conflictos_issn.length > 0 && (
                <>
                  <p><strong>Conflictos de ISSN:</strong></p>
                  <ul className="modvig-lista">
                    {resultadoActivo.conflictos_issn.map((conflicto, indice) => (
                      <li key={indice}>
                        ISSN {comoTexto((conflicto as Record<string, unknown>).issn)} ·{' '}
                        {comoTexto((conflicto as Record<string, unknown>).revista)} ·{' '}
                        {comoTexto((conflicto as Record<string, unknown>).motivo)}
                      </li>
                    ))}
                  </ul>
                </>
              )}
            </div>
          )}
        </section>
      </div>
    </div>
  );
};

export default ModificacionVigencia;
