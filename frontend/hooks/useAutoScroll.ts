import { useEffect, useRef } from "react";

/**
 * Scrolls a container to the bottom whenever `dependency` changes
 * (typically the messages array). Returns the ref to attach to the
 * scrollable element.
 */
export function useAutoScroll<T extends HTMLElement>(dependency: unknown) {
  const ref = useRef<T | null>(null);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    el.scrollTo({ top: el.scrollHeight, behavior: "smooth" });
  }, [dependency]);

  return ref;
}
