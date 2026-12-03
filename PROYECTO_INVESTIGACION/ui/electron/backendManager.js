const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');
const http = require('http');

class BackendManager {
  constructor() {
    this.process = null;
    this.isReady = false;
  }

  getBackendPath() {
    if (process.env.NODE_ENV === 'development') {
      return 'python';
    }
    
    // En producción, buscar en múltiples ubicaciones
    const possiblePaths = [
      path.join(process.resourcesPath, 'backend', 'backend.exe'),
      path.join(process.resourcesPath, 'backend.exe'),
      path.join(path.dirname(process.execPath), 'resources', 'backend', 'backend.exe'),
      path.join(process.cwd(), 'backend', 'backend.exe'),
      path.join(path.dirname(process.execPath), 'backend.exe')
    ];
    
    console.log(' Buscando backend.exe en:');
    for (const p of possiblePaths) {
      console.log(`   - ${p}`);
      if (fs.existsSync(p)) {
        console.log(`    Encontrado en: ${p}`);
        return p;
      }
    }
    
    // Listar directorios para depuración
    console.log('Contenido de resourcesPath:', process.resourcesPath);
    if (fs.existsSync(process.resourcesPath)) {
      const files = fs.readdirSync(process.resourcesPath);
      console.log('   Archivos:', files);
    }
    
    return null;
  }

  getBackendArgs() {
    if (process.env.NODE_ENV === 'development') {
      const projectRoot = path.join(__dirname, '../..');
      return ['-m', 'uvicorn', 'backend.main:app', '--host', '127.0.0.1', '--port', '8001', '--app-dir', projectRoot];
    }
    return [];
  }

  getBackendCwd() {
    if (process.env.NODE_ENV === 'development') {
      return path.join(__dirname, '../..');
    }
    const backendPath = this.getBackendPath();
    return backendPath ? path.dirname(backendPath) : process.resourcesPath;
  }

  waitForBackend() {
    return new Promise((resolve, reject) => {
      const startTime = Date.now();
      const timeout = 30000;
      let finished = false;

      const checkInterval = setInterval(() => {
        if (finished) return;

        const req = http.get('http://localhost:8001/health', (res) => {
          if (res.statusCode === 200) {
            finished = true;
            clearInterval(checkInterval);
            console.log('Backend respondiendo correctamente');
            resolve();
          }
        });

        req.on('error', () => {
          if (Date.now() - startTime > timeout) {
            finished = true;
            clearInterval(checkInterval);
            reject(new Error('Timeout esperando al backend'));
          }
        });

        req.end();
      }, 1000);
    });
  }

  start(dirDatos) {
    return new Promise((resolve, reject) => {
      const backendPath = this.getBackendPath();

      if (!backendPath) {
        reject(new Error('No se encontró el backend.exe'));
        return;
      }

      const args = this.getBackendArgs();
      const cwd = this.getBackendCwd();
      let finished = false;

      // En producción el backend no puede escribir en su propia carpeta
      // (temporal _MEIxxxx): se le indica el directorio persistente de datos
      // (imágenes de Configuración, uploads de proyectos/usuarios, paleta).
      const env = { ...process.env };
      if (dirDatos) {
        env.INGENIUS_DATOS_DIR = dirDatos;
      }

      const rejectOnce = (error) => {
        if (!finished) {
          finished = true;
          reject(error);
        }
      };

      console.log('Iniciando backend desde:', backendPath);
      console.log('Directorio de trabajo:', cwd);
      console.log('Argumentos:', args);

      this.process = spawn(backendPath, args, {
        cwd: cwd,
        shell: false,
        stdio: ['ignore', 'pipe', 'pipe'],
        env: env
      });

      this.process.on('error', (error) => {
        console.error('[Backend Spawn Error]:', error);
        rejectOnce(new Error(`Error iniciando backend.exe: ${error.message}`));
      });

      this.process.stdout.on('data', (data) => {
        const output = data.toString();
        console.log(`[Backend]: ${output}`);
      });

      this.process.stderr.on('data', (data) => {
        const message = data.toString();
        console.error(`[Backend Error]: ${message}`);
      });

      this.process.on('exit', (code, signal) => {
        console.log(`Backend cerrado con código: ${code} signal: ${signal}`);
        this.isReady = false;
        if (!finished) {
          rejectOnce(new Error(`Backend.exe se cerró antes de iniciar. código=${code} signal=${signal}`));
        }
      });

      this.waitForBackend()
        .then(() => {
          if (!finished) {
            finished = true;
            this.isReady = true;
            resolve();
          }
        })
        .catch(rejectOnce);
    });
  }

  stop() {
    if (this.process) {
      console.log('Deteniendo backend...');
      if (process.platform === 'win32') {
        const { spawn } = require('child_process');
        spawn('taskkill', ['/pid', this.process.pid, '/f', '/t']);
      } else {
        this.process.kill('SIGTERM');
      }
      this.process = null;
      this.isReady = false;
    }
  }
}

module.exports = BackendManager;