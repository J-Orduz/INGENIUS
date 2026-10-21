import React, { useCallback, useEffect, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import { obtenerAlertas, verificarAlertas } from '../services/api';
import type { Alerta, ResultadoVerificacion } from '../services/api';
import '../styles/CampanaAlertas.css';

interface CampanaAlertasProps {
  onPageChange: (page: string, id?: number | string) => void;
}

interface PosicionPanel {
  top: number;
  right: number;
}

const LIMITE_DIAS = 30;

/** Días restantes respecto a hoy (negativo = vencida). */
const diasRestantes = (fecha: string): number => {
  const hoy = new Date();
  hoy.setHours(0, 0, 0, 0);
  const objetivo = new Date(`${fecha.slice(0, 10)}T00:00:00`);
  if (Number.isNaN(objetivo.getTime())) return 0;
  return Math.round((objetivo.getTime() - hoy.getTime()) / 86400000);
};

/** Fecha legible en es-CO (acepta 'AAAA-MM-DD' o timestamp). */
const formatearFecha = (valor?: string | null): string => {
  if (!valor) return '';
  const fecha = new Date(valor.replace(' ', 'T'));
  if (Number.isNaN(fecha.getTime())) return valor;
  return fecha.toLocaleDateString('es-CO', { day: '2-digit', month: 'short', year: 'numeric' });
};

/** Icono según estado + tipo (mockup aprobado). */
const iconoAlerta = (alerta: Alerta): string => {
  if (alerta.estado === 'PENDIENTE') {
    return alerta.tipo_alerta === 'FINALIZACION_PROYECTO' ? '⏱' : '📄';
  }
  return alerta.tipo_alerta === 'FINALIZACION_PROYECTO' ? '✉' : '📄';
};

const CampanaAlertas: React.FC<CampanaAlertasProps> = ({ onPageChange }) => {
  const [pendientes, setPendientes] = useState<Alerta[]>([]);
  const [enviadas, setEnviadas] = useState<Alerta[]>([]);
  const [abierto, setAbierto] = useState(false);
  const [cargando, setCargando] = useState(true);
  const [verificando, setVerificando] = useState(false);
  const [resultado, setResultado] = useState<ResultadoVerificacion | null>(null);
  const [errorVerificacion, setErrorVerificacion] = useState<string | null>(null);
  const [errorApi, setErrorApi] = useState(false);
  const [posicion, setPosicion] = useState<PosicionPanel>({ top: 0, right: 0 });

  const raizRef = useRef<HTMLDivElement>(null);
  const panelRef = useRef<HTMLDivElement>(null);

  const cargarListas = useCallback(async (silencioso = false) => {
    if (!silencioso) setCargando(true);
    try {
      const [pendientesRes, enviadasRes] = await Promise.all([
        obtenerAlertas({ estado: 'PENDIENTE', dias: LIMITE_DIAS }),
        obtenerAlertas({ estado: 'ENVIADA', enviadas_dias: LIMITE_DIAS, limite: 50 }),
      ]);
      setPendientes(pendientesRes.data ?? []);
      setEnviadas(enviadasRes.data ?? []);
      setErrorApi(false);
    } catch (error) {
      console.error('Error cargando alertas:', error);
      setErrorApi(true);
      setPendientes([]);
      setEnviadas([]);
    } finally {
      if (!silencioso) setCargando(false);
    }
  }, []);

  // Carga inicial (al montar la navbar)
  useEffect(() => {
    cargarListas();
  }, [cargarListas]);

  // Clic fuera / Escape / scroll / resize cierran el panel
  useEffect(() => {
    if (!abierto) return;

    const fueraDeLaCampana = (evento: MouseEvent) => {
      const destino = evento.target as Node;
      if (raizRef.current?.contains(destino)) return;
      if (panelRef.current?.contains(destino)) return;
      setAbierto(false);
    };
    const alPresionarTecla = (evento: KeyboardEvent) => {
      if (evento.key === 'Escape') setAbierto(false);
    };
    // Solo el scroll de la ventana cierra (el del panel no burbujea a window)
    const alDesplazar = () => setAbierto(false);

    document.addEventListener('mousedown', fueraDeLaCampana);
    document.addEventListener('keydown', alPresionarTecla);
    window.addEventListener('scroll', alDesplazar);
    window.addEventListener('resize', alDesplazar);
    return () => {
      document.removeEventListener('mousedown', fueraDeLaCampana);
      document.removeEventListener('keydown', alPresionarTecla);
      window.removeEventListener('scroll', alDesplazar);
      window.removeEventListener('resize', alDesplazar);
    };
  }, [abierto]);

  const alternarPanel = () => {
    if (!abierto) {
      // Posicionar el panel (fixed, anclado al botón) y refrescar datos
      const rect = raizRef.current?.getBoundingClientRect();
      if (rect) {
        setPosicion({
          top: rect.bottom + 8,
          right: Math.max(12, window.innerWidth - rect.right),
        });
      }
      setResultado(null);
      setErrorVerificacion(null);
      cargarListas(true);
    }
    setAbierto(!abierto);
  };

  const manejarVerificar = async () => {
    setVerificando(true);
    setResultado(null);
    setErrorVerificacion(null);
    try {
      const response = await verificarAlertas(LIMITE_DIAS);
      if (response.status === 'success' && response.data) {
        setResultado(response.data);
      } else {
        setErrorVerificacion('No se pudo verificar las alertas.');
      }
    } catch (error) {
      setErrorVerificacion(error instanceof Error ? error.message : 'Error al verificar las alertas.');
    } finally {
      setVerificando(false);
      cargarListas(true);
    }
  };

  const irAlProyecto = (alerta: Alerta) => {
    setAbierto(false);
    if (alerta.proyecto_investigacion_id) {
      onPageChange('proyecto-investigacion-detalle', alerta.proyecto_investigacion_id);
    }
  };

  const totalPendientes = pendientes.length;
  const contadorBadge = totalPendientes > 99 ? '99+' : String(totalPendientes);

  const renderFechaPendiente = (alerta: Alerta) => {
    const dias = diasRestantes(alerta.fecha_programada);
    const fecha = formatearFecha(alerta.fecha_programada);
    if (dias < 0) {
      return (
        <span className="vencida">Vencida hace {Math.abs(dias)} día(s) · {fecha}</span>
      );
    }
    if (dias === 0) {
      return <span className="por-vencer">Vence hoy · {fecha}</span>;
    }
    return (
      <span>Vence: {fecha} · <span className="por-vencer">en {dias} día(s)</span></span>
    );
  };

  const renderFechaEnviada = (alerta: Alerta) => {
    const fecha = formatearFecha(alerta.fecha_programada);
    const envio = formatearFecha(alerta.actualizado_at);
    return (
      <span>
        Vence: {fecha}{envio ? ` · Enviada: ${envio}` : ''}
      </span>
    );
  };

  const renderItem = (alerta: Alerta) => (
    <div
      key={alerta.id_alerta}
      className="campana-item"
      onClick={() => irAlProyecto(alerta)}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') irAlProyecto(alerta);
      }}
      title={alerta.proyecto_investigacion_id ? 'Ver proyecto' : alerta.nombre_alerta}
    >
      <span className="campana-item-icono">{iconoAlerta(alerta)}</span>
      <div className="campana-item-cuerpo">
        <div className="campana-item-nombre">
          <span>{alerta.nombre_alerta}</span>
          <span className={`campana-pill ${alerta.tipo_alerta === 'FINALIZACION_PROYECTO' ? 'finalizacion' : 'informe'}`}>
            {alerta.tipo_alerta === 'FINALIZACION_PROYECTO' ? 'Finalización' : 'Informe'}
          </span>
        </div>
        <div className="campana-item-proyecto">{alerta.nombre_proyecto || 'Proyecto sin nombre'}</div>
        <div className="campana-item-fecha">
          {alerta.estado === 'PENDIENTE' ? renderFechaPendiente(alerta) : renderFechaEnviada(alerta)}
        </div>
      </div>
    </div>
  );

  return (
    <div className="campana-contenedor" ref={raizRef}>
      <button
        type="button"
        className={`campana-boton ${abierto ? 'abierta' : ''}`}
        onClick={alternarPanel}
        title="Notificaciones"
        aria-label="Notificaciones de alertas"
        aria-expanded={abierto}
      >
        <svg
          className="campana-icono"
          xmlns="http://www.w3.org/2000/svg"
          viewBox="0 0 24 24"
          width="22"
          height="22"
          fill="currentColor"
          aria-hidden="true"
        >
          <path d="M12 22a2.5 2.5 0 0 0 2.45-2h-4.9A2.5 2.5 0 0 0 12 22Zm8-6v-1l-2-2v-4a6 6 0 0 0-5-5.91V2a1 1 0 1 0-2 0v1.09A6 6 0 0 0 6 9v4l-2 2v1a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1Z" />
        </svg>
        {totalPendientes > 0 && <span className="campana-badge">{contadorBadge}</span>}
      </button>

      {abierto &&
        createPortal(
          <div
            className="campana-panel"
            ref={panelRef}
            style={{ top: posicion.top, right: posicion.right }}
            onClick={(e) => e.stopPropagation()}
          >
            <div className="campana-header">
              <span>🔔</span>
              <span>Notificaciones</span>
              <span className="campana-header-total">
                {cargando ? 'cargando…' : `${totalPendientes} por vencer · ${enviadas.length} enviadas`}
              </span>
            </div>

            <div className="campana-cuerpo">
              {cargando ? (
                <div className="campana-cargando">
                  <div className="campana-spinner" />
                  <span>Cargando alertas…</span>
                </div>
              ) : errorApi ? (
                <div className="campana-error">
                  No se pudieron cargar las alertas. Verifique la conexión con el servidor.
                </div>
              ) : (
                <>
                  <div className="campana-seccion-titulo">
                    <span>⏱</span> Pendientes por vencer ({pendientes.length})
                  </div>
                  {pendientes.length > 0 ? (
                    pendientes.map(renderItem)
                  ) : (
                    <div className="campana-vacio">Sin alertas por vencer</div>
                  )}

                  <div className="campana-seccion-titulo">
                    <span>✉</span> Enviadas último mes ({enviadas.length})
                  </div>
                  {enviadas.length > 0 ? (
                    enviadas.map(renderItem)
                  ) : (
                    <div className="campana-vacio">Sin envíos en el último mes</div>
                  )}
                </>
              )}
            </div>

            <div className="campana-footer">
              <button
                type="button"
                className="campana-verificar-btn"
                onClick={manejarVerificar}
                disabled={verificando}
              >
                {verificando ? (
                  <>
                    <span className="campana-spinner" />
                    Verificando…
                  </>
                ) : (
                  <> Verificar alertas pendientes</>
                )}
              </button>

              {resultado && (
                <div className={`campana-resultado ${resultado.fallidas > 0 ? 'con-fallas' : 'ok'}`}>
                  {resultado.fallidas > 0
                    ? `✓ ${resultado.enviadas} enviada(s) · ✗ ${resultado.fallidas} fallida(s)`
                    : `✓ ${resultado.enviadas} alerta(s) enviada(s)`}
                  {resultado.fallidas > 0 && (
                    <span className="campana-resultado-detalle">
                      {resultado.detalles
                        .filter((detalle) => !detalle.enviada && detalle.error)
                        .slice(0, 2)
                        .map((detalle) => detalle.error)
                        .join(' · ')}
                    </span>
                  )}
                </div>
              )}

              {errorVerificacion && (
                <div className="campana-resultado con-fallas">
                  ✗ {errorVerificacion}
                </div>
              )}
            </div>
          </div>,
          document.body
        )}
    </div>
  );
};

export default CampanaAlertas;
