import { useEffect, useRef } from "react";

/** Focuses the returned ref's element whenever `trigger` becomes true. */
export function useAutoFocus<T extends HTMLElement>(trigger: boolean) {
  const ref = useRef<T | null>(null);

  useEffect(() => {
    if (trigger) {
      // Wait a tick so the open animation has started mounting the element.
      const id = requestAnimationFrame(() => ref.current?.focus());
      return () => cancelAnimationFrame(id);
    }
  }, [trigger]);

  return ref;
}
