"use client";

import { useState, type KeyboardEvent } from "react";
import { Send } from "lucide-react";
import { useAutoFocus } from "@/hooks/useAutoFocus";
import { UI_TEXT } from "@/utils/constants";
import type { Language } from "@/types/chat";

interface ChatInputProps {
  language: Language;
  isOpen: boolean;
  isLoading: boolean;
  onSend: (text: string) => void;
}

export default function ChatInput({ language, isOpen, isLoading, onSend }: ChatInputProps) {
  const [value, setValue] = useState("");
  const inputRef = useAutoFocus<HTMLInputElement>(isOpen);
  const t = UI_TEXT[language];

  const handleSend = () => {
    if (!value.trim() || isLoading) return;
    onSend(value);
    setValue("");
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="flex items-center gap-2 border-t border-black/5 bg-white px-3 py-3 shrink-0">
      <input
        ref={inputRef}
        type="text"
        dir={language === "ar" ? "rtl" : "ltr"}
        value={value}
        onChange={(e) => setValue(e.target.value)}
        onKeyDown={handleKeyDown}
        disabled={isLoading}
        placeholder={t.inputPlaceholder}
        className="flex-1 bg-zero-grayLight rounded-full px-4 py-2.5 text-sm text-zero-dark placeholder:text-zero-gray outline-none focus:ring-2 focus:ring-zero-mint/60 disabled:opacity-60 transition-shadow"
      />
      <button
        onClick={handleSend}
        disabled={isLoading || !value.trim()}
        aria-label={t.sendAria}
        className="w-10 h-10 shrink-0 rounded-full bg-zero-dark text-zero-mint flex items-center justify-center disabled:opacity-40 disabled:cursor-not-allowed hover:bg-zero-darkAlt transition-colors"
      >
        <Send size={16} className={language === "ar" ? "-scale-x-100" : ""} />
      </button>
    </div>
  );
}
