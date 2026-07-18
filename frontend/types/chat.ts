/**
 * Types mirrored 1:1 from the backend's Pydantic schemas
 * (backend/app/schemas/chat.py, backend/app/schemas/knowledge.py).
 * Keep these in sync if the backend contract ever changes — this file
 * is the single source of truth for the shape of the API on the frontend.
 */

export type Language = "ar" | "en";

export type ActionType = "phone" | "link";

export interface ChatAction {
  type: ActionType;
  label: string;
  value?: string; // present when type === "phone"
  url?: string; // present when type === "link"
}

export interface ChatApiRequest {
  session_id?: string;
  message: string;
  language?: Language;
}

export interface ChatApiResponse {
  session_id: string;
  answer: string;
  language: Language;
  sources: string[];
  actions: ChatAction[];
  answered: boolean;
}

/** Frontend-only shape — one entry per rendered bubble in the widget. */
export type MessageRole = "user" | "assistant";

export interface ChatMessage {
  id: string;
  role: MessageRole;
  content: string;
  language: Language;
  actions: ChatAction[];
  createdAt: number;
  /** True while an assistant reply is still being awaited (renders the typing indicator). */
  pending?: boolean;
  /** True if this message represents a client-side error (network/timeout/backend down). */
  isError?: boolean;
}
