import React, { useState, useEffect } from 'react';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { obtenerGraficoPastelPorTipo, obtenerGraficoBarrasPorProyectos } from '../services/api';
import type { DatoTipoProductoPastel, RespuestaGraficoBarras } from '../services/api';
import '../styles/Productividad.css';

interface ProductividadProps {
  onNavigate: (page: string) => void;
}

// Mapeo de tipos a iconos
const iconosPorTipo: { [key: string]: string } = {
  'Artículos': '📄',
  'Libros': '📖',
  'Capítulos': '📚',
  'Software': '💻',
  'Prototipos': '🔧',
  'Trabajos Dirigidos': '🎓',
  'Eventos Científicos': '🔍'
};

// Mapeo de tipos a colores
const coloresPorTipo: { [key: string]: string } = {
  'Artículos': '#003366',
  'Libros': '#ff6600',
  'Capítulos': '#2e7d32',
  'Software': '#1565c0',
  'Prototipos': '#cd7f32',
  'Trabajos Dirigidos': '#9c27b0',
  'Eventos Científicos': '#f44336'
};

const Productividad: React.FC<ProductividadProps> = ({ onNavigate }) => {
  // Estados para filtros
  const [anioInicio, setAnioInicio] = useState<string>('');
  const [anioFin, setAnioFin] = useState<string>('');
  const [loading, setLoading] = useState(false);
  
  // Estados para gráficos
  const [datosPastel, setDatosPastel] = useState<DatoTipoProductoPastel[]>([]);
  const [totalGeneral, setTotalGeneral] = useState(0);
  const [datosBarras, setDatosBarras] = useState<RespuestaGraficoBarras | null>(null);
  
  // Estado para los totales por tipo de producto (para la leyenda única)
  const [totalesPorTipo, setTotalesPorTipo] = useState<{ tipo: string; total: number; icono: string; color: string }[]>([]);

  // Cargar datos iniciales
  useEffect(() => {
    cargarDatos();
  }, []);

  const cargarDatos = async () => {
    setLoading(true);
    try {
      const inicio = anioInicio ? parseInt(anioInicio) : undefined;
      const fin = anioFin ? parseInt(anioFin) : undefined;
      
      // Cargar ambos gráficos en paralelo
      const [pastelResponse, barrasResponse] = await Promise.all([
        obtenerGraficoPastelPorTipo(inicio, fin),
        obtenerGraficoBarrasPorProyectos(inicio, fin)
      ]);
      
      if (pastelResponse.status === 'success' && pastelResponse.data) {
        setDatosPastel(pastelResponse.data.tipos_producto);
        setTotalGeneral(pastelResponse.data.total_general);
      }
      
      if (barrasResponse.status === 'success' && barrasResponse.data) {
        setDatosBarras(barrasResponse.data);
        
        // Calcular totales por tipo de producto desde los datos del gráfico de barras
        const tipos = barrasResponse.data.tipos_producto;
        const datos = barrasResponse.data.datos;
        
        const totalesCalculados = tipos.map(tipo => {
          let total = 0;
          datos.forEach(item => {
            total += item[tipo as keyof typeof item] as number;
          });
          return {
            tipo,
            total,
            icono: iconosPorTipo[tipo] || '📊',
            color: coloresPorTipo[tipo] || '#8884d8'
          };
        });
        
        setTotalesPorTipo(totalesCalculados);
      }
    } catch (error) {
      console.error('Error cargando datos:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleConsultar = () => {
    cargarDatos();
  };

  const handleLimpiarFiltros = () => {
    setAnioInicio('');
    setAnioFin('');
    cargarDatos();
  };

  const formatNumber = (num: number): string => {
    return num.toLocaleString('es-CO');
  };

  // Custom tooltip para el gráfico de pastel
  const CustomPieTooltip = ({ active, payload }: any) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      const porcentaje = totalGeneral > 0 ? ((data.total / totalGeneral) * 100).toFixed(1) : 0;
      return (
        <div className="custom-tooltip">
          <p className="tooltip-title">{data.icono} {data.tipo}</p>
          <p className="tooltip-value">📊 Cantidad: {formatNumber(data.total)}</p>
          <p className="tooltip-percent">📈 Porcentaje: {porcentaje}%</p>
        </div>
      );
    }
    return null;
  };

  // Custom label para el gráfico de pastel (solo porcentaje)
  const renderPieLabel = ({ percent }: any) => {
    return `${(percent * 100).toFixed(1)}%`;
  };

  // Custom tooltip para el gráfico de barras
    const CustomBarTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="custom-tooltip-barras">
          <p className="tooltip-title">{label}</p>
          {payload.map((entry: any, index: number) => (
            <p key={index} className="tooltip-value" style={{ color: entry.color }}>
              {entry.name}: {formatNumber(entry.value)}
            </p>
          ))}
        </div>
      );
    }
    return null;
  };

  // Abreviar nombres de proyectos para mejor visualización
  const abreviarProyecto = (nombre: string): string => {
    const abreviaturas: { [key: string]: string } = {
      'Ingeniería Catastral y Geodesia': 'Ing. Catastral',
      'Ingeniería de Sistemas': 'Ing. Sistemas',
      'Ingeniería Eléctrica': 'Ing. Eléctrica',
      'Ingeniería Electrónica': 'Ing. Electrónica',
      'Ingeniería Industrial': 'Ing. Industrial',
      'Ingeniería Mecánica': 'Ing. Mecánica',
      'Ingeniería Química': 'Ing. Química',
      'Ingeniería Ambiental': 'Ing. Ambiental',
      'Ingeniería Civil': 'Ing. Civil'
    };
    return abreviaturas[nombre] || nombre;
  };

  // Preparar datos para el gráfico de barras con nombres abreviados
  const datosBarrasAbreviados = datosBarras?.datos.map(item => ({
    ...item,
    proyecto: abreviarProyecto(item.proyecto),
    nombreCompleto: item.proyecto
  })) || [];

  // Colores para las barras (desde el mapeo)
  const barColors = coloresPorTipo;

  return (
    <div className="productividad-container">
      <div className="container">
        {/* Encabezado */}
        <div className="page-header">
          <button onClick={() => onNavigate('home')} className="btn-back">
            ← Volver al Inicio
          </button>
          <h1>Análisis de Productividad</h1>
        </div>

        {/* Panel de filtros */}
        <div className="filtros-card">
          <h3>🔍 Filtros de búsqueda</h3>
          <div className="filtros-container">
            <div className="filtro-grupo">
              <label>Año de inicio</label>
              <input
                type="number"
                className="filtro-input"
                placeholder="Ej: 2020"
                value={anioInicio}
                onChange={(e) => setAnioInicio(e.target.value)}
                min="1900"
                max={new Date().getFullYear() + 10}
              />
            </div>
            <div className="filtro-grupo">
              <label>Año de fin</label>
              <input
                type="number"
                className="filtro-input"
                placeholder="Ej: 2024"
                value={anioFin}
                onChange={(e) => setAnioFin(e.target.value)}
                min="1900"
                max={new Date().getFullYear() + 10}
              />
            </div>
            <div className="filtro-botones">
              <button onClick={handleConsultar} className="btn-consultar">
                🔍 Consultar
              </button>
              <button onClick={handleLimpiarFiltros} className="btn-limpiar">
                🗑️ Limpiar
              </button>
            </div>
          </div>
          <small className="filtro-nota">
            * Deje los campos vacíos para ver todos los años
          </small>
        </div>

        {/* Estado de carga */}
        {loading && (
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Cargando datos...</p>
          </div>
        )}

        {/* Layout de dos columnas para gráficos */}
        {!loading && (datosPastel.length > 0 || datosBarras) && (
          <>
            <div className="graficos-layout">
              {/* Columna izquierda - Gráfico de pastel */}
              <div className="grafico-col grafico-pastel-col">
                <div className="grafico-card">
                  <h2>Distribución por Tipo de Producto</h2>
                  <p className="grafico-subtitulo">
                    Total de productos: <strong>{formatNumber(totalGeneral)}</strong>
                  </p>
                  <ResponsiveContainer width="100%" height={400}>
                    <PieChart>
                      <Pie
                        data={datosPastel}
                        cx="50%"
                        cy="50%"
                        labelLine={true}
                        label={renderPieLabel}
                        outerRadius={130}
                        fill="#8884d8"
                        dataKey="total"
                        cursor="pointer"
                      >
                        {datosPastel.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.color} />
                        ))}
                      </Pie>
                      <Tooltip content={<CustomPieTooltip />} />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Columna derecha - Gráfico de barras (sin leyenda) */}
              <div className="grafico-col grafico-barras-col">
                <div className="grafico-card">
                  <h2>Distribución de productos por tipo en cada proyecto curricular</h2>
                  {datosBarras && datosBarras.datos.length > 0 ? (
                    <ResponsiveContainer width="100%" height={450}>
                      <BarChart
                        data={datosBarrasAbreviados}
                        margin={{ top: 10, right: 30, left: 33, bottom: 30 }}
                        barSize={35}
                      >
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis 
                          dataKey="proyecto" 
                          angle={-45} 
                          textAnchor="end" 
                          height={70} 
                          interval={0}
                          tick={{ fontSize: 11 }}
                          label={{ 
                            value: 'Proyectos Curriculares', 
                            position: 'bottom', 
                            offset: 15,
                            style: { fill: '#003366', fontWeight: 'bold', fontSize: 15 }
                          }}
                        />
                        <YAxis 
                          tickFormatter={(value) => formatNumber(value)}
                          label={{ 
                            value: 'Cantidad de Productos', 
                            angle: -90, 
                            position: 'center',
                            dx: -40,
                            style: { fill: '#003366', fontWeight: 'bold', fontSize: 15 }
                          }}
                        />
                        <Tooltip content={<CustomBarTooltip />} />
                        {/* Legend eliminado */}
                        {datosBarras.tipos_producto.map((tipo) => (
                          <Bar
                            key={tipo}
                            dataKey={tipo}
                            name={tipo}
                            fill={barColors[tipo] || '#8884d8'}
                          />
                        ))}
                      </BarChart>
                    </ResponsiveContainer>
                  ) : (
                    <p className="no-data">No hay datos disponibles</p>
                  )}
                </div>
              </div>
            </div>

            {/* Contenedor único de convenciones debajo de ambos gráficos */}
            <div className="convenciones-container">
              <h3>📊 Convenciones</h3>
              <div className="convenciones-grid">
                {totalesPorTipo.map((item, idx) => (
                  <div key={idx} className="convencion-item">
                    <span className="convencion-color" style={{ backgroundColor: item.color }}></span>
                    <span className="convencion-icono">{item.icono}</span>
                    <span className="convencion-nombre">{item.tipo}</span>
                    <span className="convencion-valor">{formatNumber(item.total)}</span>
                  </div>
                ))}
              </div>
            </div>
          </>
        )}

        {/* Mensaje sin datos */}
        {!loading && datosPastel.length === 0 && !datosBarras && (
          <div className="empty-card">
            <p>No se encontraron datos para los filtros seleccionados</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default Productividad;