import { useEffect, useLayoutEffect, useState } from "react";
import { AUDIO_CAPTION_EVENT, type AudioCaptionDetail } from "./audio_arbiter";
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
export type DisabilityProfile = "standard" | "blind" | "low-vision" | "dyslexia" | "motor";

type Preferences = {
  profile: DisabilityProfile;
  textSize: TextSize;
  highContrast: boolean;
  darkMode: boolean;
  reduceMotion: boolean;
  liveCaptions: boolean;
};

const defaults: Preferences = {
  profile: "standard",
  textSize: "standard",
  highContrast: false,
  darkMode: false,
  reduceMotion: false,
  liveCaptions: false,
};

const sizes: TextSize[] = ["standard", "large", "larger", "largest"];
const profiles: DisabilityProfile[] = ["standard", "blind", "low-vision", "dyslexia", "motor"];

const PROFILE_META: Record<DisabilityProfile, { label: string; desc: string }> = {
  standard: { label: "Standart Stüdyo", desc: "Dengeli, sade ve yüksek okunabilirlikli görünüm" },
  blind: { label: "Görme Engelli (Ses & Sabit Konum)", desc: "Tam sesli rehber, sabit köşe tuşları, sıfır dikkat dağıtıcı" },
  "low-vision": { label: "Az Gören (Yüksek Kontrast & Büyük)", desc: "Parlama yapmayan koyu zemin, AAA kontrast, büyük yazı" },
  dyslexia: { label: "Disleksi & Okuma Kolaylığı", desc: "Sıcak krem zemin, geniş harf/satır aralığı, rahat odak" },
  motor: { label: "Motor & Tek Tuş Kolaylığı", desc: "Geniş aralıklı büyük hedefler + Boşluk tuşuyla tek tuş tarama" },
};

function savedPreferences(): Preferences {
  try {
    const value = JSON.parse(localStorage.getItem(KEY) ?? "null") as Partial<Preferences> | null;
    return {
      profile: profiles.includes(value?.profile as DisabilityProfile) ? (value!.profile as DisabilityProfile) : defaults.profile,
      textSize: sizes.includes(value?.textSize as TextSize) ? (value!.textSize as TextSize) : defaults.textSize,
      highContrast: value?.highContrast === true,
      darkMode: value?.darkMode === true,
      reduceMotion: value?.reduceMotion === true,
      liveCaptions: value?.liveCaptions === true,
    };
  } catch {
    return defaults;
  }
}

function isVoiceAssistantEnabled(): boolean {
  try {
    return localStorage.getItem(VOICE_ASSISTANT_ENABLED_KEY) !== "off";
  } catch {
    return true;
  }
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
  const [caption, setCaption] = useState<AudioCaptionDetail>({ active: false, kind: null, text: "" });

  useLayoutEffect(() => {
    const root = document.documentElement;
    root.dataset.profile = preferences.profile;
    root.dataset.textSize = preferences.textSize;
    root.dataset.contrast = preferences.highContrast ? "high" : "standard";
    root.dataset.theme = preferences.darkMode ? "dark" : "light";
    root.dataset.motion = preferences.reduceMotion ? "reduced" : "standard";
    root.dataset.captions = preferences.liveCaptions ? "on" : "off";
    try {
      localStorage.setItem(KEY, JSON.stringify(preferences));
    } catch {
      /* storage may be unavailable */
    }
  }, [preferences]);

  useEffect(() => {
    const onCaption = (event: Event) => {
      const detail = (event as CustomEvent<AudioCaptionDetail>).detail;
      if (detail) setCaption(detail);
    };
    window.addEventListener(AUDIO_CAPTION_EVENT, onCaption);
    return () => window.removeEventListener(AUDIO_CAPTION_EVENT, onCaption);
  }, []);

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

  const change = (next: Preferences, message: string) => {
    setPreferences(next);
    setNotice(message);
  };

  const applyProfile = (profile: DisabilityProfile) => {
    if (profile === "blind") {
      toggleExplore(true);
      change(
        { ...preferences, profile, reduceMotion: true },
        "Görme engelli ses ve sabit konum profili etkinleştirildi.",
      );
    } else if (profile === "low-vision") {
      change(
        { ...preferences, profile, textSize: "larger", highContrast: true, darkMode: true, reduceMotion: true },
        "Az gören yüksek kontrast ve büyük yazı profili etkinleştirildi.",
      );
    } else if (profile === "dyslexia") {
      change(
        { ...preferences, profile, textSize: "large", highContrast: false, darkMode: false, reduceMotion: true, liveCaptions: true },
        "Disleksi ve okuma kolaylığı profili etkinleştirildi.",
      );
    } else if (profile === "motor") {
      change(
        { ...preferences, profile, textSize: "large", reduceMotion: true },
        "Motor ve tek tuş tarama profili etkinleştirildi (Boşluk ile ilerle, Enter ile seç).",
      );
    } else {
      change(
        { ...defaults, liveCaptions: preferences.liveCaptions },
        "Standart stüdyo görünümüne dönüldü.",
      );
    }
  };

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
    setNotice(enabled ? "Sesli ilerleme asistanı açıldı." : "Sesli ilerleme asistanı kapatıldı.");
  };
  const toggleWakeWord = (enabled: boolean) => {
    setWakeWord(enabled);
    window.dispatchEvent(new CustomEvent(VOICE_WAKE_TOGGLE_EVENT, { detail: { enabled } }));
    setNotice(enabled ? "Sürekli uyandırma ('Eriş') açıldı." : "Sürekli uyandırma kapatıldı.");
  };

  return (
    <>
      {preferences.liveCaptions && caption.active && caption.text && (
        <div className="live-caption-bar" data-explore-skip="true" aria-hidden="true">
          <span className="live-caption-badge">CANLI ALTYAZI</span>
          <p>{caption.text}</p>
        </div>
      )}
      <aside className="accessibility-settings" aria-label="Erişilebilirlik tercihleri">
        <details open={panelOpen} onToggle={event => setPanelOpen(event.currentTarget.open)}>
          <summary aria-label="Erişilebilirlik ayarları">Ayarlar</summary>
          <div className="accessibility-settings-panel">
            <p className="eyebrow" data-explore-skip="true">HIZLI ERİŞİLEBİLİRLİK PROFİLİ</p>
            <div className="profile-preset-grid" role="group" aria-label="Hazır erişilebilirlik profilleri">
              {profiles.map(p => (
                <button
                  key={p}
                  type="button"
                  className={`profile-preset-btn ${preferences.profile === p ? "is-active" : ""}`}
                  aria-pressed={preferences.profile === p}
                  onClick={() => applyProfile(p)}
                >
                  <strong>{PROFILE_META[p].label}</strong>
                  <span>{PROFILE_META[p].desc}</span>
                </button>
              ))}
            </div>

            <label htmlFor="accessibility-text-size">Yazı boyutu</label>
            <select
              id="accessibility-text-size"
              value={preferences.textSize}
              onChange={event => {
                const textSize = event.target.value as TextSize;
                change({ ...preferences, textSize }, "Yazı boyutu değiştirildi.");
              }}
            >
              <option value="standard">Standart</option>
              <option value="large">Büyük</option>
              <option value="larger">Daha büyük</option>
              <option value="largest">Çok büyük</option>
            </select>

            <label className="accessibility-check">
              <input
                type="checkbox"
                checked={preferences.highContrast}
                onChange={event =>
                  change(
                    { ...preferences, highContrast: event.target.checked },
                    event.target.checked ? "Yüksek kontrast açıldı." : "Yüksek kontrast kapatıldı.",
                  )
                }
              />{" "}
              Yüksek kontrast
            </label>
            <label className="accessibility-check">
              <input
                type="checkbox"
                checked={preferences.darkMode}
                onChange={event =>
                  change(
                    { ...preferences, darkMode: event.target.checked },
                    event.target.checked ? "Karanlık mod açıldı." : "Aydınlık moda dönüldü.",
                  )
                }
              />{" "}
              Karanlık mod
            </label>
            <label className="accessibility-check">
              <input
                type="checkbox"
                checked={preferences.liveCaptions}
                onChange={event =>
                  change(
                    { ...preferences, liveCaptions: event.target.checked },
                    event.target.checked ? "İşitme ve odak için canlı altyazı açıldı." : "Canlı altyazı kapatıldı.",
                  )
                }
              />{" "}
              Canlı altyazı şeridi (işitme ve odak desteği)
            </label>
            <label className="accessibility-check">
              <input
                type="checkbox"
                checked={preferences.reduceMotion}
                onChange={event =>
                  change(
                    { ...preferences, reduceMotion: event.target.checked },
                    event.target.checked ? "Hareket azaltıldı." : "Hareket ayarı normale döndü.",
                  )
                }
              />{" "}
              Hareketi azalt
            </label>
            <label className="accessibility-check">
              <input type="checkbox" checked={exploreEnabled} onChange={event => toggleExplore(event.target.checked)} />{" "}
              Fare ve odakla düğme okuma
            </label>
            <label className="accessibility-check">
              <input type="checkbox" checked={soundCues} onChange={event => toggleSoundCues(event.target.checked)} />{" "}
              Sesli bildirim tonları
            </label>

            <details className="accessibility-help">
              <summary>Gelişmiş ses ve kısayollar</summary>
              <div style={{ display: "grid", gap: "0.5rem", marginTop: "0.6rem" }}>
                <label className="accessibility-check">
                  <input
                    type="checkbox"
                    checked={voiceAssistant}
                    onChange={event => toggleVoiceAssistant(event.target.checked)}
                  />{" "}
                  Sesli ilerleme asistanı
                </label>
                <label className="accessibility-check">
                  <input type="checkbox" checked={wakeWord} onChange={event => toggleWakeWord(event.target.checked)} />{" "}
                  “Eriş” uyandırma sözcüğü
                </label>
                <label className="accessibility-check">
                  <input
                    type="checkbox"
                    checked={speechPreferences.interfaceNavigation}
                    onChange={event =>
                      changeSpeech(
                        { ...speechPreferences, interfaceNavigation: event.target.checked },
                        event.target.checked ? "Düğme duyuruları açıldı." : "Düğme duyuruları kapatıldı.",
                      )
                    }
                  />{" "}
                  Düğme ve alanları söyle
                </label>
                <ul>
                  <li><kbd>Alt</kbd>+<kbd>R</kbd> Soruyu / bölümü dinle</li>
                  <li><kbd>Alt</kbd>+<kbd>S</kbd> Şıkları sırayla dinle</li>
                  <li><kbd>Alt</kbd>+<kbd>X</kbd> Tüm sesleri hemen durdur</li>
                  <li><kbd>Alt</kbd>+<kbd>1</kbd>…<kbd>5</kbd> A–E şıkkını seç</li>
                  <li><kbd>Alt</kbd>+<kbd>W</kbd> Neredeyim?</li>
                  <li><kbd>Alt</kbd>+<kbd>M</kbd> Konuşarak yönet</li>
                </ul>
              </div>
            </details>
            <p aria-live="off" data-explore-skip="true" className="accessibility-settings-status">
              {notice}
            </p>
          </div>
        </details>
      </aside>
    </>
  );
}
