// Pantalla de acceso: iniciar sesión, registrarse (rol por defecto
// Invitado), entrar con Microsoft o continuar como invitado.

import { useState } from 'react';
import type { FormEvent } from 'react';
import { useAuth } from '../auth/AuthContext';
import '../styles/Login.css';

type Pestana = 'login' | 'registro';
type Cargando = 'local' | 'microsoft' | null;

const LogoMicrosoft = () => (
  <svg className="login-ms-logo" viewBox="0 0 21 21" aria-hidden="true">
    <path fill="#f25022" d="M1 1h9.5v9.5H1z" />
    <path fill="#7fba00" d="M10.5 1H20v9.5h-9.5z" />
    <path fill="#00a4ef" d="M1 10.5h9.5V20H1z" />
    <path fill="#ffb900" d="M10.5 10.5H20V20h-9.5z" />
  </svg>
);

const Login = () => {
  const {
    iniciarSesion,
    registrarse,
    iniciarSesionMicrosoft,
    continuarComoInvitado,
  } = useAuth();

  const [pestana, setPestana] = useState<Pestana>('login');
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [cargando, setCargando] = useState<Cargando>(null);

  const cambiarPestana = (nueva: Pestana) => {
    setPestana(nueva);
    setError(null);
  };

  const enviarLocal = async (evento: FormEvent) => {
    evento.preventDefault();
    setError(null);
    setCargando('local');
    try {
      if (pestana === 'login') {
        await iniciarSesion(username.trim(), password);
      } else {
        await registrarse(username.trim(), password);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'No se pudo completar la operación');
    } finally {
      setCargando(null);
    }
  };

  const entrarConMicrosoft = async () => {
    setError(null);
    setCargando('microsoft');
    try {
      await iniciarSesionMicrosoft();
    } catch (err) {
      const mensaje = err instanceof Error ? err.message : 'No se pudo iniciar sesión con Microsoft';
      // El usuario cerró la ventana emergente: no es un error real.
      if (!/cancel|interaction|popup/i.test(mensaje)) setError(mensaje);
    } finally {
      setCargando(null);
    }
  };

  const esLogin = pestana === 'login';
  const ocupado = cargando !== null;

  return (
    <div className="login-pantalla">
      <div className="login-caja">
        <div className="login-marca">
          <img src="./logo_UIFI.png" alt="UIFI" className="login-logo" />
          <h1 className="login-titulo">Ingenius</h1>
          <p className="login-subtitulo">
            Sistema de gestión y análisis de productos de investigación
          </p>
        </div>

        <div className="login-pestanas" role="tablist">
          <button
            type="button"
            role="tab"
            aria-selected={esLogin}
            className={`login-pestana ${esLogin ? 'activa' : ''}`}
            onClick={() => cambiarPestana('login')}
          >
            Iniciar sesión
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={!esLogin}
            className={`login-pestana ${!esLogin ? 'activa' : ''}`}
            onClick={() => cambiarPestana('registro')}
          >
            Registrarse
          </button>
        </div>

        <form className="login-formulario" onSubmit={enviarLocal}>
          <label className="login-campo">
            <span>Usuario</span>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="Nombre de usuario"
              autoComplete="username"
              required
              minLength={5}
              disabled={ocupado}
            />
          </label>

          <label className="login-campo">
            <span>Contraseña</span>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Contraseña"
              autoComplete={esLogin ? 'current-password' : 'new-password'}
              required
              minLength={5}
              disabled={ocupado}
            />
          </label>

          {error && (
            <div className="login-error" role="alert">
              {error}
            </div>
          )}

          <button type="submit" className="login-boton-principal" disabled={ocupado}>
            {cargando === 'local'
              ? 'Un momento...'
              : esLogin
                ? 'Iniciar sesión'
                : 'Crear cuenta'}
          </button>
        </form>

        <div className="login-separador">
          <span>o continúa con</span>
        </div>

        <button
          type="button"
          className="login-boton-microsoft"
          onClick={entrarConMicrosoft}
          disabled={ocupado}
        >
          <LogoMicrosoft />
          {cargando === 'microsoft' ? 'Conectando...' : 'Microsoft'}
        </button>

        <button
          type="button"
          className="login-invitado"
          onClick={continuarComoInvitado}
          disabled={ocupado}
        >
          Continuar como invitado →
        </button>

        <p className="login-nota">
          {esLogin
            ? 'Los usuarios nuevos se crean como Invitados. Solo un SuperAdmin puede asignar otros roles.'
            : 'Al registrarte accederás como Invitado: consultar todo, sin exportar a Excel ni actualizar datos.'}
        </p>
      </div>
    </div>
  );
};

export default Login;
