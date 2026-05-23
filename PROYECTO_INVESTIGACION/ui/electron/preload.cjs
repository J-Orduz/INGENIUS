const { contextBridge, ipcRenderer } = require('electron');

// Exponer API segura al renderer
contextBridge.exposeInMainWorld('electron', {
  selectFolder: async () => {
    const result = await ipcRenderer.invoke('dialog:select-folder');
    return result;
  },
  abrirManual: () => ipcRenderer.send('abrir-manual')
});