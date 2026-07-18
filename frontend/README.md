# ZERO Chat Widget — Frontend

## Setup
```bash
cd frontend
npm install
cp .env.local.example .env.local   # point NEXT_PUBLIC_ZERO_CHAT_API_URL at your backend
npm run dev
```

## The one thing to configure
`NEXT_PUBLIC_ZERO_CHAT_API_URL` — the base URL of the FastAPI backend (see `services/config.ts`). Nothing else is required.

## Using the widget
```tsx
import { ChatWidget } from "@/components/chat";

export default function AnyPage() {
  return (
    <>
      {/* ...rest of the ZERO page... */}
      <ChatWidget />
    </>
  );
}
```
`<ChatWidget />` takes no required props and manages all of its own state internally. `app/page.tsx` in this project is only a local preview harness — it is not part of what gets embedded into the ZERO site. The actual deliverable is the `components/`, `hooks/`, `services/`, `types/`, and `utils/` folders.

## Status
All phases complete. The widget is fully functional: real backend integration, message bubbles (user/assistant with distinct styling), typing indicator, suggested questions on first open, phone/link action buttons, RTL Arabic by default with automatic per-message language adaptation, auto-scroll, auto-focus, and Framer Motion animations throughout (button, open/close, message entrance, typing dots).

### Known, intentional gaps (see Phase 3 planning notes for why)
- **No true token streaming** — the backend returns one complete JSON response, not SSE. The typing indicator + message entrance animation approximate a "live" feel without requiring a backend change.
- **Logo is a placeholder** — `public/zero-logo.svg` is a text-based approximation built from the screenshot; swap in the real vector/PNG asset when available (one file, no code changes needed elsewhere).

### Conversation persistence
History now survives a page refresh via `localStorage` (`utils/storage.ts`) — both the message list and the backend `session_id` are restored on load, so a returning visitor's conversation and context continue seamlessly. Any message still "pending" when the tab was closed is dropped on reload rather than showing a stuck typing indicator forever. A "start new conversation" button (top-right of the header, only shown once there's history) clears both in-memory state and localStorage.

### Error handling implemented
| Case | Behavior |
|---|---|
| Backend unreachable | Friendly "couldn't reach the server" message in the chat, styled distinctly from normal replies |
| Timeout (20s) | Friendly "took too long" message |
| Empty/malformed response | Friendly "couldn't process that" message |
| 4xx / 5xx from backend | Mapped to invalid-request vs server-error messages respectively |

Every error appears as an inline assistant-style bubble (not a popup/modal) with a retry button that resends the same question.
