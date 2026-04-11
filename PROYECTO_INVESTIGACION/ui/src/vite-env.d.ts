interface ElectronAPI {
  selectFolder: () => Promise<{
    canceled: boolean;
    filePaths: string[];
  }>;
}

interface Window {
  electron?: ElectronAPI;
}