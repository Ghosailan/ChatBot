/**
 * The ChatWidget's only external configuration point. Everything else
 * about the widget is self-contained by design (see components/chat/ChatWidget.tsx).
 *
 * Reads NEXT_PUBLIC_ZERO_CHAT_API_URL at build time (standard Next.js
 * public env var behavior). Falls back to localhost so local development
 * never hard-crashes if the .env.local file hasn't been created yet —
 * requests will simply fail with a friendly connection error instead,
 * which the widget's error handling (Phase 5) surfaces to the user.
 */
export const API_BASE_URL: string =
  process.env.NEXT_PUBLIC_ZERO_CHAT_API_URL?.replace(/\/+$/, "") || "http://localhost:8000";

export const CHAT_MESSAGE_ENDPOINT = `${API_BASE_URL}/api/v1/chat/message`;

/** Request timeout — surfaced as a friendly "took too long" error, not a hang. */
export const REQUEST_TIMEOUT_MS = 20_000;
