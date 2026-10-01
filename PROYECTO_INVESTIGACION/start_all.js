const { spawn } = require('child_process');
const http = require('http');
const path = require('path');

console.log('\x1b[36m%s\x1b[0m', '═══════════════════════════════════════');
console.log('\x1b[36m%s\x1b[0m', '   Iniciando Proyecto Completo   ');
console.log('\x1b[36m%s\x1b[0m', '═══════════════════════════════════════\n');

// Configuración de puertos
const PORTS = {
  FASTAPI: 8000,
  VITE: 5173
};

// Función para esperar que un servicio esté listo
function waitForService(port, serviceName, timeout = 30000) {
  return new Promise((resolve, reject) => {
    const startTime = Date.now();
    
    const checkInterval = setInterval(() => {
      const req = http.get(`http://localhost:${port}`, (res) => {
        if (res.statusCode === 200 || res.statusCode === 404) {
          clearInterval(checkInterval);
          console.log(`✅ ${serviceName} está listo en puerto ${port}`);
          resolve();
        }
      });
      
      req.on('error', () => {
        if (Date.now() - startTime > timeout) {
          clearInterval(checkInterval);
          reject(new Error(`Timeout esperando a ${serviceName} en puerto ${port}`));
        }
      });
      
      req.end();
    }, 1000);
  });
}

// Procesos
let fastapi = null;
let vite = null;
let electron = null;

// Función para cerrar todos los procesos
function killAllProcesses() {
  console.log('\n\x1b[33m→\x1b[0m Cerrando todos los servicios...');
  
  if (electron) {
    electron.kill();
  }
  if (vite) {
    vite.kill();
  }
  if (fastapi) {
    // En Windows, matar el proceso correctamente
    if (process.platform === 'win32') {
      spawn('taskkill', ['/pid', fastapi.pid, '/f', '/t'], { stdio: 'ignore' });
    } else {
      fastapi.kill('SIGTERM');
    }
  }
  
  setTimeout(() => {
    console.log('\x1b[32m✅\x1b[0m Todos los servicios cerrados\n');
    process.exit(0);
  }, 1000);
}

// 1. Iniciar FastAPI
console.log('\x1b[33m→\x1b[0m Iniciando FastAPI (Backend)...');
console.log('\x1b[90m   Puerto: 8000 | Documentación: http://localhost:8000/docs\x1b[0m');

fastapi = spawn('python', ['-m', 'uvicorn', 'backend.main:app', '--reload', '--host', '127.0.0.1', '--port', '8000'], {
  cwd: __dirname,
  shell: true,
  stdio: 'pipe'
});

console.log(`[FastAPI] PID: ${fastapi.pid}`);

fastapi.stdout.on('data', (data) => {
  const output = data.toString();
  // Mostrar información importante de FastAPI
  if (output.includes('Application startup complete') || 
      output.includes('Uvicorn running') ||
      output.includes('ERROR') ||
      output.includes('INFO')) {
    console.log(`[FastAPI] ${output.trim()}`);
  }
});

fastapi.stderr.on('data', (data) => {
  const output = data.toString();
  // Mostrar todo como salida normal, no como error
  if (output.includes('INFO:') || output.includes('WARNING:')) {
    console.log(`[FastAPI] ${output.trim()}`);
  } else if (!output.includes('DeprecationWarning')) {
    console.log(`[FastAPI] ${output.trim()}`);
  }
});

// Esperar a que FastAPI esté listo
setTimeout(() => {
  waitForService(PORTS.FASTAPI, 'FastAPI', 30000)
    .then(() => {
      // 2. Iniciar Vite (React)
      console.log('\n\x1b[33m→\x1b[0m Iniciando Vite (React Frontend)...');
      console.log('\x1b[90m   Puerto: 5173 | URL: http://localhost:5173\x1b[0m');
      
      vite = spawn('npm', ['run', 'dev'], {
        cwd: path.join(__dirname, 'ui'),
        shell: true,
        stdio: 'pipe'
      });
      
      let viteReady = false;
      
      vite.stdout.on('data', (data) => {
        const output = data.toString();
        // Mostrar información de Vite
        if (output.includes('VITE') || output.includes('ready') || output.includes('Local:')) {
          console.log(`[Vite] ${output.trim()}`);
        }
        
        // Detectar cuando Vite está listo
        if (!viteReady && (output.includes('ready') || output.includes('Local:') || output.includes('5173'))) {
          viteReady = true;
          
          // Esperar un poco más y luego lanzar Electron
          setTimeout(() => {
            waitForService(PORTS.VITE, 'Vite', 30000)
              .then(() => {
                // 3. Iniciar Electron
                console.log('\n\x1b[33m→\x1b[0m Iniciando Electron (Escritorio)...');
                console.log('\x1b[90m   La ventana de la aplicación se abrirá automáticamente\x1b[0m\n');
                
                electron = spawn('npm', ['run', 'electron:dev'], {
                  cwd: path.join(__dirname, 'ui'),
                  shell: true,
                  stdio: 'inherit'
                });
                
                electron.on('close', (code) => {
                  console.log(`\n\x1b[31m●\x1b[0m Electron cerró con código ${code}`);
                  killAllProcesses();
                });
                
                electron.on('error', (err) => {
                  console.error(`\x1b[31m[Electron Error]\x1b[0m ${err.message}`);
                });
                
              })
              .catch(err => {
                console.error('\x1b[31m✗\x1b[0m Error:', err.message);
                killAllProcesses();
              });
          }, 2000);
        }
      });
      
      vite.stderr.on('data', (data) => {
        console.error(`\x1b[31m[Vite Error]\x1b[0m ${data.toString()}`);
      });
      
    })
    .catch(err => {
      console.error('\x1b[31m✗\x1b[0m Error iniciando FastAPI:', err.message);
      killAllProcesses();
    });
}, 3000); // Esperar 3 segundos iniciales para que FastAPI se estabilice

// Manejar cierre de la aplicación (Ctrl+C)
process.on('SIGINT', () => {
  console.log('\n\x1b[33m→\x1b[0m Recibida señal SIGINT (Ctrl+C)');
  killAllProcesses();
});

process.on('SIGTERM', () => {
  console.log('\n\x1b[33m→\x1b[0m Recibida señal SIGTERM');
  killAllProcesses();
});

// Manejar errores no capturados
process.on('uncaughtException', (err) => {
  console.error('\x1b[31m✗\x1b[0m Error no capturado:', err.message);
  killAllProcesses();
});