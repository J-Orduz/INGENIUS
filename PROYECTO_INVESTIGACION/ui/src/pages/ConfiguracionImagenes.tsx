// Imágenes de la aplicación (general/icono)

import { useCallback, useEffect, useRef, useState } from 'react';
import { apiListarImagenes, apiSubirImagen, urlImagen } from '../services/apiConfig';
import type { ImagenApp } from '../services/apiConfig';
import '../styles/Configuracion.css';

interface Props {
  categoria: 'general' | 'icono';
  /** Vuelve al dashboard de Configuración. */
  onVolver: () => void;
}

const TEXTOS: Record<Props['categoria'], { titulo: string; descripcion: string }> = {
  general: {
    titulo: 'Imágenes generales',
    descripcion:
      'Fondo y logos de la aplicación (fondo.png, logo_ud.png, logo_UIFI.png, ' +
      'LogoUIFIPagWeb.png, SICIUD.png, SIGUD.png). Se guardan con el mismo nombre.',
  },
  icono: {
    titulo: 'Íconos de Interfaz de Usuario',
    descripcion:
      'Íconos usados en tarjetas, tablas y gráficos de la aplicación. Se guardan ' +
      'con el mismo nombre para no romper las referencias del código.',
  },
};

const MAX_BYTES = 5 * 1024 * 1024;

const ConfiguracionImagenes: React.FC<Props> = ({ categoria, onVolver }) => {
  const [imagenes, setImagenes] = useState<ImagenApp[]>([]);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState('');

  const [busqueda, setBusqueda] = useState('');

  // Etapa por imagen: vista previa elegida, aún NO guardada.
  const [pendiente, setPendiente] = useState<
    Record<string, { archivo: File; previewUrl: string }>
  >({});
  const [subiendo, setSubiendo] = useState<string | null>(null);
  const [mensaje, setMensaje] = useState('');
  const [errorAccion, setErrorAccion] = useState('');

  // Versión por imagen para refrescar el <img> tras guardar (mismo nombre).
  const [versiones, setVersiones] = useState<Record<string, number>>({});

  const selectoresRef = useRef<Record<string, HTMLInputElement | null>>({});

  const cargar = useCallback(async () => {
    setCargando(true);
    setError('');
    try {
      setImagenes(await apiListarImagenes(categoria));
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudieron cargar las imágenes');
    } finally {
      setCargando(false);
    }
  }, [categoria]);

  useEffect(() => {
    void cargar();
    // Limpia las vistas previas en etapa al cambiar de categoría.
    return () => {
      setPendiente((prev) => {
        Object.values(prev).forEach((p) => URL.revokeObjectURL(p.previewUrl));
        return {};
      });
    };
  }, [cargar]);

  // Búsqueda en tiempo real por nombre (coincidencia parcial, sin distinción
  // de mayúsculas/acentos).
  const normalizar = (texto: string) =>
    texto
      .toLowerCase()
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '');
  const termino = normalizar(busqueda.trim());
  const filtradas = termino
    ? imagenes.filter(
        (img) => normalizar(img.nombre).includes(termino) || normalizar(img.descripcion).includes(termino)
      )
    : imagenes;

  // Elegir archivo → solo previsualiza (no guarda).
  const elegirArchivo = (imagen: ImagenApp, evento: React.ChangeEvent<HTMLInputElement>) => {
    const archivo = evento.target.files?.[0];
    evento.target.value = '';
    if (!archivo) return;

    setErrorAccion('');
    setMensaje('');
    if (!archivo.type.startsWith('image/')) {
      setErrorAccion(`«${archivo.name}» no es una imagen.`);
      return;
    }
    if (archivo.size > MAX_BYTES) {
      setErrorAccion('La imagen supera el máximo de 5 MB.');
      return;
    }

    setPendiente((prev) => {
      const anterior = prev[imagen.nombre];
      if (anterior) URL.revokeObjectURL(anterior.previewUrl);
      return {
        ...prev,
        [imagen.nombre]: { archivo, previewUrl: URL.createObjectURL(archivo) },
      };
    });
  };

  const cancelar = (nombre: string) => {
    setPendiente((prev) => {
      const anterior = prev[nombre];
      if (anterior) URL.revokeObjectURL(anterior.previewUrl);
      const copia = { ...prev };
      delete copia[nombre];
      return copia;
    });
    setErrorAccion('');
  };

  // Guardar explícito: reemplaza el archivo en el backend.
  const guardar = async (imagen: ImagenApp) => {
    const etapa = pendiente[imagen.nombre];
    if (!etapa) return;

    setSubiendo(imagen.nombre);
    setErrorAccion('');
    setMensaje('');
    try {
      const actualizada = await apiSubirImagen(imagen.nombre, etapa.archivo);
      URL.revokeObjectURL(etapa.previewUrl);
      setPendiente((prev) => {
        const copia = { ...prev };
        delete copia[imagen.nombre];
        return copia;
      });
      setImagenes((lista) =>
        lista.map((img) => (img.nombre === imagen.nombre ? { ...img, ...actualizada } : img))
      );
      setVersiones((prev) => ({ ...prev, [imagen.nombre]: Date.now() }));
      // El navegador reutiliza en memoria las imágenes ya cargadas en la
      // sesión (Header, fondos, íconos de páginas visitadas), así que el
      // archivo nuevo solo se refleja al reiniciar la app / recargar.
      setMensaje(
        `«${imagen.nombre}» guardada correctamente. Los cambios aparecerán después de reiniciar la app.`
      );
    } catch (e) {
      setErrorAccion(e instanceof Error ? e.message : 'No se pudo guardar la imagen');
    } finally {
      setSubiendo(null);
    }
  };

  return (
    <div className="cfg-pantalla">
      <div className="cfg-tarjeta cfg-tarjeta-ancho">
        <button className="cfg-volver" onClick={onVolver}>
          ← Volver a Configuración
        </button>
        <h1 className="cfg-titulo">{TEXTOS[categoria].titulo}</h1>
        <p className="cfg-descripcion">{TEXTOS[categoria].descripcion}</p>

        {/* Buscador en tiempo real */}
        <div className="cfg-buscador">
          <input
            type="search"
            placeholder="Buscar imagen por nombre…"
            value={busqueda}
            onChange={(e) => setBusqueda(e.target.value)}
            autoFocus
            aria-label="Buscar imagen"
          />
          {busqueda && (
            <button
              type="button"
              className="cfg-buscador-limpiar"
              onClick={() => setBusqueda('')}
              title="Limpiar búsqueda"
            >
              ✕
            </button>
          )}
        </div>

        {cargando && <p className="cfg-estado">Cargando imágenes…</p>}
        {error && <p className="cfg-mensaje error">{error}</p>}

        {!cargando && !error && (
          <>
            {mensaje && <p className="cfg-mensaje ok">{mensaje}</p>}
            {errorAccion && <p className="cfg-mensaje error">{errorAccion}</p>}

            {filtradas.length === 0 && (
              <p className="cfg-estado">
                Ninguna imagen coincide con «{busqueda}».
              </p>
            )}

            <div className="cfg-grid-imagenes">
              {filtradas.map((imagen) => {
                const etapa = pendiente[imagen.nombre];
                const guardando = subiendo === imagen.nombre;
                const preview = etapa
                  ? etapa.previewUrl
                  : urlImagen(imagen, versiones[imagen.nombre]);

                return (
                  <article key={imagen.nombre} className="cfg-imagen-card">
                    <div
                      className={`cfg-imagen-recuadro${etapa ? ' en-etapa' : ''}${
                        !imagen.existe && !etapa ? ' no-existe' : ''
                      }`}
                    >
                      {imagen.existe || etapa ? (
                        <img src={preview} alt={imagen.descripcion} />
                      ) : (
                        <span className="cfg-imagen-placeholder">Aún no existe</span>
                      )}
                      {etapa && <span className="cfg-imagen-etiqueta">Vista previa (sin guardar)</span>}
                    </div>

                    <div className="cfg-imagen-datos">
                      <strong className="cfg-imagen-nombre">{imagen.nombre}</strong>
                      <span className="cfg-imagen-desc">{imagen.descripcion}</span>
                      <span className="cfg-imagen-tamano">
                        {imagen.existe
                          ? `Actual: ${imagen.ancho} × ${imagen.alto} px`
                          : 'Aún no está en la aplicación'}
                        {' · '}
                        <strong>
                          Subir: {imagen.sugerido_ancho} × {imagen.sugerido_alto} px
                        </strong>
                      </span>
                    </div>

                    <div className="cfg-imagen-acciones">
                      <input
                        ref={(el) => {
                          selectoresRef.current[imagen.nombre] = el;
                        }}
                        type="file"
                        accept="image/*"
                        hidden
                        onChange={(e) => elegirArchivo(imagen, e)}
                      />
                      <button
                        type="button"
                        className="btn cfg-cambiar"
                        onClick={() => selectoresRef.current[imagen.nombre]?.click()}
                        disabled={guardando}
                      >
                        Cambiar
                      </button>
                      {etapa && (
                        <>
                          <button
                            type="button"
                            className="btn btn-primary"
                            onClick={() => void guardar(imagen)}
                            disabled={guardando}
                          >
                            {guardando ? 'Guardando…' : 'Guardar'}
                          </button>
                          <button
                            type="button"
                            className="btn"
                            onClick={() => cancelar(imagen.nombre)}
                            disabled={guardando}
                          >
                            Cancelar
                          </button>
                        </>
                      )}
                    </div>
                  </article>
                );
              })}
            </div>
          </>
        )}
      </div>
    </div>
  );
};

export default ConfiguracionImagenes;
