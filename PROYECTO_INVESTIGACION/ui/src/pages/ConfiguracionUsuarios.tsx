// Gestión de usuarios (solo SuperAdmin)

import { useCallback, useEffect, useRef, useState } from 'react';
import { useAuth } from '../auth/AuthContext';
import { AVATAR_POR_DEFECTO } from '../auth/tipos';
import {
  apiActualizarRol,
  apiCambiarPassword,
  apiEliminarUsuario,
  apiListarUsuarios,
  apiSubirFoto,
  urlFotoUsuario,
} from '../services/apiUsuarios';
import type { UsuarioAdmin } from '../services/apiUsuarios';
import type { Rol } from '../auth/tipos';
import '../styles/Configuracion.css';

const ETIQUETAS_ROL: Record<Rol, string> = {
  INVITADO: 'Invitado',
  ADMIN: 'Administrador',
  SUPERADMIN: 'Super Administrador',
};

const ETIQUETAS_ORIGEN: Record<string, string> = {
  LOCAL: 'Local',
  OAUTH: 'Microsoft',
};

interface Props {
  /** Vuelve al dashboard de Configuración. */
  onVolver: () => void;
}

const ConfiguracionUsuarios: React.FC<Props> = ({ onVolver }) => {
  const { sesion } = useAuth();
  const idSesion = sesion?.user.id;

  const [usuarios, setUsuarios] = useState<UsuarioAdmin[]>([]);
  const [cargando, setCargando] = useState(true);
  const [errorLista, setErrorLista] = useState('');

  const [seleccionado, setSeleccionado] = useState<UsuarioAdmin | null>(null);
  const [rolBorrador, setRolBorrador] = useState<Rol>('INVITADO');
  const [guardando, setGuardando] = useState(false);
  const [mensaje, setMensaje] = useState('');
  const [errorAccion, setErrorAccion] = useState('');

  // Foto
  const [subiendoFoto, setSubiendoFoto] = useState(false);
  const selectorFotoRef = useRef<HTMLInputElement>(null);

  // Modal de contraseña
  const [modalPassword, setModalPassword] = useState(false);
  const [nuevaPassword, setNuevaPassword] = useState('');
  const [confirmacion, setConfirmacion] = useState('');
  const [cambiandoPassword, setCambiandoPassword] = useState(false);
  const [errorPassword, setErrorPassword] = useState('');

  // El SuperAdmin confirma con SU contraseña: si entró con Microsoft no
  // tiene contraseña local y el paso se omite.
  const pideConfirmacion = sesion?.user.origen === 'LOCAL';

  const cargarUsuarios = useCallback(async () => {
    setCargando(true);
    setErrorLista('');
    try {
      const todos = await apiListarUsuarios();
      setUsuarios(todos.filter((u) => u.id !== idSesion));
    } catch (error) {
      setErrorLista(error instanceof Error ? error.message : 'No se pudieron cargar los usuarios');
    } finally {
      setCargando(false);
    }
  }, [idSesion]);

  useEffect(() => {
    void cargarUsuarios();
  }, [cargarUsuarios]);

  const abrirDetalle = (usuario: UsuarioAdmin) => {
    setSeleccionado(usuario);
    setRolBorrador(usuario.rol);
    setMensaje('');
    setErrorAccion('');
  };

  const volver = () => {
    setSeleccionado(null);
    setMensaje('');
    setErrorAccion('');
    void cargarUsuarios();
  };

  const refrescarSeleccionado = (actualizado: UsuarioAdmin) => {
    setSeleccionado(actualizado);
    setUsuarios((lista) => lista.map((u) => (u.id === actualizado.id ? actualizado : u)));
  };

  // Foto
  const subirFoto = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const archivo = event.target.files?.[0];
    event.target.value = ''; // permite volver a elegir el mismo archivo
    if (!archivo || !seleccionado) return;

    setSubiendoFoto(true);
    setErrorAccion('');
    try {
      const actualizado = await apiSubirFoto(seleccionado.id, archivo);
      refrescarSeleccionado(actualizado);
      setMensaje('Foto actualizada correctamente');
    } catch (error) {
      setErrorAccion(error instanceof Error ? error.message : 'No se pudo subir la foto');
    } finally {
      setSubiendoFoto(false);
    }
  };

  // Contraseña
  const abrirModalPassword = () => {
    setNuevaPassword('');
    setConfirmacion('');
    setErrorPassword('');
    setModalPassword(true);
  };

  const cerrarModalPassword = () => {
    if (cambiandoPassword) return;
    setModalPassword(false);
  };

  const guardarPassword = async () => {
    if (!seleccionado) return;
    if (!nuevaPassword) {
      setErrorPassword('Escribe la nueva contraseña');
      return;
    }
    if (pideConfirmacion && !confirmacion) {
      setErrorPassword('Escribe tu contraseña (SuperAdmin) para confirmar');
      return;
    }

    setCambiandoPassword(true);
    setErrorPassword('');
    try {
      await apiCambiarPassword(seleccionado.id, nuevaPassword, confirmacion);
      setModalPassword(false);
      setMensaje('Contraseña actualizada correctamente');
    } catch (error) {
      // Contraseña de confirmación incorrecta → 400 del backend: se muestra
      // el motivo y NO se cambia nada (el modal queda abierto).
      setErrorPassword(error instanceof Error ? error.message : 'No se pudo cambiar la contraseña');
    } finally {
      setCambiandoPassword(false);
    }
  };

  // Rol
  const guardarRol = async () => {
    if (!seleccionado) return;
    setGuardando(true);
    setMensaje('');
    setErrorAccion('');
    try {
      const respuesta = await apiActualizarRol(seleccionado.id, rolBorrador);
      refrescarSeleccionado(respuesta.data);
      setMensaje('Cambios guardados correctamente');
    } catch (error) {
      setErrorAccion(error instanceof Error ? error.message : 'No se pudieron guardar los cambios');
    } finally {
      setGuardando(false);
    }
  };

  // Borrar
  const eliminar = async () => {
    if (!seleccionado) return;
    const confirmar = window.confirm(
      `¿Eliminar al usuario "${seleccionado.username}"? Esta acción no se puede deshacer.`
    );
    if (!confirmar) return;

    setGuardando(true);
    setErrorAccion('');
    try {
      await apiEliminarUsuario(seleccionado.id);
      setSeleccionado(null);
      setMensaje('');
      await cargarUsuarios();
    } catch (error) {
      setErrorAccion(error instanceof Error ? error.message : 'No se pudo eliminar el usuario');
    } finally {
      setGuardando(false);
    }
  };

  // Vista
  if (!seleccionado) {
    return (
      <div className="cfg-pantalla">
        <div className="cfg-tarjeta">
          <button className="cfg-volver" onClick={onVolver}>
            ← Volver a Configuración
          </button>
          <h1 className="cfg-titulo">Gestión de Usuarios</h1>
          <p className="cfg-descripcion">
            Gestiona los usuarios del sistema: rol, contraseña, foto y eliminación.
          </p>

          {cargando && <p className="cfg-estado">Cargando usuarios…</p>}
          {errorLista && <p className="cfg-mensaje error">{errorLista}</p>}

          {!cargando && !errorLista && usuarios.length === 0 && (
            <p className="cfg-estado">No hay otros usuarios registrados.</p>
          )}

          <ul className="cfg-lista">
            {usuarios.map((usuario) => (
              <li key={usuario.id}>
                <button className="cfg-item" onClick={() => abrirDetalle(usuario)}>
                  <img
                    className="cfg-item-avatar"
                    src={urlFotoUsuario(usuario.foto_url)}
                    alt={usuario.username}
                    onError={(e) => {
                      (e.currentTarget as HTMLImageElement).src = AVATAR_POR_DEFECTO;
                    }}
                  />
                  <span className="cfg-item-datos">
                    <strong className="cfg-item-username">{usuario.username}</strong>
                    <span className="cfg-item-email">{usuario.email ?? 'Sin correo'}</span>
                  </span>
                  <span className={`cfg-insignia rol-${usuario.rol.toLowerCase()}`}>
                    {ETIQUETAS_ROL[usuario.rol]}
                  </span>
                  <span className={`cfg-insignia origen-${usuario.origen.toLowerCase()}`}>
                    {ETIQUETAS_ORIGEN[usuario.origen] ?? usuario.origen}
                  </span>
                  <span className="cfg-item-flecha">›</span>
                </button>
              </li>
            ))}
          </ul>
        </div>
      </div>
    );
  }

  return (
    <div className="cfg-pantalla">
      <div className="cfg-tarjeta">
        <button className="cfg-volver" onClick={volver}>
          ← Volver a la lista
        </button>
        <h1 className="cfg-titulo">Detalle del usuario</h1>

        <div className="cfg-detalle">
          {/* Izquierda: círculo con la foto (hover → cambiar imagen) */}
          <div className="cfg-zona-foto">
            <button
              type="button"
              className="cfg-circulo"
              onClick={() => selectorFotoRef.current?.click()}
              disabled={subiendoFoto}
              title="Cambiar imagen"
            >
              <img
                src={urlFotoUsuario(seleccionado.foto_url)}
                alt={seleccionado.username}
                onError={(e) => {
                  (e.currentTarget as HTMLImageElement).src = AVATAR_POR_DEFECTO;
                }}
              />
              <span className="cfg-circulo-overlay">
                {subiendoFoto ? 'Subiendo…' : 'Cambiar imagen'}
              </span>
            </button>
            <input
              ref={selectorFotoRef}
              type="file"
              accept="image/png,image/jpeg,image/gif,image/webp"
              hidden
              onChange={subirFoto}
            />
            <p className="cfg-zona-foto-nota">PNG, JPG, GIF o WEBP (máx. 5 MB)</p>
          </div>

          {/* Derecha: campos de solo lectura + contraseña + rol + acciones */}
          <div className="cfg-campos">
            <label className="cfg-campo">
              <span>Usuario</span>
              <input type="text" value={seleccionado.username} readOnly />
            </label>

            <label className="cfg-campo">
              <span>Correo</span>
              <input type="text" value={seleccionado.email ?? 'Sin correo'} readOnly />
            </label>

            <div className="cfg-campo">
              <span>Contraseña</span>
              {seleccionado.origen === 'LOCAL' ? (
                <div className="cfg-password">
                  <input type="password" value="********" readOnly aria-label="Contraseña" />
                  <button
                    type="button"
                    className="cfg-cambiar-password"
                    onClick={abrirModalPassword}
                    title="Cambiar contraseña"
                  >
                    Cambiar contraseña
                  </button>
                </div>
              ) : (
                <div className="cfg-password cfg-password-sin">
                  <input type="text" value="Sin contraseña" readOnly aria-label="Contraseña" />
                  <span className="cfg-password-nota">Cuenta de Microsoft</span>
                </div>
              )}
            </div>

            <label className="cfg-campo">
              <span>Rol</span>
              <select
                value={rolBorrador}
                onChange={(e) => setRolBorrador(e.target.value as Rol)}
              >
                <option value="INVITADO">{ETIQUETAS_ROL.INVITADO}</option>
                <option value="ADMIN">{ETIQUETAS_ROL.ADMIN}</option>
              </select>
            </label>

            <div className="cfg-acciones">
              <button
                type="button"
                className="btn btn-primary"
                onClick={guardarRol}
                disabled={guardando || rolBorrador === seleccionado.rol}
              >
                {guardando ? 'Guardando…' : 'Guardar esos cambios'}
              </button>
              <button
                type="button"
                className="btn cfg-eliminar"
                onClick={eliminar}
                disabled={guardando}
              >
                Eliminar usuario
              </button>
            </div>

            {mensaje && <p className="cfg-mensaje ok">{mensaje}</p>}
            {errorAccion && <p className="cfg-mensaje error">{errorAccion}</p>}
          </div>
        </div>

        {/* Modal: cambiar contraseña con confirmación del SuperAdmin */}
        {modalPassword && (
          <div className="cfg-modal-fondo" onMouseDown={(e) => {
            if (e.target === e.currentTarget) cerrarModalPassword();
          }}>
            <div className="cfg-modal" role="dialog" aria-modal="true">
              <h3>Cambiar contraseña</h3>
              <p className="cfg-modal-usuario">Usuario: {seleccionado.username}</p>

              <label className="cfg-campo">
                <span>Nueva contraseña</span>
                <input
                  type="password"
                  value={nuevaPassword}
                  onChange={(e) => setNuevaPassword(e.target.value)}
                  autoFocus
                  autoComplete="new-password"
                />
              </label>

              {pideConfirmacion && (
                <label className="cfg-campo">
                  <span>Confirma con tu contraseña (SuperAdmin)</span>
                  <input
                    type="password"
                    value={confirmacion}
                    onChange={(e) => setConfirmacion(e.target.value)}
                    autoComplete="current-password"
                  />
                </label>
              )}

              {errorPassword && <p className="cfg-mensaje error">{errorPassword}</p>}

              <div className="cfg-modal-acciones">
                <button type="button" className="btn" onClick={cerrarModalPassword}>
                  Cancelar
                </button>
                <button
                  type="button"
                  className="btn btn-primary"
                  onClick={guardarPassword}
                  disabled={cambiandoPassword}
                >
                  {cambiandoPassword ? 'Cambiando…' : 'Cambiar contraseña'}
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ConfiguracionUsuarios;
