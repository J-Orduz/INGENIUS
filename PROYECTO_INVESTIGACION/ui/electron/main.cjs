const { app, BrowserWindow, ipcMain, dialog, shell } = require('electron');
const path = require('path');
const BackendManager = require('./backendManager');

app.name = 'Ingenius';

let mainWindow = null;
let backendManager = null;

const createWindow = async () => {
  // Iniciar backend
  backendManager = new BackendManager();
  
  try {
    await backendManager.start();
    console.log('Backend iniciado correctamente');
  } catch (error) {
    console.error('Error iniciando backend:', error);
    // Mostrar diálogo de error al usuario
    dialog.showErrorBox(
      'Error al iniciar el servidor',
      `No se pudo iniciar el servidor backend. La aplicación se cerrará.\n\n${error.message}`
    );
    app.quit();
    return;
  }

  const iconPath = app.isPackaged
    ? path.join(process.resourcesPath, 'app.asar', 'public', 'IconoApp.png')
    : path.join(__dirname, '../public/IconoApp.png');

  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    title: 'Ingenius',
    icon: iconPath,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.cjs')
    }
  });

  // Cargar la aplicación
  // En la función createWindow, reemplazar la parte de carga del frontend

  if (process.env.NODE_ENV === 'development') {
    mainWindow.loadURL('http://localhost:5173');
  } else {
    // En producción, el frontend está en la raíz del app.asar
    const indexPath = path.join(__dirname, '../dist/index.html');
    console.log('Cargando frontend desde:', indexPath);
    
    // Verificar si el archivo existe
    const fs = require('fs');
    if (fs.existsSync(indexPath)) {
      mainWindow.loadFile(indexPath);
    } else {
      console.error('No se encuentra index.html en:', indexPath);
      // Intentar otra ubicación
      const altPath = path.join(process.resourcesPath, 'app.asar', 'dist', 'index.html');
      console.log('Intentando ubicación alternativa:', altPath);
      mainWindow.loadFile(altPath);
    }
  }

  // Manejar enlaces externos
  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    shell.openExternal(url);
    return { action: 'deny' };
  });
};

ipcMain.handle('dialog:select-folder', async () => {
  const result = await dialog.showOpenDialog({
    properties: ['openDirectory']
  });
  return result;
});

ipcMain.on('abrir-manual', () => {
  const isDev = process.env.NODE_ENV === 'development';
  // En desarrollo apunta a public, en producción apunta a la raíz de la app empaquetada
  const rutaManual = isDev
    ? path.join(__dirname, '../public/manuales/ManualDeUsuarioIngenius.pdf')
    : path.join(process.resourcesPath, 'manuales', 'ManualDeUsuarioIngenius.pdf'); 

  console.log('Intentando abrir manual externo en:', rutaManual);

  shell.openPath(rutaManual).catch((err) => {
    console.error('Error al abrir el PDF:', err);
  });
});

app.whenReady().then(() => {
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (backendManager) {
    backendManager.stop();
  }
  if (process.platform !== 'darwin') app.quit();
});

// Manejar cierre de la aplicación
app.on('before-quit', () => {
  if (backendManager) {
    backendManager.stop();
  }
});