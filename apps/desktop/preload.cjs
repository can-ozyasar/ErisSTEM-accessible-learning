"use strict";

const { contextBridge, ipcRenderer } = require("electron");

// Narrow bridge only: no Node, filesystem, Docker or arbitrary shell access.
contextBridge.exposeInMainWorld("eristemDesktop", {
  retry: () => ipcRenderer.invoke("pilot:retry"),
  chooseProject: () => ipcRenderer.invoke("pilot:choose-project"),
  onStatus: callback => {
    const listener = (_event, status) => callback(status);
    ipcRenderer.on("pilot:status", listener);
    return () => ipcRenderer.removeListener("pilot:status", listener);
  },
  speech: {
    status: () => ipcRenderer.invoke("speech:status"),
    startWake: () => ipcRenderer.invoke("speech:start-wake"),
    stopWake: () => ipcRenderer.invoke("speech:stop-wake"),
    listenOnce: () => ipcRenderer.invoke("speech:listen-once"),
    setMuted: muted => ipcRenderer.invoke("speech:set-muted", Boolean(muted)),
    resolveIntent: payload => ipcRenderer.invoke("speech:resolve-intent", payload),
    onEvent: callback => {
      const listener = (_event, payload) => callback(payload);
      ipcRenderer.on("speech:event", listener);
      return () => ipcRenderer.removeListener("speech:event", listener);
    },
  },
});
