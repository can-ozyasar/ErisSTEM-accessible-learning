"use strict";

const { app, BrowserWindow, dialog, ipcMain, session } = require("electron");
const { spawn } = require("node:child_process");
const fs = require("node:fs");
const http = require("node:http");
const path = require("node:path");

const APP_URL = "http://127.0.0.1:5173/";
const HEALTH_URL = "http://127.0.0.1:5173/api/openapi.json";
const BOOT_TIMEOUT_MS = 190_000;
let windowRef = null;
let starting = null;

function projectRoot() {
  // A packaged desktop application must never search the whole disk or execute
  // a user-supplied command. Its only configurable value is a project folder
  // containing ErişSTEM's checked-in launcher.
  const configPath = path.join(app.getPath("userData"), "pilot.json");
  let savedRoot = "";
  try { savedRoot = JSON.parse(fs.readFileSync(configPath, "utf8")).projectRoot || ""; } catch { /* first start */ }
  const configured = process.env.ERISTEM_PROJECT_ROOT || savedRoot;
  const developmentRoot = path.resolve(__dirname, "../..");
  const root = path.resolve(configured || developmentRoot);
  const launcher = path.join(root, "baslat.sh");
  if (!fs.existsSync(launcher) || !fs.statSync(launcher).isFile()) {
    throw new Error("ErişSTEM proje kökü bulunamadı. ERISTEM_PROJECT_ROOT ayarını kontrol edin.");
  }
  return { root, launcher };
}

function saveProjectRoot(root) {
  const configPath = path.join(app.getPath("userData"), "pilot.json");
  fs.mkdirSync(path.dirname(configPath), { recursive: true });
  fs.writeFileSync(configPath, JSON.stringify({ projectRoot: root }, null, 2), { mode: 0o600 });
}

function sendStatus(message, retry = false) {
  windowRef?.webContents.send("pilot:status", { message, retry });
}

function requestOk(url) {
  return new Promise(resolve => {
    const request = http.get(url, { timeout: 3_000 }, response => {
      response.resume();
      resolve(response.statusCode >= 200 && response.statusCode < 400);
    });
    request.on("error", () => resolve(false));
    request.on("timeout", () => { request.destroy(); resolve(false); });
  });
}

async function waitForHealth() {
  const deadline = Date.now() + BOOT_TIMEOUT_MS;
  while (Date.now() < deadline) {
    if (await requestOk(HEALTH_URL)) return;
    await new Promise(resolve => setTimeout(resolve, 1_000));
  }
  throw new Error("Yerel servisler zamanında hazır olmadı. Docker'ın çalıştığını kontrol edin.");
}

function startPilot() {
  if (starting) return starting;
  starting = (async () => {
    if (await requestOk(HEALTH_URL)) return;
    const { root, launcher } = projectRoot();
    sendStatus("Yerel öğrenme hizmetleri hazırlanıyor. Bu ilk açılışta birkaç dakika sürebilir.");
    await new Promise((resolve, reject) => {
      const child = spawn("bash", [launcher, "baslat"], {
        cwd: root,
        env: process.env,
        stdio: ["ignore", "pipe", "pipe"],
      });
      let output = "";
      const collect = chunk => { output = `${output}${chunk}`.slice(-2_000); };
      child.stdout.on("data", collect);
      child.stderr.on("data", collect);
      child.on("error", error => reject(error));
      child.on("exit", code => code === 0 ? resolve() : reject(new Error(output || `Başlatıcı ${code} koduyla kapandı.`)));
    });
    sendStatus("ErişSTEM hazır olup olmadığı denetleniyor.");
    await waitForHealth();
  })().finally(() => { starting = null; });
  return starting;
}

async function startAndOpen() {
  try {
    await startPilot();
    sendStatus("ErişSTEM hazır.");
    await windowRef?.loadURL(APP_URL);
  } catch (error) {
    sendStatus(error instanceof Error ? error.message : "Masaüstü uygulaması başlatılamadı.", true);
  }
}

function createWindow() {
  windowRef = new BrowserWindow({
    width: 1280,
    height: 840,
    minWidth: 900,
    minHeight: 620,
    title: "ErişSTEM",
    webPreferences: {
      preload: path.join(__dirname, "preload.cjs"),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
      webSecurity: true,
    },
  });
  windowRef.setMenuBarVisibility(false);
  windowRef.loadFile(path.join(__dirname, "ui", "loading.html"));
  windowRef.webContents.setWindowOpenHandler(() => ({ action: "deny" }));
  windowRef.webContents.on("will-navigate", (event, url) => {
    if (!url.startsWith("http://127.0.0.1:5173/") && !url.startsWith("file:")) event.preventDefault();
  });
  void startAndOpen();
}

function configurePermissions() {
  const trustedOrigin = url => url.startsWith("http://127.0.0.1:5173/");
  const allowsAudioOnly = details => Array.isArray(details.mediaTypes)
    && details.mediaTypes.includes("audio") && !details.mediaTypes.includes("video");
  session.defaultSession.setPermissionCheckHandler((_webContents, permission, requestingOrigin, details) =>
    permission === "media" && trustedOrigin(requestingOrigin));
  session.defaultSession.setPermissionRequestHandler((webContents, permission, callback, details) =>
    callback(permission === "media" && trustedOrigin(webContents.getURL()) && allowsAudioOnly(details)));
}

app.commandLine.appendSwitch("autoplay-policy", "user-gesture-required");
app.whenReady().then(() => {
  configurePermissions();
  ipcMain.handle("pilot:retry", async () => { await startAndOpen(); });
  ipcMain.handle("pilot:choose-project", async () => {
    const result = await dialog.showOpenDialog(windowRef, {
      title: "ErişSTEM proje klasörünü seçin",
      properties: ["openDirectory"],
    });
    if (result.canceled || !result.filePaths[0]) return false;
    const selected = path.resolve(result.filePaths[0]);
    const launcher = path.join(selected, "baslat.sh");
    if (!fs.existsSync(launcher) || !fs.statSync(launcher).isFile()) {
      sendStatus("Seçilen klasörde baslat.sh bulunamadı. ErişSTEM proje kökünü seçin.", true);
      return false;
    }
    saveProjectRoot(selected);
    await startAndOpen();
    return true;
  });
  createWindow();
  app.on("activate", () => { if (BrowserWindow.getAllWindows().length === 0) createWindow(); });
});
app.on("window-all-closed", () => { if (process.platform !== "darwin") app.quit(); });
