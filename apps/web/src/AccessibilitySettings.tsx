import { useEffect, useLayoutEffect, useState } from "react";
import { readSpeechPreferences, saveSpeechPreferences, type SpeechPreferences } from "./speech_preferences";
import { isSoundCuesEnabled, setSoundCuesEnabled } from "./sound_cues";
import { EXPLORE_TOGGLE_EVENT, isExploreAudioEnabled } from "./ExploreSpeech";
import { ACCESSIBILITY_COMMAND_EVENT, SETTINGS_PANEL_EVENT } from "./VoiceCommandPanel";
import {
  VOICE_ASSISTANT_ENABLED_KEY,
  VOICE_ASSISTANT_TOGGLE_EVENT,
  VOICE_WAKE_TOGGLE_EVENT,
  readWakeEnabled,
} from "./VoiceCane";

const KEY = "eristem-accessibility-preferences";
type TextSize = "standard" | "large" | "larger" | "largest";
type Preferences = { textSize: TextSize; highContrast: boolean; darkMode: boolean; reduceMotion: boolean };
const defaults: Preferences = { textSize: "standard", highContrast: false, darkMode: false, reduceMotion: false };
const sizes: TextSize[] = ["standard", "large", "larger", "largest"];

function savedPreferences(): Preferences {
  try {
    const value = JSON.parse(localStorage.getItem(KEY) ?? "null") as Partial<Preferences> | null;
    return {
      textSize: sizes.includes(value?.textSize as TextSize) ? value!.textSize as TextSize : defaults.textSize,
      highContrast: value?.highContrast === true,
      darkMode: value?.darkMode === true,
      reduceMotion: value?.reduceMotion === true,
    };
  } catch { return defaults; }
}

function isVoiceAssistantEnabled(): boolean {
  try { return localStorage.getItem(VOICE_ASSISTANT_ENABLED_KEY) !== "off"; } catch { return true; }
}

export function AccessibilitySettings() {
  const [preferences, setPreferences] = useState(savedPreferences);
  const [speechPreferences, setSpeechPreferences] = useState<SpeechPreferences>(readSpeechPreferences);
  const [exploreEnabled, setExploreEnabled] = useState<boolean>(isExploreAudioEnabled);
  const [soundCues, setSoundCues] = useState<boolean>(isSoundCuesEnabled);
  const [voiceAssistant, setVoiceAssistant] = useState<boolean>(isVoiceAssistantEnabled);
  const [wakeWord, setWakeWord] = useState<boolean>(readWakeEnabled);
  const [notice, setNotice] = useState("");
  const [panelOpen, setPanelOpen] = useState(false);

  useLayoutEffect(() => {
    const root = document.documentElement;
    root.dataset.textSize = preferences.textSize;
    root.dataset.contrast = preferences.highContrast ? "high" : "standard";
    root.dataset.theme = preferences.darkMode ? "dark" : "light";
    root.dataset.motion = preferences.reduceMotion ? "reduced" : "standard";
    try { localStorage.setItem(KEY, JSON.stringify(preferences)); } catch { /* storage may be unavailable */ }
  }, [preferences]);

  useEffect(() => {
    const onPanel = (event: Event) => {
      const open = (event as CustomEvent<{ open?: boolean }>).detail?.open;
      if (typeof open === "boolean") setPanelOpen(open);
    };
    window.addEventListener(SETTINGS_PANEL_EVENT, onPanel);
    return () => window.removeEventListener(SETTINGS_PANEL_EVENT, onPanel);
  }, []);

  useEffect(() => {
    const onVoiceSetting = (event: Event) => {
      const kind = (event as CustomEvent<{ kind?: string }>).detail?.kind;
      if (kind === "text_larger") {
        setPreferences(prev => {
          const nextIdx = Math.min(sizes.length - 1, sizes.indexOf(prev.textSize) + 1);
          return { ...prev, textSize: sizes[nextIdx] };
        });
        setNotice("Yazı boyutu büyütüldü.");
      } else if (kind === "text_smaller") {
        setPreferences(prev => {
          const nextIdx = Math.max(0, sizes.indexOf(prev.textSize) - 1);
          return { ...prev, textSize: sizes[nextIdx] };
        });
        setNotice("Yazı boyutu küçültüldü.");
      } else if (kind === "toggle_dark") {
        setPreferences(prev => ({ ...prev, darkMode: !prev.darkMode }));
        setNotice("Karanlık mod değiştirildi.");
      } else if (kind === "toggle_contrast") {
        setPreferences(prev => ({ ...prev, highContrast: !prev.highContrast }));
        setNotice("Yüksek kontrast değiştirildi.");
      }
    };
    window.addEventListener(ACCESSIBILITY_COMMAND_EVENT, onVoiceSetting);
    return () => window.removeEventListener(ACCESSIBILITY_COMMAND_EVENT, onVoiceSetting);
  }, []);

  const change = (next: Preferences, message: string) => { setPreferences(next); setNotice(message); };
  const changeSpeech = (next: SpeechPreferences, message: string) => {
    setSpeechPreferences(next);
    setNotice(saveSpeechPreferences(next) ? message : "Ayar değişti; bu tarayıcıda kaydedilemedi.");
  };
  const toggleSoundCues = (enabled: boolean) => {
    setSoundCues(enabled);
    setSoundCuesEnabled(enabled);
    setNotice(enabled ? "Sesli bildirim tonları açıldı." : "Sesli bildirim tonları kapatıldı.");
  };
  const toggleExplore = (enabled: boolean) => {
    setExploreEnabled(enabled);
    window.dispatchEvent(new CustomEvent(EXPLORE_TOGGLE_EVENT, { detail: { enabled } }));
    setNotice(enabled ? "Otomatik sesli rehber açıldı." : "Otomatik sesli rehber kapatıldı.");
  };
  const toggleVoiceAssistant = (enabled: boolean) => {
    setVoiceAssistant(enabled);
    window.dispatchEvent(new CustomEvent(VOICE_ASSISTANT_TOGGLE_EVENT, { detail: { enabled } }));
    setNotice(enabled ? "Sesli ilerleme asistanı açıldı." : "Sesli ilerleme asistanı kapatıldı. Yeniden açmak için Alt+Y kullanabilirsiniz.");
  };
  const toggleWakeWord = (enabled: boolean) => {
    setWakeWord(enabled);
    window.dispatchEvent(new CustomEvent(VOICE_WAKE_TOGGLE_EVENT, { detail: { enabled } }));
    setNotice(enabled ? "Sürekli uyandırma sözcüğü ('Eriş') açıldı." : "Sürekli uyandırma sözcüğü kapatıldı.");
  };

  return <aside className="accessibility-settings" aria-label="Erişilebilirlik tercihleri">
    <details open={panelOpen} onToggle={event => setPanelOpen(event.currentTarget.open)}><summary aria-label="Erişilebilirlik ayarları">Ayarlar</summary>
      <div className="accessibility-settings-panel">
        <p className="eyebrow">GÖRÜNÜM VE ERİŞİM</p>
        <label htmlFor="accessibility-text-size">Yazı boyutu</label>
        <select id="accessibility-text-size" value={preferences.textSize} onChange={event => {
          const textSize = event.target.value as TextSize;
          change({ ...preferences, textSize }, "Yazı boyutu değiştirildi.");
        }}><option value="standard">Standart</option><option value="large">Büyük</option><option value="larger">Daha büyük</option><option value="largest">Çok büyük</option></select>
        <label className="accessibility-check"><input type="checkbox" checked={preferences.highContrast} onChange={event => change({ ...preferences, highContrast: event.target.checked }, event.target.checked ? "Yüksek kontrast açıldı." : "Yüksek kontrast kapatıldı.")} /> Yüksek kontrast</label>
        <label className="accessibility-check"><input type="checkbox" checked={preferences.darkMode} onChange={event => change({ ...preferences, darkMode: event.target.checked }, event.target.checked ? "Karanlık mod açıldı." : "Aydınlık moda dönüldü.")} /> Karanlık mod</label>
        <label className="accessibility-check"><input type="checkbox" checked={preferences.reduceMotion} onChange={event => change({ ...preferences, reduceMotion: event.target.checked }, event.target.checked ? "Hareket azaltıldı." : "Hareket ayarı normale döndü.")} /> Hareketi azalt</label>
        <label className="accessibility-check"><input type="checkbox" checked={soundCues} onChange={event => toggleSoundCues(event.target.checked)} /> Sesli bildirim tonları</label>
        <label className="accessibility-check"><input type="checkbox" checked={voiceAssistant} onChange={event => toggleVoiceAssistant(event.target.checked)} /> Sesli ilerleme asistanı</label>
        <label className="accessibility-check"><input type="checkbox" checked={wakeWord} onChange={event => toggleWakeWord(event.target.checked)} /> Sürekli uyandırma sözcüğü (“Eriş” — yalnız masaüstü)</label>
        <fieldset className="speech-preferences">
          <legend>Sesli rehber ayarları</legend>
          <label className="accessibility-check"><input type="checkbox" checked={exploreEnabled} onChange={event => toggleExplore(event.target.checked)} /> Otomatik sesli rehber (ekran ve odak okuma)</label>
          <label className="accessibility-check"><input type="checkbox" checked={speechPreferences.interfaceNavigation} onChange={event => changeSpeech({ ...speechPreferences, interfaceNavigation: event.target.checked }, event.target.checked ? "Düğme duyuruları açıldı." : "Düğme duyuruları kapatıldı.")} /> Düğme ve alanları söyle</label>
          <label className="accessibility-check"><input type="checkbox" checked={speechPreferences.pageAnnouncements} onChange={event => changeSpeech({ ...speechPreferences, pageAnnouncements: event.target.checked }, event.target.checked ? "Ekran duyuruları açıldı." : "Ekran duyuruları kapatıldı.")} /> Ekran açılışlarını söyle</label>
          <label className="accessibility-check"><input type="checkbox" checked={speechPreferences.selectedContent} onChange={event => changeSpeech({ ...speechPreferences, selectedContent: event.target.checked }, event.target.checked ? "Bölüm okutma açıldı." : "Bölüm okutma kapatıldı.")} /> Seçili bölümü seslendir</label>
        </fieldset>
        <details className="accessibility-help"><summary>Klavye kısayolları</summary><ul>
          <li><kbd>Alt</kbd>+<kbd>R</kbd> Soruyu / bölümü seslendir</li>
          <li><kbd>Alt</kbd>+<kbd>X</kbd> Sesi hemen durdur</li>
          <li><kbd>Alt</kbd>+<kbd>S</kbd> Tüm şıkları sırayla oku</li>
          <li><kbd>Alt</kbd>+<kbd>1</kbd>…<kbd>5</kbd> A–E şıkkını seç</li>
          <li><kbd>Alt</kbd>+<kbd>K</kbd> Tarih koçunu aç / kapat</li>
          <li><kbd>Alt</kbd>+<kbd>Y</kbd> Bulunduğun sayfanın ilerleme asistanını aç</li>
          <li><kbd>Alt</kbd>+<kbd>M</kbd> Sesli komut mikrofonu</li>
          <li><kbd>Alt</kbd>+<kbd>U</kbd> Sürekli uyandırmayı (“Eriş”) aç / kapat</li>
          <li>"Asistanı kapat" veya "asistanı aç" diyerek sesli rehberi yönet</li>
          <li><kbd>Alt</kbd>+<kbd>←</kbd> / <kbd>→</kbd> Önceki / sonraki</li>
        </ul></details>
        <p role="status" className="accessibility-settings-status">{notice}</p>
      </div>
    </details>
  </aside>;
}
