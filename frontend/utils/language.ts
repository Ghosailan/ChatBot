import type { Language } from "@/types/chat";

const ARABIC_RANGE = /[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]/;

/**
 * Lightweight client-side language guess, used only to render the user's
 * own message bubble with the correct direction immediately (before the
 * backend's authoritative `language` field comes back in the response).
 * The backend's detection is the source of truth for everything else
 * (retrieval language filter, system prompt, response language).
 */
export function guessLanguage(text: string): Language {
  return ARABIC_RANGE.test(text) ? "ar" : "en";
}

export function dirFor(language: Language): "rtl" | "ltr" {
  return language === "ar" ? "rtl" : "ltr";
}
