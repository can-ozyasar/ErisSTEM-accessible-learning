export const SPEECH_PREFERENCES_KEY = "eristem:speech-preferences:v1";
export const SPEECH_PREFERENCES_EVENT = "eristem:speech-preferences-changed";

export type SpeechPreferences = {
  interfaceNavigation: boolean;
  pageAnnouncements: boolean;
  selectedContent: boolean;
};

export const defaultSpeechPreferences: SpeechPreferences = {
  interfaceNavigation: true,
  pageAnnouncements: true,
  selectedContent: true,
};

export function readSpeechPreferences(): SpeechPreferences {
  try {
    const value = JSON.parse(window.localStorage.getItem(SPEECH_PREFERENCES_KEY) ?? "null") as Partial<SpeechPreferences> | null;
    return {
      interfaceNavigation: value?.interfaceNavigation !== false,
      pageAnnouncements: value?.pageAnnouncements !== false,
      selectedContent: value?.selectedContent !== false,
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
