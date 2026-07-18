"use client";

import { motion } from "framer-motion";
import ChatHeader from "./ChatHeader";
import MessageList from "./MessageList";
import ChatInput from "./ChatInput";
import type { ChatMessage, Language } from "@/types/chat";

interface ChatWindowProps {
  language: Language;
  messages: ChatMessage[];
  isLoading: boolean;
  onClose: () => void;
  onSend: (text: string) => void;
  onRetry: () => void;
  onClear: () => void;
}

export default function ChatWindow({
  language,
  messages,
  isLoading,
  onClose,
  onSend,
  onRetry,
  onClear,
}: ChatWindowProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 16, scale: 0.96 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      exit={{ opacity: 0, y: 16, scale: 0.96 }}
      transition={{ duration: 0.22, ease: [0.16, 1, 0.3, 1] }}
      dir={language === "ar" ? "rtl" : "ltr"}
      className="w-[92vw] max-w-[380px] h-[70vh] max-h-[560px] rounded-3xl bg-white shadow-widget border border-black/5 flex flex-col overflow-hidden origin-bottom-right"
    >
      <ChatHeader language={language} onClose={onClose} onClear={onClear} hasMessages={messages.length > 0} />
      <MessageList
        messages={messages}
        uiLanguage={language}
        onSuggestedQuestion={onSend}
        onRetry={onRetry}
      />
      <ChatInput language={language} isOpen isLoading={isLoading} onSend={onSend} />
    </motion.div>
  );
}
