import React, { useState, useRef, useEffect } from 'react';
import '../styles/Ayuda.css';

// Definir tipos manualmente
interface Step {
  target: string;
  title: string;
  content: string;
  placement?: 'top' | 'bottom' | 'left' | 'right' | 'center';
  waitForAction?: boolean;
  actionSelector?: string;
  expectedValue?: string;
}

interface AyudaProps {
  isOpen: boolean;
  onClose: () => void;
  onStartTour: (tourId: string) => void;
}

// Definición de los tours disponibles
const tours: { [key: string]: { name: string; steps: Step[] } } = {
  'consultar-productos': {
    name: 'Consultar productos de grupos de investigación',
    steps: [
      {
        target: '[data-tour="filtros-header"]',
        title: 'Abrir Filtros',
        content: 'Haz clic en "Filtros de búsqueda" para desplegar las opciones de filtrado.',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="filtros-header"]',
      },
      {
        target: '[data-tour="proyecto-input"] input',
        title: 'Seleccionar Proyecto Curricular',
        content: 'Escribe o selecciona un proyecto curricular para filtrar los grupos asociados.',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="proyecto-input"] input',
        expectedValue: '.+',
      },
      {
        target: '[data-tour="filtros-contenido"]',
        title: 'Filtros Adicionales',
        content: 'Puedes llenar los filtros que desees: año específico, rango de años, grupo de investigación, tipo de producto, clasificación de artículos o ISSN. No es necesario llenarlos todos, solo los que necesites para tu búsqueda.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="consultar-btn"]',
        title: 'Consultar',
        content: 'Haz clic en "Consultar" para ejecutar la búsqueda con los filtros seleccionados.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="tabla-resultados"]',
        title: 'Resultados',
        content: 'Aquí aparecerán los productos encontrados. Puedes verlos en la tabla.',
        placement: 'top',
        waitForAction: false,
      },
      {
        target: '[data-tour="paginacion-select"]',
        title: 'Cambiar cantidad de resultados',
        content: 'Puedes cambiar cuántos resultados se muestran por página usando este selector.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="exportar-excel-btn"]',
        title: 'Exportar a Excel',
        content: 'Puedes exportar los resultados a Excel haciendo clic en este botón.',
        placement: 'bottom',
        waitForAction: false,
      },
    ],
  },
  'observar-cuadros-maestros': {
    name: 'Observar Cuadros Maestros de proyectos curriculares',
    steps: [
      {
        target: '[data-tour="project-card"]',
        title: 'Seleccionar Proyecto Curricular',
        content: 'Haz clic en cualquiera de las tarjetas de proyectos curriculares para ver su cuadro maestro.',
        placement: 'bottom',
        waitForAction: false,
        actionSelector: '[data-tour="project-card"]',
      },
      {
        target: '[data-tour="table-container"]',
        title: 'Resultados Totales',
        content: 'Aquí se muestran todos los grupos del proyecto con sus indicadores de producción. Puedes ver el total de artículos, libros, software, etc.',
        placement: 'top',
        waitForAction: false,
      },
      {
        target: '[data-tour="filtro-fechas-card"]',
        title: 'Filtrar por Rango de Años',
        content: 'Puedes filtrar los resultados seleccionando un año de inicio (obligatorio) y opcionalmente un año de fin.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="anio-inicio-input"]',
        title: 'Ingresar Año de Inicio',
        content: 'Escribe el año desde el cual quieres ver los productos. Este campo es obligatorio.',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="anio-inicio-input"]',
        expectedValue: '.+',
      },
      {
        target: '[data-tour="consultar-fechas-btn"]',
        title: 'Consultar por Rango',
        content: 'Haz clic en "Consultar por rango" para aplicar el filtro de años.',
        placement: 'bottom',
        waitForAction: false,
        actionSelector: '[data-tour="consultar-fechas-btn"]',
      },
      {
        target: '[data-tour="table-container"]',
        title: 'Resultados Filtrados',
        content: 'Ahora los resultados muestran solo los productos publicados en el rango de años seleccionado.',
        placement: 'top',
        waitForAction: false,
      },
      {
        target: '[data-tour="exportar-excel-btn"]',
        title: 'Exportar a Excel',
        content: 'Puedes exportar los resultados a Excel haciendo clic en este botón.',
        placement: 'bottom',
        waitForAction: false,
      },
    ],
  },
  'consultar-revista-issn': {
    name: 'Consultar revista por ISSN',
    steps: [
      {
        target: '[data-tour="issn-input"]',
        title: 'Ingresar ISSN',
        content: 'Escribe el ISSN de la revista que deseas consultar. Puedes usar el formato con o sin guiones (ej: 2169-3536 o 21693536).',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="issn-input"]',
        expectedValue: '.+',
      },
      {
        target: '[data-tour="btn-buscar"]',
        title: 'Consultar ISSN',
        content: 'Haz clic en "Consultar ISSN" para buscar la información de la revista.',
        placement: 'bottom',
        waitForAction: true,
        actionSelector: '[data-tour="btn-buscar"]',
      },
      {
        target: '[data-tour="resultados-header"]',
        title: 'Resultados de la búsqueda',
        content: 'Aquí aparecerá la información de la revista: nombre, clasificación, tipo y vigencia.',
        placement: 'top',
        waitForAction: false,
      },
    ],
  },
  'buscar-grupos-investigacion': {
    name: 'Buscar grupos de investigación',
    steps: [
      {
        target: '[data-tour="search-input-wrapper"]',
        title: 'Buscar grupos',
        content: 'Puedes buscar grupos por su nombre, director o proyecto curricular utilizando este buscador.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="group-card"]',
        title: 'Seleccionar un grupo',
        content: 'Haz clic en cualquiera de las tarjetas para ver la información detallada del grupo.',
        placement: 'bottom',
        waitForAction: false,
        actionSelector: '[data-tour="group-card"]',
      },
      {
        target: '[data-tour="left-column"]',
        title: 'Productos del grupo',
        content: 'En esta columna se muestran todos los productos de investigación del grupo seleccionado: artículos, libros, capítulos, software, prototipos, trabajos dirigidos y eventos científicos.',
        placement: 'right',
        waitForAction: false,
      },
      {
        target: '[data-tour="right-column"]',
        title: 'Datos básicos del grupo',
        content: 'Aquí encontrarás la información básica del grupo: código MinCiencias, director, proyectos curriculares, correo, áreas de conocimiento y líneas de investigación.',
        placement: 'left',
        waitForAction: false,
      },
    ],
  },
  'modificar-datos-grupo': {
    name: 'Modificar datos básicos de grupos de investigación',
    steps: [
      {
        target: '[data-tour="update-card-manual"]',
        title: 'Modificación Manual',
        content: 'Selecciona la tarjeta "Modificación Manual" para editar los datos básicos de un grupo.',
        placement: 'bottom',
        waitForAction: false,
        actionSelector: '[data-tour="update-card-manual"]',
      },
      {
        target: '[data-tour="search-bar-container"]',
        title: 'Buscar grupo',
        content: 'Puedes buscar el grupo que deseas modificar por su nombre, director o código MinCiencias.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="group-card-edit"]',
        title: 'Seleccionar grupo',
        content: 'Haz clic en la tarjeta del grupo que deseas modificar.',
        placement: 'bottom',
        waitForAction: false,
        actionSelector: '[data-tour="group-card-edit"]',
      },
      {
        target: '[data-tour="formulario-card"]',
        title: 'Formulario de edición',
        content: 'Aquí puedes modificar cualquier campo del grupo: nombre, director, clasificación, proyecto curricular, correo, áreas de conocimiento, líneas de investigación y enlaces.',
        placement: 'top',
        waitForAction: false,
      },
      {
        target: '[data-tour="btn-cancelar"]',
        title: 'Cancelar cambios',
        content: 'Si deseas descartar los cambios y volver a la lista, haz clic en "Cancelar".',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="btn-guardar"]',
        title: 'Guardar cambios',
        content: 'Después de realizar las modificaciones, haz clic en "Guardar Cambios" para actualizar la información del grupo.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="btn-eliminar"]',
        title: 'Eliminar grupo',
        content: 'Si deseas eliminar el grupo y todos sus productos asociados, haz clic en "Eliminar Grupo". Esta acción no se puede deshacer.',
        placement: 'bottom',
        waitForAction: false,
      },
    ],
  },
  'actualizar-productos-grupos': {
    name: 'Actualizar o agregar productos y/o grupos',
    steps: [
      {
        target: '[data-tour="update-card-productos"]',
        title: 'Modificación de Productos',
        content: 'Selecciona la tarjeta "Modificación de Productos" para actualizar productos desde GrupLAC.',
        placement: 'bottom',
        waitForAction: false,
        actionSelector: '[data-tour="update-card-productos"]',
      },
      {
        target: '[data-tour="file-upload-container"]',
        title: 'Cargar archivo .txt',
        content: 'Puedes subir un archivo .txt que contenga una URL de GrupLAC por línea. Esto es útil para procesar múltiples grupos a la vez.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="url-input-row"]',
        title: 'Ingresar URLs manualmente',
        content: 'También puedes ingresar las URLs de GrupLAC manualmente en estos campos.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="btn-agregar-url"]',
        title: 'Agregar más URLs',
        content: 'Haz clic aquí para agregar más campos de entrada de URLs.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="btn-eliminar-url"]',
        title: 'Eliminar URL',
        content: 'Puedes eliminar cualquier URL que hayas agregado usando este botón.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="btn-actualizar"]',
        title: 'Iniciar actualización',
        content: 'Una vez que tengas todas las URLs que deseas procesar (ya sea por archivo o manualmente), haz clic aquí para comenzar la actualización.',
        placement: 'bottom',
        waitForAction: false,
      },
      {
        target: '[data-tour="btn-actualizar"]',
        title: 'Proceso en curso',
        content: 'Este proceso de actualización puede tardar varios MINUTOS. Entre más URLs agregues, más tiempo tomará. No cierres la aplicación durante la actualización.',
        placement: 'center',
        waitForAction: false,
      },
      {
        target: '[data-tour="btn-actualizar"]',
        title: 'Resultados de la actualización',
        content: 'Al finalizar, verás los resultados de cada grupo procesado. Los grupos nuevos requerirán que ingreses manualmente: Sigla, código MinCiencias y proyectos curriculares, ya que esta información no se extrae del GrupLAC.',
        placement: 'center',
        waitForAction: false,
      },
    ],
  },
};

// Función para hacer scroll suave hasta el elemento
const scrollToElement = (selector: string): Promise<boolean> => {
  return new Promise((resolve) => {
    const element = document.querySelector(selector) as HTMLElement;
    if (element) {
      element.scrollIntoView({
        behavior: 'smooth',
        block: 'center',
      });
      // Resaltar el elemento temporalmente
      element.style.transition = 'box-shadow 0.3s';
      element.style.boxShadow = '0 0 0 3px #003366, 0 0 0 6px #ff6600';
      setTimeout(() => {
        if (element) {
          element.style.boxShadow = '';
        }
        resolve(true);
      }, 1000);
    } else {
      resolve(false);
    }
  });
};

// Función para esperar a que el usuario complete una acción
const waitForAction = (
  selector: string,
  expectedValue?: string,
  timeout: number = 30000
): Promise<boolean> => {
  return new Promise((resolve) => {
    const startTime = Date.now();
    let intervalId: ReturnType<typeof setTimeout> | null = null;
    let observer: MutationObserver | null = null;

    const checkCondition = () => {
      const element = document.querySelector(selector) as HTMLElement | HTMLInputElement;
      
      if (!element) return false;
      
      if (expectedValue) {
        // Para inputs, verificar si tiene valor
        if (element instanceof HTMLInputElement) {
          const hasValue = element.value && element.value.trim() !== '';
          if (hasValue) return true;
        }
        // Para otros elementos, verificar texto o atributos
        if (element.textContent && element.textContent.trim() !== '') return true;
        // También verificar que tenga hijos (para divs contenedores)
        if (element.children.length > 0) return true;
        return false;
      }
      
      return true;
    };

    const cleanup = () => {
      if (intervalId) clearInterval(intervalId);
      if (observer) observer.disconnect();
    };

    // Verificar cada 500ms
    intervalId = setInterval(() => {
      if (Date.now() - startTime > timeout) {
        cleanup();
        resolve(false);
        return;
      }
      
      if (checkCondition()) {
        cleanup();
        resolve(true);
      }
    }, 500);

    // También observar cambios en el DOM
    observer = new MutationObserver(() => {
      if (checkCondition()) {
        cleanup();
        resolve(true);
      }
    });
    
    observer.observe(document.body, {
      childList: true,
      subtree: true,
      attributes: true,
      attributeFilter: ['value', 'class', 'style']
    });
  });
};

// Función para mostrar un tooltip temporal
const showTempTooltip = (
  element: HTMLElement, 
  message: string, 
  title: string,
  onNext: () => void,
  waitForActionConfig?: { selector: string; expectedValue?: string },
  placement: string = 'bottom'
): Promise<void> => {
  return new Promise((resolve) => {
    // Crear tooltip
    const tooltip = document.createElement('div');
    tooltip.className = 'temp-tour-tooltip';
    tooltip.innerHTML = `
      <div class="temp-tour-tooltip-content">
        <div class="temp-tour-tooltip-title">${title}</div>
        <div class="temp-tour-tooltip-message">${message}</div>
        <button class="temp-tour-tooltip-next">Siguiente →</button>
      </div>
      <div class="temp-tour-tooltip-arrow"></div>
    `;

    // Agregar clase según la posición
    tooltip.classList.add(`temp-tour-tooltip-${placement}`);

    // Agregar al DOM para poder medir
    document.body.appendChild(tooltip);

    // Obtener dimensiones después de agregar
    const tooltipRect = tooltip.getBoundingClientRect();
    const elementRect = element.getBoundingClientRect();

    // Posicionar según placement
    tooltip.style.position = 'absolute';
    tooltip.style.zIndex = '10000';

    switch (placement) {
      case 'top':       
        // Calcular posición top: encima del elemento
        let topPosition = elementRect.top + window.scrollY - tooltipRect.height - 10;
        
        // Si el tooltip se sale por arriba, ponerlo abajo mejor
        if (topPosition < 0) {
          topPosition = elementRect.bottom + window.scrollY + 10;
        }
        tooltip.style.top = `${topPosition}px`;
        tooltip.style.left = `${elementRect.left + window.scrollX + (elementRect.width / 2)}px`;
        tooltip.style.transform = 'translateX(-50%)';
        break;
      case 'bottom':
        tooltip.style.top = `${elementRect.bottom + window.scrollY + 10}px`;
        tooltip.style.left = `${elementRect.left + window.scrollX + (elementRect.width / 2)}px`;
        tooltip.style.transform = 'translateX(-50%)';
        break;
      case 'left':
        tooltip.style.top = `${elementRect.top + window.scrollY + (elementRect.height / 2)}px`;
        tooltip.style.right = `${window.innerWidth - elementRect.left + window.scrollX + 10}px`;
        tooltip.style.transform = 'translateY(-50%)';
        break;
      case 'right':
        tooltip.style.top = `${elementRect.top + window.scrollY + (elementRect.height / 2)}px`;
        tooltip.style.left = `${elementRect.right + window.scrollX + 10}px`;
        tooltip.style.transform = 'translateY(-50%)';
        break;
      default:
        tooltip.style.top = `${elementRect.bottom + window.scrollY + 10}px`;
        tooltip.style.left = `${elementRect.left + window.scrollX + (elementRect.width / 2)}px`;
        tooltip.style.transform = 'translateX(-50%)';
    }
    
    // Manejar el botón siguiente
    const nextBtn = tooltip.querySelector('.temp-tour-tooltip-next');
    
    const handleNext = async () => {
      tooltip.remove();
      
      // Si el paso requiere esperar acción, esperar
      if (waitForActionConfig) {
        const actionCompleted = await waitForAction(
          waitForActionConfig.selector,
          waitForActionConfig.expectedValue
        );
        if (!actionCompleted) {
          console.warn('Acción no completada en el tiempo esperado');
        }
      }
      
      onNext();
      resolve();
    };
    
    nextBtn?.addEventListener('click', handleNext);
  });
};

// Función para limpiar todos los tooltips
const clearAllTooltips = () => {
  const tooltips = document.querySelectorAll('.temp-tour-tooltip');
  tooltips.forEach(tooltip => tooltip.remove());
};

// Componente simplificado de tour
const SimpleTour: React.FC<{ steps: Step[]; onFinish: () => void; onSkip: () => void }> = ({ 
  steps, 
  onFinish, 
  onSkip 
}) => {
  const [currentStep, setCurrentStep] = useState(0);
  const [isActive, setIsActive] = useState(true);
  const isRunningRef = useRef(true);
  const isProcessingRef = useRef(false);

  const stopTour = () => {
    isRunningRef.current = false;
    clearAllTooltips();
    setIsActive(false);
    onSkip();
  };

  const runStep = async (stepIndex: number) => {
    if (!isRunningRef.current || stepIndex >= steps.length || isProcessingRef.current) {
      if (stepIndex >= steps.length && isRunningRef.current) {
        clearAllTooltips();
        setIsActive(false);
        onFinish();
      }
      return;
    }

    isProcessingRef.current = true;
    const step = steps[stepIndex];
    let element = document.querySelector(step.target) as HTMLElement;

    // Si el elemento no existe y es un paso que requiere acción (como consultar), esperar
    if (step.waitForAction && !element) {
      // Esperar hasta 10 segundos a que el elemento aparezca
      element = await waitForElement(step.target, 10000) as HTMLElement;
    }

    // Si el elemento no existe pero NO requiere acción (como resultados), seguir esperando
    if (!element && !step.waitForAction) {
      element = await waitForElement(step.target, 20000) as HTMLElement;
    }
    
    if (element) {
      await scrollToElement(step.target);
      
      if (!isRunningRef.current) {
        isProcessingRef.current = false;
        return;
      }
      
      setCurrentStep(stepIndex);
      
      // Configurar waitForAction si es necesario
      const waitConfig = step.waitForAction && step.actionSelector
        ? { selector: step.actionSelector, expectedValue: step.expectedValue }
        : undefined;
      
      await showTempTooltip(
        element, 
        step.content, 
        step.title, 
        () => {
          isProcessingRef.current = false;
          if (isRunningRef.current) {
            runStep(stepIndex + 1);
          }
        },
        waitConfig,
        step.placement
      );
    } else {
      console.warn(`Elemento no encontrado: ${step.target}`);
      isProcessingRef.current = false;
      runStep(stepIndex + 1);
    }
  };

  useEffect(() => {   
    if (isActive && steps.length > 0) {
      // Delay de 0.3 segundos para asegurar que la página cargó
      const timer = setTimeout(() => {
        runStep(0);
      }, 300);
      
      return () => clearTimeout(timer);
    }
    
    return () => {
      clearAllTooltips();
      isRunningRef.current = false;
    };
  }, [isActive, steps]);

  if (!isActive) return null;

  return (
    <div className="simple-tour-overlay">
      <button 
        className="simple-tour-skip" 
        onClick={stopTour}
      >
        Saltar guía ✕
      </button>
      <div className="simple-tour-progress">
        Paso {currentStep + 1} de {steps.length}
      </div>
    </div>
  );
};
// Función para esperar a que un elemento aparezca en el DOM
const waitForElement = (selector: string, timeout: number = 15000): Promise<Element | null> => {
  return new Promise((resolve) => {
    const existingElement = document.querySelector(selector);
    if (existingElement) {
      resolve(existingElement);
      return;
    }
    
    const observer = new MutationObserver(() => {
      const element = document.querySelector(selector);
      if (element) {
        observer.disconnect();
        resolve(element);
      }
    });

    observer.observe(document.body, {
      childList: true,
      subtree: true,
    });

    setTimeout(() => {
      observer.disconnect();
      console.warn(`Timeout: ${selector} no apareció después de ${timeout}ms`);
      resolve(null);
    }, timeout);
  });
};

const Ayuda: React.FC<AyudaProps> = ({ isOpen, onClose, onStartTour }) => {
  const [activeTour, setActiveTour] = useState<{ id: string; steps: Step[] } | null>(null);

  const handleStartTour = (tourId: string) => {
    const tour = tours[tourId];
    if (tour) {
      setActiveTour({ id: tourId, steps: tour.steps });
      onStartTour(tourId);
      onClose();
    }
  };

  const handleFinishTour = () => {
    setActiveTour(null);
  };

  const handleSkipTour = () => {
    setActiveTour(null);
  };

  // Limpiar tooltips al cerrar el modal
  useEffect(() => {
    if (!isOpen && !activeTour) {
      clearAllTooltips();
    }
  }, [isOpen, activeTour]);

  if (!isOpen && !activeTour) return null;

  // Mostrar el tour activo
  if (activeTour) {
    return (
      <SimpleTour
        steps={activeTour.steps}
        onFinish={handleFinishTour}
        onSkip={handleSkipTour}
      />
    );
  }

  // Mostrar el modal de ayuda
  return (
    <div className="ayuda-modal-overlay" onClick={onClose}>
      <div className="ayuda-modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="ayuda-modal-header">
          <h2>Centro de Ayuda</h2>
          <button className="ayuda-modal-close" onClick={onClose}>✕</button>
        </div>
        
        <div className="ayuda-modal-body">
          <p className="ayuda-descripcion">
            Seleccione el proceso que desea aprender. Puede elegir una guía interactiva paso a paso 
            o consultar el manual detallado en PDF.
          </p>
          
          <div className="ayuda-procesos">
            <h3>Procesos disponibles</h3>
            
            {Object.entries(tours).map(([id, tour]) => (
              <div key={id} className="ayuda-proceso-card">
                <div className="proceso-info">
                  <h4>{tour.name}</h4>
                  <p>Aprende a realizar esta tarea de manera guiada o consulta el manual.</p>
                </div>
                <div className="proceso-acciones">
                  <button 
                    className="btn-guia-dinamica"
                    onClick={() => handleStartTour(id)}
                  >
                    Guía dinámica
                  </button>
                  <button 
                    className="btn-manual"
                    onClick={() => window.open('/manuales/consultar-productos.pdf', '_blank')}
                  >
                    Ver manual
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
        
        <div className="ayuda-modal-footer">
          <p className="ayuda-nota">
            💡 La guía dinámica lo llevará a la página correspondiente y le mostrará los pasos a seguir.
            <br />
            Para avanzar al siguiente paso, primero realice la acción indicada y luego haga clic en "Siguiente".
          </p>
        </div>
      </div>
    </div>
  );
};

export default Ayuda;