// Paleta de Colores de la Aplicación (Admin)

import { useCallback, useEffect, useState } from 'react';
import {
  apiGuardarPaleta,
  apiObtenerPaleta,
  apiRestablecerPaleta,
  aplicarPaleta,
} from '../services/apiConfig';
import type { PaletaApp } from '../services/apiConfig';
import '../styles/Configuracion.css';

interface Props {
  /** Vuelve al dashboard de Configuración. */
  onVolver: () => void;
}

const ConfiguracionPaleta: React.FC<Props> = ({ onVolver }) => {
  const [paleta, setPaleta] = useState<PaletaApp | null>(null);
  const [borrador, setBorrador] = useState<Record<string, string>>({});
  const [cargando, setCargando] = useState(true);
  const [guardando, setGuardando] = useState(false);
  const [mensaje, setMensaje] = useState('');
  const [error, setError] = useState('');

  const cargar = useCallback(async () => {
    setCargando(true);
    setError('');
    try {
      const datos = await apiObtenerPaleta();
      setPaleta(datos);
      setBorrador({ ...datos.colores });
      aplicarPaleta(datos.colores);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo cargar la paleta');
    } finally {
      setCargando(false);
    }
  }, []);

  useEffect(() => {
    void cargar();
    // Al salir sin guardar se revierte a la paleta guardada/original.
    return () => {
      apiObtenerPaleta()
        .then((datos) => aplicarPaleta(datos.colores))
        .catch(() => undefined);
    };
  }, [cargar]);

  // Vista previa en vivo: cada cambio de color se refleja de inmediato.
  const cambiar = (variable: string, valor: string) => {
    setBorrador((prev) => ({ ...prev, [variable]: valor }));
    document.documentElement.style.setProperty(variable, valor);
    setMensaje('');
  };

  const hayCambios = paleta
    ? Object.entries(borrador).some(([v, valor]) => paleta.colores[v] !== valor)
    : false;

  const guardar = async () => {
    setGuardando(true);
    setMensaje('');
    setError('');
    try {
      const datos = await apiGuardarPaleta(borrador);
      setPaleta(datos);
      setBorrador({ ...datos.colores });
      aplicarPaleta(datos.colores);
      setMensaje('Paleta guardada correctamente. Se aplicará en toda la aplicación.');
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo guardar la paleta');
    } finally {
      setGuardando(false);
    }
  };

  const restablecer = async () => {
    setGuardando(true);
    setMensaje('');
    setError('');
    try {
      const datos = await apiRestablecerPaleta();
      setPaleta(datos);
      setBorrador({ ...datos.colores });
      aplicarPaleta(datos.colores);
      setMensaje('Paleta restablecida a la original.');
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo restablecer la paleta');
    } finally {
      setGuardando(false);
    }
  };

  return (
    <div className="cfg-pantalla">
      <div className="cfg-tarjeta cfg-tarjeta-ancho">
        <button className="cfg-volver" onClick={onVolver}>
          ← Volver a Configuración
        </button>
        <h1 className="cfg-titulo">Paleta de Colores de la Aplicación</h1>
        <p className="cfg-descripcion">
          Revisa y cambia los colores generales de la aplicación. Los cambios tienen vista
          previa inmediato; se guardan recién al pulsar «Guardar paleta».
          {paleta?.personalizada && (
            <strong> Actualmente usas una paleta personalizada.</strong>
          )}
        </p>

        {cargando && <p className="cfg-estado">Cargando paleta…</p>}
        {error && <p className="cfg-mensaje error">{error}</p>}

        {!cargando && paleta && (
          <div className="cfg-paleta">
            {paleta.grupos.map((grupo) => (
              <section key={grupo.grupo} className="cfg-paleta-grupo">
                <h2>{grupo.grupo}</h2>
                <ul>
                  {grupo.colores.map((color) => {
                    const esOriginal = borrador[color.variable] === color.original;
                    return (
                      <li key={color.variable} className="cfg-color-fila">
                        <span
                          className="cfg-color-muestra"
                          style={{ background: borrador[color.variable] }}
                          aria-hidden="true"
                        />
                        <span className="cfg-color-info">
                          <strong>{color.etiqueta}</strong>
                          <code>{color.variable}</code>
                        </span>
                        <input
                          type="color"
                          className="selector-color"
                          value={toHex(borrador[color.variable])}
                          onChange={(e) => cambiar(color.variable, e.target.value)}
                          aria-label={`Color de ${color.etiqueta}`}
                        />
                        <input
                          type="text"
                          className="cfg-color-hex"
                          value={borrador[color.variable]}
                          onChange={(e) => cambiar(color.variable, e.target.value)}
                          spellCheck={false}
                          aria-label={`Valor hex de ${color.etiqueta}`}
                        />
                        <span
                          className={`cfg-insignia ${esOriginal ? 'cfg-insignia-original' : 'cfg-insignia-cambiada'}`}
                          title={`Original: ${color.original}`}
                        >
                          {esOriginal ? 'Original' : 'Modificado'}
                        </span>
                      </li>
                    );
                  })}
                </ul>
              </section>
            ))}

            <div className="cfg-acciones">
              <button
                type="button"
                className="btn btn-primary"
                onClick={guardar}
                disabled={guardando || !hayCambios}
              >
                {guardando ? 'Guardando…' : 'Guardar paleta'}
              </button>
              <button
                type="button"
                className="btn cfg-restablecer"
                onClick={restablecer}
                disabled={guardando || !paleta.personalizada}
                title={
                  paleta.personalizada
                    ? 'Vuelve a los colores originales de variables.css'
                    : 'La aplicación ya usa la paleta original'
                }
              >
                Restablecer a la original
              </button>
            </div>

            {mensaje && <p className="cfg-mensaje ok">{mensaje}</p>}
          </div>
        )}
      </div>
    </div>
  );
};

/** Convierte #rgb/#rrggbb a #rrggbb para input[type=color]. */
function toHex(valor: string): string {
  const v = (valor || '').trim();
  if (/^#[0-9a-fA-F]{6}$/.test(v)) return v.toLowerCase();
  if (/^#[0-9a-fA-F]{3}$/.test(v)) {
    const [r, g, b] = v.slice(1).toLowerCase();
    return `#${r}${r}${g}${g}${b}${b}`;
  }
  return '#ffffff';
}

export default ConfiguracionPaleta;
