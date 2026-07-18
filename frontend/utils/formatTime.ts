import type { Language } from "@/types/chat";

export function formatTime(timestamp: number, language: Language): string {
  const locale = language === "ar" ? "ar-SA" : "en-US";
  try {
    return new Intl.DateTimeFormat(locale, { hour: "numeric", minute: "2-digit" }).format(
      new Date(timestamp)
    );
  } catch {
    // Extremely defensive fallback — Intl is universally supported in
    // target browsers, but never let a formatting quirk break the chat.
    return new Date(timestamp).toLocaleTimeString();
  }
}
