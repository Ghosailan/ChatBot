import type { ChatMessage } from "@/types/chat";

const STORAGE_KEY = "zero_chat_history_v1";

interface PersistedChatState {
  messages: ChatMessage[];
  sessionId?: string;
}

/**
 * Loads the persisted conversation, if any. Safe to call during SSR
 * (returns null — `window` doesn't exist on the server) and safe if
 * localStorage is unavailable (private browsing, quota exceeded, etc.):
 * any failure here just means the chat starts fresh, it never crashes
 * the widget.
 */
export function loadPersistedChat(): PersistedChatState | null {
  if (typeof window === "undefined") return null;
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw) as PersistedChatState;
    if (!Array.isArray(parsed.messages)) return null;

    // Drop any message that was still "pending" when the tab was closed —
    // it has no real content and would otherwise render as a stuck
    // typing indicator forever.
    const messages = parsed.messages.filter((m) => !m.pending);
    return { messages, sessionId: parsed.sessionId };
  } catch {
    return null;
  }
}

export function persistChat(messages: ChatMessage[], sessionId?: string): void {
  if (typeof window === "undefined") return;
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify({ messages, sessionId }));
  } catch {
    // Storage full or disabled — fail silently, chat keeps working in-memory.
  }
}

export function clearPersistedChat(): void {
  if (typeof window === "undefined") return;
  try {
    window.localStorage.removeItem(STORAGE_KEY);
  } catch {
    // no-op
  }
}
