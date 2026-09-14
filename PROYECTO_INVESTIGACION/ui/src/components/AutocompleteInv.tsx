import React, { useState, useRef, useEffect } from 'react';

export interface AutocompleteItem {
  id: string | number;
  nombre: string;
  extra?: string;
}

interface InlineCreate {
  // Texto del botón para guardar inline, ej. 'Guardar estudiante'
  botonTexto: string;
  guardandoTexto?: string;
  onGuardar: (texto: string) => Promise<void>;
}

interface GoCreate {
  botonTexto: string;
  onGo: (texto: string) => void;
}

interface AutocompleteInvProps {
  label: string;
  placeholder?: string;
  items: AutocompleteItem[];
  excludeIds?: Array<string | number>;
  onSelect: (item: AutocompleteItem) => void;
  disabled?: boolean;
  // Creación inline (estudiantes, tipos de producto): si no hay coincidencia
  // exacta (insensible a mayúsculas), ofrece guardar ahí mismo.
  inlineCreate?: InlineCreate;
  // Botón que lleva a crear (investigadores): se muestra cuando no hay coincidencias.
  goCreate?: GoCreate;
  // Mensaje cuando no hay coincidencias y no hay creación disponible.
  sinCoincidenciasTexto?: string;
  // Nombres ya seleccionados: si lo escrito coincide exactamente con uno,
  // se avisa en vez de ofrecer crearlo de nuevo.
  yaSeleccionados?: string[];
}

// Barra de búsqueda con desplegable de coincidencias mientras se escribe.
const AutocompleteInv: React.FC<AutocompleteInvProps> = ({
  label,
  placeholder = 'Escriba para buscar...',
  items,
  excludeIds = [],
  onSelect,
  disabled = false,
  inlineCreate,
  goCreate,
  sinCoincidenciasTexto = 'Sin coincidencias',
  yaSeleccionados = []
}) => {
  const [texto, setTexto] = useState('');
  const [abierto, setAbierto] = useState(false);
  const [guardando, setGuardando] = useState(false);
  const [resaltado, setResaltado] = useState(-1);
  const rootRef = useRef<HTMLDivElement>(null);

  const excluidos = new Set(excludeIds.map(String));
  const termino = texto.trim().toLowerCase();
  const coincidencias = termino === ''
    ? items.filter((it) => !excluidos.has(String(it.id)))
    : items.filter(
        (it) => !excluidos.has(String(it.id)) && it.nombre.toLowerCase().includes(termino)
      );

  const hayExacta = termino !== '' && items.some(
    (it) => it.nombre.toLowerCase() === termino
  );

  const yaEstaSeleccionado = termino !== '' && yaSeleccionados.some(
    (n) => (n || '').toLowerCase() === termino
  );

  useEffect(() => {
    const cerrar = (e: MouseEvent) => {
      if (rootRef.current && !rootRef.current.contains(e.target as Node)) {
        setAbierto(false);
      }
    };
    document.addEventListener('mousedown', cerrar);
    return () => document.removeEventListener('mousedown', cerrar);
  }, []);

  const elegir = (item: AutocompleteItem) => {
    onSelect(item);
    setTexto('');
    setAbierto(false);
    setResaltado(-1);
  };

  const guardarInline = async () => {
    if (!inlineCreate || guardando || texto.trim() === '') return;
    setGuardando(true);
    try {
      await inlineCreate.onGuardar(texto.trim());
      setTexto('');
      setAbierto(false);
    } finally {
      setGuardando(false);
    }
  };

  return (
    <div className="autocomplete-inv" ref={rootRef}>
      <label className="autocomplete-label">{label}</label>
      <input
        type="text"
        className="autocomplete-input"
        placeholder={placeholder}
        value={texto}
        disabled={disabled}
        autoComplete="off"
        onChange={(e) => {
          setTexto(e.target.value);
          setAbierto(true);
          setResaltado(-1);
        }}
        onFocus={() => setAbierto(true)}
        onKeyDown={(e) => {
          if (!abierto && (e.key === 'ArrowDown' || e.key === 'ArrowUp')) {
            setAbierto(true);
            return;
          }
          if (e.key === 'ArrowDown') {
            e.preventDefault();
            setResaltado((p) => (p < coincidencias.length - 1 ? p + 1 : p));
          } else if (e.key === 'ArrowUp') {
            e.preventDefault();
            setResaltado((p) => (p > 0 ? p - 1 : -1));
          } else if (e.key === 'Enter') {
            e.preventDefault();
            if (resaltado >= 0 && coincidencias[resaltado]) elegir(coincidencias[resaltado]);
          } else if (e.key === 'Escape') {
            setAbierto(false);
          }
        }}
      />
      {abierto && !disabled && (
        <div className="autocomplete-dropdown">
          {coincidencias.length > 0 ? (
            coincidencias.map((it, idx) => (
              <div
                key={String(it.id)}
                className={`autocomplete-option ${resaltado === idx ? 'resaltada' : ''}`}
                onClick={() => elegir(it)}
                onMouseEnter={() => setResaltado(idx)}
              >
                <span className="autocomplete-nombre">{it.nombre}</span>
                {it.extra && <span className="autocomplete-extra">{it.extra}</span>}
              </div>
            ))
          ) : yaEstaSeleccionado ? (
            <div className="autocomplete-vacia autocomplete-ya">«{texto.trim()}» ya está seleccionado</div>
          ) : (
            <div className="autocomplete-vacia">{sinCoincidenciasTexto}</div>
          )}
          {inlineCreate && termino !== '' && !hayExacta && !yaEstaSeleccionado && (
            <button
              type="button"
              className="autocomplete-guardar"
              disabled={guardando}
              onClick={guardarInline}
            >
              {guardando ? (inlineCreate.guardandoTexto || 'Guardando...') : `＋ ${inlineCreate.botonTexto} «${texto.trim()}»`}
            </button>
          )}
          {goCreate && coincidencias.length === 0 && !yaEstaSeleccionado && (
            <button
              type="button"
              className="autocomplete-gocrear"
              onClick={() => {
                setAbierto(false);
                goCreate.onGo(texto.trim());
              }}
            >
              {goCreate.botonTexto}
            </button>
          )}
        </div>
      )}
    </div>
  );
};

export default AutocompleteInv;
