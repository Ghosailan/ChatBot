"use client";

import { motion } from "framer-motion";
import { SUGGESTED_QUESTIONS } from "@/utils/constants";

interface SuggestedQuestionsProps {
  onSelect: (question: string) => void;
}

export default function SuggestedQuestions({ onSelect }: SuggestedQuestionsProps) {
  return (
    <div className="flex flex-wrap gap-2 justify-end px-1">
      {SUGGESTED_QUESTIONS.map((item, i) => (
        <motion.button
          key={item.label}
          initial={{ opacity: 0, y: 6 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.2, delay: 0.05 * i }}
          whileTap={{ scale: 0.96 }}
          onClick={() => onSelect(item.query)}
          className="text-xs font-medium text-zero-navy bg-zero-mintLight hover:bg-zero-mint/40 border border-zero-mint/40 rounded-full px-3.5 py-2 transition-colors"
        >
          {item.label}
        </motion.button>
      ))}
    </div>
  );
}
