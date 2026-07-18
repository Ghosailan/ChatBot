"use client";

import { motion } from "framer-motion";
import MessageBubble from "./MessageBubble";
import SuggestedQuestions from "./SuggestedQuestions";
import { useAutoScroll } from "@/hooks/useAutoScroll";
import { UI_TEXT } from "@/utils/constants";
import type { ChatMessage, Language } from "@/types/chat";

interface MessageListProps {
  messages: ChatMessage[];
  uiLanguage: Language;
  onSuggestedQuestion: (question: string) => void;
  onRetry: () => void;
}

export default function MessageList({
  messages,
  uiLanguage,
  onSuggestedQuestion,
  onRetry,
}: MessageListProps) {
  const scrollRef = useAutoScroll<HTMLDivElement>(messages);
  const t = UI_TEXT[uiLanguage];
  const hasStartedChatting = messages.length > 0;

  return (
    <div
      ref={scrollRef}
      className="zero-chat-scroll flex-1 overflow-y-auto px-4 py-4 flex flex-col gap-3 bg-zero-grayLight/40"
    >
      <motion.div
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.25 }}
        className="flex justify-end"
      >
        <div
          dir={uiLanguage === "ar" ? "rtl" : "ltr"}
          className="bg-white border border-black/5 shadow-bubble rounded-2xl rounded-bl-md px-4 py-3 text-sm text-zero-dark max-w-[85%]"
        >
          {t.welcomeMessage}
        </div>
      </motion.div>

      {!hasStartedChatting && <SuggestedQuestions onSelect={onSuggestedQuestion} />}

      {messages.map((message) => (
        <MessageBubble
          key={message.id}
          message={message}
          uiLanguage={uiLanguage}
          onRetry={message.isError ? onRetry : undefined}
        />
      ))}
    </div>
  );
}
