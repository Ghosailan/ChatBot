"use client";

import { Phone, ExternalLink } from "lucide-react";
import type { ChatAction, Language } from "@/types/chat";
import { UI_TEXT } from "@/utils/constants";

interface ActionButtonsProps {
  actions: ChatAction[];
  language: Language;
}

/**
 * Renders phone/link actions as tappable buttons. Never renders the raw
 * phone number or URL as visible text — only inside the button's
 * functional attribute (href / window.open target), per requirements.
 */
export default function ActionButtons({ actions, language }: ActionButtonsProps) {
  if (!actions || actions.length === 0) return null;
  const t = UI_TEXT[language];

  return (
    <div className="flex flex-col gap-2 mt-2 w-full">
      {actions.map((action, i) => {
        if (action.type === "phone" && action.value) {
          return (
            <a
              key={i}
              href={`tel:${action.value}`}
              className="flex items-center justify-center gap-2 bg-zero-dark hover:bg-zero-darkAlt text-white text-sm font-semibold rounded-full px-5 py-3 transition-colors w-full"
            >
              <Phone size={16} className="text-zero-mint" />
              {action.label || t.callNow}
            </a>
          );
        }
        if (action.type === "link" && action.url) {
          return (
            <a
              key={i}
              href={action.url}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center justify-center gap-2 bg-white border-2 border-zero-dark hover:bg-zero-grayLight text-zero-dark text-sm font-semibold rounded-full px-5 py-3 transition-colors w-full"
            >
              <ExternalLink size={16} />
              {action.label || t.openLink}
            </a>
          );
        }
        return null;
      })}
    </div>
  );
}
