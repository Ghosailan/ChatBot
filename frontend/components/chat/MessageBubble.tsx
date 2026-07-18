"use client";

import { motion } from "framer-motion";
import { AlertCircle, RotateCcw } from "lucide-react";
import ActionButtons from "./ActionButtons";
import TypingIndicator from "./TypingIndicator";
import { formatTime } from "@/utils/formatTime";
import { dirFor } from "@/utils/language";
import { UI_TEXT } from "@/utils/constants";
import type { ChatMessage, Language } from "@/types/chat";

interface MessageBubbleProps {
  message: ChatMessage;
  uiLanguage: Language;
  onRetry?: () => void;
}

export default function MessageBubble({ message, uiLanguage, onRetry }: MessageBubbleProps) {
  const isUser = message.role === "user";
  const t = UI_TEXT[uiLanguage];

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25, ease: "easeOut" }}
      className={`flex w-full ${isUser ? "justify-start" : "justify-end"}`}
    >
      <div className={`flex flex-col ${isUser ? "items-start" : "items-end"} max-w-[85%]`}>
        {message.pending ? (
          <TypingIndicator />
        ) : (
          <div
            dir={dirFor(message.language)}
            className={[
              "px-4 py-3 text-sm leading-relaxed shadow-bubble w-fit max-w-full break-words",
              isUser
                ? "bg-zero-dark text-white rounded-2xl rounded-br-md"
                : message.isError
                ? "bg-red-50 text-red-700 border border-red-200 rounded-2xl rounded-bl-md"
                : "bg-white text-zero-dark border border-black/5 rounded-2xl rounded-bl-md",
            ].join(" ")}
          >
            {message.isError && (
              <div className="flex items-center gap-1.5 mb-1 text-red-500">
                <AlertCircle size={14} />
              </div>
            )}
            <span>{message.content}</span>

            {!isUser && !message.isError && message.actions.length > 0 && (
              <ActionButtons actions={message.actions} language={message.language} />
            )}

            {message.isError && onRetry && (
              <button
                onClick={onRetry}
                className="flex items-center gap-1.5 mt-2 text-xs font-semibold text-red-700 hover:text-red-900 transition-colors"
              >
                <RotateCcw size={13} />
                {t.retry}
              </button>
            )}
          </div>
        )}

        {!message.pending && (
          <span className="text-[11px] text-zero-gray mt-1 px-1">
            {formatTime(message.createdAt, uiLanguage)}
          </span>
        )}
      </div>
    </motion.div>
  );
}
