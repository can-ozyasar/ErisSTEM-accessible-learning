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

const SAFE_INTENT_KINDS = new Set([
  "open_exam", "open_bank", "open_history", "open_writing", "open_coach",
  "ask_hint", "start_exam", "restart_exam", "back", "where_am_i",
  "read_screen", "repeat_last", "help", "read_selected", "show_choices",
  "stop_audio", "next_question", "previous_question", "next_page",
  "previous_page", "next_unit", "previous_unit", "read_time",
  "explain_answer", "read_summary", "next_wrong", "flag_question",
  "focus_writing", "read_written", "text_larger", "text_smaller",
  "toggle_dark", "toggle_contrast", "read_choice", "select_choice",
  "go_question", "go_page",
]);

function postLocalOllama(bodyObj, timeoutMs = 5_000) {
  return new Promise((resolve) => {
    const data = Buffer.from(JSON.stringify(bodyObj), "utf8");
    const req = http.request({
      hostname: "127.0.0.1",
      port: 11434,
      path: "/v1/chat/completions",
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

async function resolveLocalOllamaIntent(payload) {
  const transcript = typeof payload?.transcript === "string" ? payload.transcript.trim().slice(0, 240) : "";
  if (!transcript) return { matched: false, intent: null, provider: "none" };
  const model = process.env.ERISTEM_LOCAL_INTENT_MODEL || "qwen2.5:1.5b";
  const systemPrompt = [
    "ErişSTEM görme engelli öğrenci uygulamasının Türkçe sesli komut yönlendiricisisin.",
    "Yalnızca geçerli JSON nesnesi döndür: {\"kind\":\"<kod_veya_none>\",\"label\":\"A|B|C|D|E\",\"number\":1,\"reply\":\"\"}.",
    "Konuşma tanıma (STT) küçük harf/kelime hatası yapabilir ('döneme'->'deneme', 'koç ve'->'koçla').",
    "Kodlar:",
    "- open_exam: deneme veya sınav çözmek, kendini test etmek / ölçmek",
    "- open_bank: soru bankasını açmak, tekil soru çözmek",
    "- open_history: tarih kitabı veya konu anlatımı okumak",
    "- open_writing: not almak, yazmak, Braille",
    "- back: ana menüye, başa veya geri dönmek",
    "- start_exam: seçili denemeyi / sınavı başlatmak",
    "- where_am_i: hangi sayfada / ekranda olduğunu sormak",
    "- read_selected: soruyu veya metni okumak",
    "- show_choices: şıkları veya seçenekleri okumak",
    "- next_question / previous_question: sonraki / önceki soruya geçmek",
    "- open_coach: koçla çözmek, yardım/açıklama istemek",
    "- text_larger: yazılar küçükse veya büyütmek isterse",
    "- text_smaller: yazılar büyükse veya küçültmek isterse",
    "- toggle_dark: karanlık / gece modu",
    "- stop_audio: okumayı durdurmak, susturmak",
    "- select_choice / read_choice: şık seçmek veya okumak (label: A..E)",
    "- go_question: numaralı soruya gitmek (number: 1..120)",
    "Örnekler:",
    "\"yazılar çok küçük okuyamıyorum\" -> {\"kind\":\"text_larger\"}",
    "\"tarih bilgimi ölçmek istiyorum\" -> {\"kind\":\"open_exam\"}",
    "\"döneme çözme lazım\" -> {\"kind\":\"open_exam\"}",
    "\"ana menüye geri gitmek istiyorum\" -> {\"kind\":\"back\"}",
    "Hiçbirine uymuyorsa kind='none' ver ve reply alanına 1 kısa, sade Türkçe yönlendirme cümlesi yaz.",
  ].join("\n");

  const data = await postLocalOllama({
    model,
    temperature: 0.0,
    max_tokens: 48,
    response_format: { type: "json_object" },
    messages: [
      { role: "system", content: systemPrompt },
      { role: "user", content: `Ekran: ${payload?.screen_id || "unknown"}\nÖğrenci: "${transcript}"` },
    ],
  }, 5_000);

  const content = data?.choices?.[0]?.message?.content;
  if (typeof content !== "string" || !content.trim()) {
    return { matched: false, intent: null, provider: "none" };
  }
  let parsed = null;
  try { parsed = JSON.parse(content); } catch {
    const start = content.indexOf("{");
    const end = content.lastIndexOf("}");
    if (start >= 0 && end > start) {
      try { parsed = JSON.parse(content.slice(start, end + 1)); } catch { parsed = null; }
    }
  }
  if (!parsed || typeof parsed !== "object") return { matched: false, intent: null, provider: "local_ollama" };
  const kind = String(parsed.kind || "").trim();
  const reply = typeof parsed.reply === "string" && parsed.reply.trim() ? parsed.reply.trim().slice(0, 200) : null;
  if (!kind || kind === "none" || !SAFE_INTENT_KINDS.has(kind)) {
    return { matched: false, intent: null, spoken_reply: reply, provider: "local_ollama" };
  }
  if (kind === "read_choice" || kind === "select_choice") {
    const label = String(parsed.label || "").trim().toUpperCase();
    if (!["A", "B", "C", "D", "E"].includes(label)) return { matched: false, intent: null, spoken_reply: reply, provider: "local_ollama" };
    return { matched: true, intent: { kind, label }, provider: "local_ollama" };
  }
  if (kind === "go_question" || kind === "go_page") {
    const num = Number(parsed.number);
    const max = kind === "go_question" ? 120 : 300;
    if (!Number.isInteger(num) || num < 1 || num > max) return { matched: false, intent: null, spoken_reply: reply, provider: "local_ollama" };
    return { matched: true, intent: { kind, number: num }, provider: "local_ollama" };
  }
  return { matched: true, intent: { kind }, provider: "local_ollama" };
}

app.commandLine.appendSwitch("autoplay-policy", "no-user-gesture-required");
app.whenReady().then(() => {
  // Warm up local Ollama small router in background so first voice fallback is <1s.
  void postLocalOllama({
    model: process.env.ERISTEM_LOCAL_INTENT_MODEL || "qwen2.5:1.5b",
    max_tokens: 4,
    messages: [{ role: "user", content: "hi" }],
  }, 15_000);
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
    return await resolveLocalOllamaIntent(payload);
  });

  createWindow();
  app.on("activate", () => { if (BrowserWindow.getAllWindows().length === 0) createWindow(); });
});

app.on("before-quit", () => { stopSpeechProcess(); });
app.on("window-all-closed", () => {
  stopSpeechProcess();
  if (process.platform !== "darwin") app.quit();
});
