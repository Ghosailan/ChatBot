import { CHAT_MESSAGE_ENDPOINT, REQUEST_TIMEOUT_MS } from "./config";
import type { ChatApiRequest, ChatApiResponse, Language } from "@/types/chat";

export type ChatApiErrorKind = "network" | "timeout" | "server" | "invalid_response";

export class ChatApiError extends Error {
  kind: ChatApiErrorKind;
  constructor(kind: ChatApiErrorKind, message: string) {
    super(message);
    this.name = "ChatApiError";
    this.kind = kind;
  }
}

/**
 * Calls the existing, unmodified backend contract:
 *   POST /api/v1/chat/message
 *   { session_id?, message, language? } -> { session_id, answer, language, sources, actions, answered }
 */
export async function sendChatMessage(
  message: string,
  sessionId?: string,
  language?: Language
): Promise<ChatApiResponse> {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

  const body: ChatApiRequest = { message, session_id: sessionId, language };

  let response: Response;
  try {
    response = await fetch(CHAT_MESSAGE_ENDPOINT, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal: controller.signal,
    });
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") {
      throw new ChatApiError("timeout", "Request timed out.");
    }
    throw new ChatApiError("network", "Failed to reach the backend.");
  } finally {
    clearTimeout(timeoutId);
  }

  if (!response.ok) {
    // 4xx -> treated as invalid request/input; 5xx -> server-side failure.
    const kind: ChatApiErrorKind = response.status >= 500 ? "server" : "invalid_response";
    throw new ChatApiError(kind, `Backend responded with status ${response.status}`);
  }

  let data: ChatApiResponse;
  try {
    data = await response.json();
  } catch {
    throw new ChatApiError("invalid_response", "Backend returned a non-JSON response.");
  }

  if (!data || typeof data.answer !== "string" || data.answer.trim() === "") {
    throw new ChatApiError("invalid_response", "Backend returned an empty answer.");
  }

  return data;
}
