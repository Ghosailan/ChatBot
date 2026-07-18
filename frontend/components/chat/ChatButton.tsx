"use client";

import { motion } from "framer-motion";
import { MessageCircle, X } from "lucide-react";
import type { Language } from "@/types/chat";
import { UI_TEXT } from "@/utils/constants";

interface ChatButtonProps {
  isOpen: boolean;
  onClick: () => void;
  language: Language;
}

export default function ChatButton({ isOpen, onClick, language }: ChatButtonProps) {
  const t = UI_TEXT[language];

  return (
    <motion.button
      onClick={onClick}
      aria-label={isOpen ? t.closeAria : t.openAria}
      whileHover={{ scale: 1.06 }}
      whileTap={{ scale: 0.94 }}
      className="w-14 h-14 rounded-full bg-zero-dark text-zero-mint shadow-widget flex items-center justify-center"
    >
      <motion.span
        key={isOpen ? "close" : "open"}
        initial={{ opacity: 0, rotate: -45, scale: 0.7 }}
        animate={{ opacity: 1, rotate: 0, scale: 1 }}
        transition={{ duration: 0.2 }}
      >
        {isOpen ? <X size={24} /> : <MessageCircle size={24} />}
      </motion.span>
    </motion.button>
  );
}
