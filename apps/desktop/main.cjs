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
let speechProc = null;
let speechReady = false;
let speechBuffer = "";
let speechState = { wakeEnabled: false, stage: "idle", available: false };

function speechAssets() {
  const pythonBin = path.join(__dirname, ".venv", "bin", "python");
  const scriptPath = path.join(__dirname, "speech", "wake_engine.py");
  const modelDir = path.join(__dirname, "models", "vosk-model-small-tr-0.3");
  const available = fs.existsSync(pythonBin) && fs.existsSync(scriptPath) && fs.existsSync(modelDir);
  return { pythonBin, scriptPath, modelDir, available };
}

function sendSpeechEvent(payload) {
  if (windowRef && !windowRef.isDestroyed()) {
    windowRef.webContents.send("speech:event", payload);
  }
}

function stopSpeechProcess() {
  if (!speechProc) return;
  try {
    speechProc.stdin.write(JSON.stringify({ action: "quit" }) + "\n");
  } catch { /* ignore */ }
  try { speechProc.kill("SIGTERM"); } catch { /* ignore */ }
  speechProc = null;
  speechReady = false;
  speechBuffer = "";
  speechState = { ...speechState, wakeEnabled: false, stage: "idle" };
}

function ensureSpeechProcess() {
  const assets = speechAssets();
  speechState.available = assets.available;
  if (!assets.available) {
    throw new Error("Yerel Türkçe ses modeli henüz hazır değil.");
  }
  if (speechProc && !speechProc.killed) return speechProc;

  speechReady = false;
  speechBuffer = "";
  const child = spawn(assets.pythonBin, [assets.scriptPath], {
    cwd: __dirname,
    env: { ...process.env, ERISTEM_STT_MODEL_DIR: assets.modelDir, PYTHONUNBUFFERED: "1" },
    stdio: ["pipe", "pipe", "pipe"],
  });
  speechProc = child;

  child.stdout.on("data", chunk => {
    speechBuffer += chunk.toString("utf8");
    let newlineIndex;
    while ((newlineIndex = speechBuffer.indexOf("\n")) >= 0) {
      const line = speechBuffer.slice(0, newlineIndex).trim();
      speechBuffer = speechBuffer.slice(newlineIndex + 1);
      if (!line) continue;
      try {
        const msg = JSON.parse(line);
        if (msg.type === "ready") speechReady = true;
        if (msg.type === "state") {
          speechState = {
            ...speechState,
            wakeEnabled: Boolean(msg.wakeEnabled),
            stage: typeof msg.stage === "string" ? msg.stage : "idle",
          };
        }
        sendSpeechEvent(msg);
      } catch { /* ignore malformed line */ }
    }
  });

  child.stderr.on("data", chunk => {
    const text = chunk.toString("utf8").trim();
    if (text) sendSpeechEvent({ type: "log", message: text });
  });

  child.on("exit", () => {
    if (speechProc === child) {
      speechProc = null;
      speechReady = false;
      speechState = { ...speechState, wakeEnabled: false, stage: "idle" };
      sendSpeechEvent({ type: "state", wakeEnabled: false, stage: "idle" });
    }
  });

  return child;
}

function sendSpeechAction(actionObj) {
  const child = ensureSpeechProcess();
  if (child.stdin.writable) {
    child.stdin.write(JSON.stringify(actionObj) + "\n");
  }
}

function isTrustedWebFrame(event) {
  const url = event?.senderFrame?.url || event?.sender?.getURL?.() || "";
  return url.startsWith("http://127.0.0.1:5173/");
}

function projectRoot() {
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
    await windowRef?.webContents.session.clearCache();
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
  session.defaultSession.setPermissionCheckHandler((_webContents, permission, requestingOrigin) =>
    permission === "media" && trustedOrigin(requestingOrigin));
  session.defaultSession.setPermissionRequestHandler((webContents, permission, callback, details) =>
    callback(permission === "media" && trustedOrigin(webContents.getURL()) && allowsAudioOnly(details)));
}

function postLocalOllama(bodyObj, timeoutMs = 5_000, pathname = "/v1/chat/completions") {
  return new Promise((resolve) => {
    const data = Buffer.from(JSON.stringify(bodyObj), "utf8");
    const req = http.request({
      hostname: "127.0.0.1",
      port: 11434,
      path: pathname,
      method: "POST",
      timeout: timeoutMs,
      headers: {
        "Content-Type": "application/json",
        "Content-Length": data.length,
      },
    }, res => {
      let raw = "";
      res.setEncoding("utf8");
      res.on("data", chunk => { raw += chunk; });
      res.on("end", () => {
        if (res.statusCode !== 200) return resolve(null);
        try { resolve(JSON.parse(raw)); } catch { resolve(null); }
      });
    });
    req.on("error", () => resolve(null));
    req.on("timeout", () => { req.destroy(); resolve(null); });
    req.write(data);
    req.end();
  });
}

const intentLlm = require("./intent_llm.cjs");

let intentProc = null;
let intentReady = false;
let intentSeq = 0;
const intentPending = new Map();

function startOnnxIntentWorker() {
  if (intentProc) return true;
  const pythonBin = path.join(__dirname, ".venv", "bin", "python");
  const scriptPath = path.join(__dirname, "speech", "intent_onnx.py");
  const modelPath = path.join(__dirname, "models", "intent-router", "model_int8.onnx");
  if (!fs.existsSync(pythonBin) || !fs.existsSync(scriptPath) || !fs.existsSync(modelPath)) {
    return false;
  }
  intentProc = spawn(pythonBin, ["-u", scriptPath], {
    stdio: ["pipe", "pipe", "ignore"],
    env: { ...process.env, PYTHONUNBUFFERED: "1" },
  });
  let buf = "";
  intentProc.stdout.setEncoding("utf8");
  intentProc.stdout.on("data", chunk => {
    buf += chunk;
    let idx;
    while ((idx = buf.indexOf("\n")) >= 0) {
      const line = buf.slice(0, idx).trim();
      buf = buf.slice(idx + 1);
      if (!line) continue;
      try {
        const msg = JSON.parse(line);
        if (msg.type === "ready") {
          intentReady = true;
          continue;
        }
        if (msg.id && intentPending.has(msg.id)) {
          const resolver = intentPending.get(msg.id);
          intentPending.delete(msg.id);
          resolver(msg);
        }
      } catch { /* ignore malformed stdout line */ }
    }
  });
  intentProc.on("exit", () => {
    intentProc = null;
    intentReady = false;
    for (const resolver of intentPending.values()) resolver(null);
    intentPending.clear();
  });
  return true;
}

function stopOnnxIntentWorker() {
  if (!intentProc) return;
  try { intentProc.kill(); } catch { /* already stopped */ }
  intentProc = null;
  intentReady = false;
}

function resolveOnnxIntent(payload, timeoutMs = 1_200) {
  if (!startOnnxIntentWorker() || !intentProc || !intentProc.stdin || !intentProc.stdin.writable) {
    return Promise.resolve(null);
  }
  return new Promise(resolve => {
    const id = ++intentSeq;
    const timer = setTimeout(() => {
      if (intentPending.has(id)) {
        intentPending.delete(id);
        resolve(null);
      }
    }, timeoutMs);
    intentPending.set(id, result => {
      clearTimeout(timer);
      resolve(result);
    });
    try {
      intentProc.stdin.write(JSON.stringify({ id, ...payload }) + "\n");
    } catch {
      clearTimeout(timer);
      intentPending.delete(id);
      resolve(null);
    }
  });
}

// Schema-constrained local LLM fallback (only used if ONNX INT8 model is not present).
async function resolveLocalOllamaIntent(payload) {
  const model = process.env.ERISTEM_LOCAL_INTENT_MODEL || intentLlm.DEFAULT_MODEL;
  const request = intentLlm.buildOllamaRequest(payload, model);
  if (!request) return { matched: false, intent: null, provider: "none" };
  const started = Date.now();
  const data = await postLocalOllama(request, 2_800, "/api/chat");
  const result = intentLlm.parseOllamaIntent(data, payload);
  return { ...result, provider: "local_ollama_schema", latency_ms: Date.now() - started };
}

app.commandLine.appendSwitch("autoplay-policy", "no-user-gesture-required");
app.whenReady().then(() => {
  // Prefer ultra-fast local BERTurk ONNX INT8 (~34 ms CPU); only warm Ollama if ONNX model is absent.
  if (!startOnnxIntentWorker()) {
    void postLocalOllama({
      model: process.env.ERISTEM_LOCAL_INTENT_MODEL || "qwen2.5:1.5b",
      max_tokens: 4,
      messages: [{ role: "user", content: "hi" }],
    }, 15_000);
  }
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

  ipcMain.handle("speech:status", event => {
    if (!isTrustedWebFrame(event)) return { available: false, wakeEnabled: false, stage: "idle", ready: false };
    const assets = speechAssets();
    return { ...speechState, available: assets.available, ready: speechReady };
  });
  ipcMain.handle("speech:start-wake", event => {
    if (!isTrustedWebFrame(event)) return { ok: false, error: "yetkisiz" };
    try {
      sendSpeechAction({ action: "start_wake" });
      return { ok: true };
    } catch (error) {
      return { ok: false, error: error instanceof Error ? error.message : "Ses motoru başlatılamadı." };
    }
  });
  ipcMain.handle("speech:stop-wake", event => {
    if (!isTrustedWebFrame(event)) return { ok: false };
    if (speechProc) sendSpeechAction({ action: "stop_wake" });
    return { ok: true };
  });
  ipcMain.handle("speech:listen-once", event => {
    if (!isTrustedWebFrame(event)) return { ok: false, error: "yetkisiz" };
    try {
      sendSpeechAction({ action: "listen_once" });
      return { ok: true };
    } catch (error) {
      return { ok: false, error: error instanceof Error ? error.message : "Ses motoru başlatılamadı." };
    }
  });
  ipcMain.handle("speech:set-muted", (event, muted) => {
    if (!isTrustedWebFrame(event)) return { ok: false };
    if (speechProc) sendSpeechAction({ action: "set_muted", muted: Boolean(muted) });
    return { ok: true };
  });
  ipcMain.handle("speech:resolve-intent", async (event, payload) => {
    if (!isTrustedWebFrame(event)) return { matched: false, intent: null, provider: "none" };
    const onnxRes = await resolveOnnxIntent(payload);
    if (onnxRes) return onnxRes;
    return await resolveLocalOllamaIntent(payload);
  });

  createWindow();
  app.on("activate", () => { if (BrowserWindow.getAllWindows().length === 0) createWindow(); });
});

app.on("before-quit", () => { stopSpeechProcess(); stopOnnxIntentWorker(); });
app.on("window-all-closed", () => {
  stopSpeechProcess();
  stopOnnxIntentWorker();
  if (process.platform !== "darwin") app.quit();
});
