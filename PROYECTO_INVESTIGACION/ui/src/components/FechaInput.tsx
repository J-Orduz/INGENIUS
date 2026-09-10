import React, { useRef } from 'react';
import { formatearDMAInput, esFechaValidaDMA, dmaToInputDate, inputDateToDMA } from '../utils/fechasInv';

interface FechaInputProps {
  label: string;
  value: string; // dd/mm/aaaa
  onChange: (value: string) => void;
  required?: boolean;
  disabled?: boolean;
  placeholder?: string;
  // Error externo (ej. validación cruzada con otra fecha): se muestra de inmediato
  errorExterno?: string;
}

// Campo de fecha: escritura por teclado en dd/mm/aaaa + calendario nativo sincronizado.
const FechaInput: React.FC<FechaInputProps> = ({
  label,
  value,
  onChange,
  required = false,
  disabled = false,
  placeholder = 'dd/mm/aaaa',
  errorExterno = ''
}) => {
  const dateRef = useRef<HTMLInputElement>(null);
  const invalida = value.trim() !== '' && !esFechaValidaDMA(value);

  const abrirCalendario = () => {
    if (disabled) return;
    try {
      (dateRef.current as any)?.showPicker?.();
    } catch {
      dateRef.current?.focus();
    }
  };

  return (
    <div className="form-group">
      <label>{label} {required && '*'}</label>
      <div className="fecha-input-row">
        <input
          type="text"
          inputMode="numeric"
          value={value}
          disabled={disabled}
          onChange={(e) => onChange(formatearDMAInput(e.target.value))}
          placeholder={placeholder}
          maxLength={10}
          className={invalida ? 'fecha-invalida' : ''}
        />
        <button
          type="button"
          className="btn-calendario"
          onClick={abrirCalendario}
          disabled={disabled}
          title="Abrir calendario"
        >
          📅
        </button>
        <input
          ref={dateRef}
          type="date"
          className="fecha-native"
          tabIndex={-1}
          aria-hidden="true"
          value={dmaToInputDate(value)}
          disabled={disabled}
          onChange={(e) => {
            const dma = inputDateToDMA(e.target.value);
            if (dma) onChange(dma);
          }}
        />
      </div>
      {invalida && <span className="fecha-error">Fecha inválida (use dd/mm/aaaa)</span>}
      {!invalida && errorExterno !== '' && <span className="fecha-error">{errorExterno}</span>}
    </div>
  );
};

export default FechaInput;
