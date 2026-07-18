"use client";

import Image from "next/image";
import { X, RotateCcw } from "lucide-react";
import type { Language } from "@/types/chat";
import { UI_TEXT } from "@/utils/constants";

interface ChatHeaderProps {
  language: Language;
  onClose: () => void;
  onClear: () => void;
  hasMessages: boolean;
}

export default function ChatHeader({ language, onClose, onClear, hasMessages }: ChatHeaderProps) {
  const t = UI_TEXT[language];

  return (
    <div className="flex items-center justify-between bg-zero-dark px-5 py-4 shrink-0">
      <div className="flex items-center gap-3">
        <Image src="/zero-logo.svg" alt="ZERO" width={72} height={19} priority />
        <div className="w-px h-8 bg-white/15" />
        <div className="flex flex-col">
          <span className="text-white font-semibold text-sm leading-tight">{t.headerTitle}</span>
          <span className="text-white/50 text-xs leading-tight">{t.headerSubtitle}</span>
        </div>
      </div>
      <div className="flex items-center gap-1">
        {hasMessages && (
          <button
            onClick={onClear}
            aria-label={t.newConversation}
            title={t.newConversation}
            className="text-white/60 hover:text-white hover:bg-white/10 rounded-full p-1.5 transition-colors"
          >
            <RotateCcw size={16} />
          </button>
        )}
        <button
          onClick={onClose}
          aria-label={t.closeAria}
          className="text-white/60 hover:text-white hover:bg-white/10 rounded-full p-1.5 transition-colors"
        >
          <X size={18} />
        </button>
      </div>
    </div>
  );
}
