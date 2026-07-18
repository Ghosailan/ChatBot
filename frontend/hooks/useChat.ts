import { useCallback, useEffect, useRef, useState } from "react";
import { sendChatMessage, ChatApiError } from "@/services/chatApi";
import { guessLanguage } from "@/utils/language";
import { UI_TEXT } from "@/utils/constants";
import { loadPersistedChat, persistChat, clearPersistedChat } from "@/utils/storage";
import type { ChatMessage, Language } from "@/types/chat";

function makeId(): string {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) {
    return crypto.randomUUID();
  }
  return `${Date.now()}-${Math.random().toString(36).slice(2)}`;
}

function errorMessageFor(kind: ChatApiError["kind"], uiLanguage: Language): string {
  const t = UI_TEXT[uiLanguage];
  switch (kind) {
    case "network":
      return t.errorNetwork;
    case "timeout":
      return t.errorTimeout;
    case "server":
      return t.errorServer;
    case "invalid_response":
    default:
      return t.errorInvalid;
  }
}

export function useChat(uiLanguage: Language = "ar") {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [sessionId, setSessionId] = useState<string | undefined>(undefined);
  const [isLoading, setIsLoading] = useState(false);
  // Guards against overwriting localStorage with the empty initial state
  // before the hydration effect below has had a chance to run.
  const hasHydratedRef = useRef(false);

  // Restore any previous conversation from this browser (localStorage),
  // once, after mount. Done in an effect (not during render) so server
  // and first-client render match and React doesn't throw a hydration
  // mismatch warning.
  useEffect(() => {
    const persisted = loadPersistedChat();
    if (persisted) {
      setMessages(persisted.messages);
      setSessionId(persisted.sessionId);
    }
    hasHydratedRef.current = true;
  }, []);

  // Persist on every change, after hydration has completed.
  useEffect(() => {
    if (!hasHydratedRef.current) return;
    persistChat(messages, sessionId);
  }, [messages, sessionId]);

  const sendMessage = useCallback(
    async (text: string) => {
      const trimmed = text.trim();
      if (!trimmed || isLoading) return;

      const userLanguage = guessLanguage(trimmed);
      const userMessage: ChatMessage = {
        id: makeId(),
        role: "user",
        content: trimmed,
        language: userLanguage,
        actions: [],
        createdAt: Date.now(),
      };
      const pendingId = makeId();
      const pendingMessage: ChatMessage = {
        id: pendingId,
        role: "assistant",
        content: "",
        language: userLanguage,
        actions: [],
        createdAt: Date.now(),
        pending: true,
      };

      setMessages((prev) => [...prev, userMessage, pendingMessage]);
      setIsLoading(true);

      try {
        const response = await sendChatMessage(trimmed, sessionId, undefined);
        setSessionId(response.session_id);

        setMessages((prev) =>
          prev.map((m) =>
            m.id === pendingId
              ? {
                  ...m,
                  content: response.answer,
                  language: response.language,
                  actions: response.actions,
                  pending: false,
                }
              : m
          )
        );
      } catch (err) {
        const kind = err instanceof ChatApiError ? err.kind : "network";
        setMessages((prev) =>
          prev.map((m) =>
            m.id === pendingId
              ? {
                  ...m,
                  content: errorMessageFor(kind, uiLanguage),
                  pending: false,
                  isError: true,
                }
              : m
          )
        );
      } finally {
        setIsLoading(false);
      }
    },
    [isLoading, uiLanguage, sessionId]
  );

  /** Removes the last failed exchange (user message + error reply) and resends it. */
  const retryLast = useCallback(() => {
    const lastUserMessage = [...messages].reverse().find((m) => m.role === "user");
    if (!lastUserMessage) return;

    setMessages((prev) => {
      const idx = prev.findIndex((m) => m.id === lastUserMessage.id);
      return idx === -1 ? prev : prev.slice(0, idx);
    });
    void sendMessage(lastUserMessage.content);
  }, [messages, sendMessage]);

  /** Clears the conversation both in memory and from localStorage. */
  const clearChat = useCallback(() => {
    setMessages([]);
    setSessionId(undefined);
    clearPersistedChat();
  }, []);

  return { messages, isLoading, sendMessage, retryLast, clearChat };
}
