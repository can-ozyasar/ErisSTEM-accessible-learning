export const SPEECH_PREFERENCES_KEY = "eristem:speech-preferences:v1";
export const SPEECH_PREFERENCES_EVENT = "eristem:speech-preferences-changed";

export type SpeechPreferences = {
  interfaceNavigation: boolean;
  pageAnnouncements: boolean;
  selectedContent: boolean;
  rate: number;
};

export const defaultSpeechPreferences: SpeechPreferences = {
  interfaceNavigation: true,
  pageAnnouncements: true,
  selectedContent: true,
  rate: 1.0,
};

export function readSpeechPreferences(): SpeechPreferences {
  try {
    const value = JSON.parse(window.localStorage.getItem(SPEECH_PREFERENCES_KEY) ?? "null") as Partial<SpeechPreferences> | null;
    const rawRate = typeof value?.rate === "number" && Number.isFinite(value.rate) ? value.rate : 1.0;
    return {
      interfaceNavigation: value?.interfaceNavigation !== false,
      pageAnnouncements: value?.pageAnnouncements !== false,
      selectedContent: value?.selectedContent !== false,
      rate: Math.min(1.4, Math.max(0.75, Math.round(rawRate * 100) / 100)),
    };
  } catch { return defaultSpeechPreferences; }
}

export function saveSpeechPreferences(preferences: SpeechPreferences): boolean {
  try {
    window.localStorage.setItem(SPEECH_PREFERENCES_KEY, JSON.stringify(preferences));
    window.dispatchEvent(new CustomEvent(SPEECH_PREFERENCES_EVENT, { detail: preferences }));
    return true;
  } catch { return false; }
}
