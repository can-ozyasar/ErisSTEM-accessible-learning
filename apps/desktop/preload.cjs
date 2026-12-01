"use strict";

const { contextBridge, ipcRenderer } = require("electron");

// The loading view gets one narrow capability only. The learner-facing React
// application does not receive Node, filesystem, Docker or process access.
contextBridge.exposeInMainWorld("eristemDesktop", {
  retry: () => ipcRenderer.invoke("pilot:retry"),
  chooseProject: () => ipcRenderer.invoke("pilot:choose-project"),
  onStatus: callback => {
    const listener = (_event, status) => callback(status);
    ipcRenderer.on("pilot:status", listener);
    return () => ipcRenderer.removeListener("pilot:status", listener);
  },
});
