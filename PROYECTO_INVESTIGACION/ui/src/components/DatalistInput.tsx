import React, { useState, useRef, useEffect } from 'react';

interface DatalistInputProps {
  label: string;
  value: string;
  onChange: (value: string) => void;
  options: Array<{ value: string; label: string }>;
  placeholder?: string;
}

const DatalistInput: React.FC<DatalistInputProps> = ({
  label,
  value,
  onChange,
  options,
  placeholder = 'Escriba para buscar...'
}) => {
  const [showDropdown, setShowDropdown] = useState(false);
  const [filteredOptions, setFilteredOptions] = useState(options);
  const [highlightedIndex, setHighlightedIndex] = useState(-1);
  const [isFocused, setIsFocused] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);
  const dropdownRef = useRef<HTMLDivElement>(null);

  // El recuadro muestra el label bonito de la opción elegida (ej: "Capítulo de libro")
  // y solo mientras se edita muestra el valor crudo. Si no hay coincidencia, muestra el texto tal cual.
  const selectedOption = options.find(opt => opt.value === value);
  const displayValue = !isFocused && selectedOption ? selectedOption.label : value;

  useEffect(() => {
    // Filtra por lo que el usuario ve: si hay una opción elegida, por su label; si no, por el texto escrito.
    const selected = options.find(opt => opt.value === value);
    const textoFiltro = selected ? selected.label : value;
    const filtered = options.filter(opt =>
      opt.label.toLowerCase().includes(textoFiltro.toLowerCase())
    );
    setFilteredOptions(filtered);
  }, [value, options]);

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node) &&
          inputRef.current && !inputRef.current.contains(event.target as Node)) {
        setShowDropdown(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleSelect = (selectedValue: string) => {
    onChange(selectedValue);
    setShowDropdown(false);
    setHighlightedIndex(-1);
    inputRef.current?.blur();
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (!showDropdown) {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        setShowDropdown(true);
      }
      return;
    }

    switch (e.key) {
      case 'ArrowDown':
        e.preventDefault();
        setHighlightedIndex(prev => 
          prev < filteredOptions.length - 1 ? prev + 1 : prev
        );
        break;
      case 'ArrowUp':
        e.preventDefault();
        setHighlightedIndex(prev => prev > 0 ? prev - 1 : -1);
        break;
      case 'Enter':
        e.preventDefault();
        if (highlightedIndex >= 0 && filteredOptions[highlightedIndex]) {
          handleSelect(filteredOptions[highlightedIndex].value);
        }
        break;
      case 'Escape':
        setShowDropdown(false);
        setHighlightedIndex(-1);
        break;
    }
  };

  return (
    <div className="datalist-container">
      <label>{label}</label>
      <div className="datalist-input-wrapper">
        <input
          ref={inputRef}
          type="text"
          className="filtro-input"
          placeholder={placeholder}
          value={displayValue}
          onChange={(e) => onChange(e.target.value)}
          onFocus={() => { setIsFocused(true); setShowDropdown(true); }}
          onBlur={() => setIsFocused(false)}
          onKeyDown={handleKeyDown}
          autoComplete="off"
        />
        <button 
          className="datalist-toggle"
          onClick={() => setShowDropdown(!showDropdown)}
          type="button"
        >
          ▼
        </button>
      </div>
      {showDropdown && (
        <div className="datalist-dropdown" ref={dropdownRef}>
          <div 
            className={`datalist-option ${value === '' ? 'selected' : ''}`}
            onClick={() => handleSelect('')}
          >
            Todos
          </div>
          {filteredOptions.length > 0 ? (
            filteredOptions.map((opt, index) => (
              <div
                key={opt.value}
                className={`datalist-option ${highlightedIndex === index ? 'highlighted' : ''} ${value === opt.value ? 'selected' : ''}`}
                onClick={() => handleSelect(opt.value)}
                onMouseEnter={() => setHighlightedIndex(index)}
              >
                {opt.label}
              </div>
            ))
          ) : (
            <div className="datalist-option no-results">
              No hay resultados
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default DatalistInput;