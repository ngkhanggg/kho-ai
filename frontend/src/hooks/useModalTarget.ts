import { useState } from "react";

// "Which item is this modal about, and is it open?"
// `target` is kept after close() so the slide-out animation still has content.
export function useModalTarget<T>() {
  const [target, setTarget] = useState<T | null>(null);
  const [open, setOpen] = useState(false);

  return {
    target,
    open,
    show: (item: T) => {
      setTarget(item);
      setOpen(true);
    },
    close: () => setOpen(false),
  };
}
