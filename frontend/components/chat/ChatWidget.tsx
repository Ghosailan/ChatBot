"use client";

import { useState } from "react";
import { AnimatePresence } from "framer-motion";
import ChatButton from "./ChatButton";
import ChatWindow from "./ChatWindow";
import { useChat } from "@/hooks/useChat";
import type { Language } from "@/types/chat";

/**
 * ChatWidget — the fully embeddable ZERO chat widget.
 *
 * Usage anywhere in the app (or any React tree):
 *   <ChatWidget />
 *
 * Zero required props. The only external configuration is the backend
 * API URL, read internally from NEXT_PUBLIC_ZERO_CHAT_API_URL
 * (see services/config.ts) — nothing needs to be passed in by the host page.
 */
export default function ChatWidget() {
  const [isOpen, setIsOpen] = useState(false);
  const { messages, isLoading, sendMessage, retryLast, clearChat } = useChat("ar");

  // UI chrome (header title, placeholder, welcome text) is Arabic-first by
  // default, and follows the language of the most recently completed
  // exchange — so the widget adapts naturally if a visitor switches to
  // English mid-conversation, without needing a separate language toggle.
  const lastMessage = messages[messages.length - 1];
  const uiLanguage: Language = lastMessage && !lastMessage.pending ? lastMessage.language : "ar";

  return (
    <div
      dir="rtl"
      className="fixed bottom-6 right-6 z-[9999] flex flex-col items-end gap-3 font-sans"
    >
      <AnimatePresence>
        {isOpen && (
          <ChatWindow
            language={uiLanguage}
            messages={messages}
            isLoading={isLoading}
            onClose={() => setIsOpen(false)}
            onSend={sendMessage}
            onRetry={retryLast}
            onClear={clearChat}
          />
        )}
      </AnimatePresence>

      <ChatButton isOpen={isOpen} onClick={() => setIsOpen((prev) => !prev)} language={uiLanguage} />
    </div>
  );
}
