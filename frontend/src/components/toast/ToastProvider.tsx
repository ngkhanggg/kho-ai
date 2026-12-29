import { useState, useRef, useCallback, useEffect, useMemo } from "react";
import { ReactNode } from "react";
import { ToastApi, ToastContext } from "@/hooks/useToast";
import SuccessToast from "@/components/toast/SuccessToast";
import WarningToast from "@/components/toast/WarningToast";
import FailToast from "@/components/toast/FailToast";

// 1. Constants and types
const DURATION_MS = 4000;
const MAX_VISIBLE = 5;

type Variant = "success" | "error" | "warning";
type ToastItem = { id: number, variant: Variant, title: string, description?: string };

export default function ToastProvider({ children }: {children: ReactNode }) {
    // 2. States and Reference
    const [toasts, setToasts] = useState<ToastItem[]>([]);
    const timers = useRef(new Map<number, ReturnType<typeof setTimeout>>());
    const nextId = useRef(0);

    // Dismiss Toast
    const dismiss = useCallback((id: number) => {
        clearTimeout(timers.current.get(id));
        timers.current.delete(id);
        setToasts((list) => list.filter((t) => t.id !== id));
    }, []);

    // Add toast
    const show = useCallback((variant: Variant, title: string, description?: string) => {
        const id = nextId.current++;
        setToasts((list) => [...list, { id, variant, title, description }].slice(-MAX_VISIBLE));
        timers.current.set(id, setTimeout(() => dismiss(id), DURATION_MS));
    }, []);

    // Stop pending timers if provider unmount
    useEffect(() => {
        const pending = timers.current;
        return () => pending.forEach(clearTimeout);
    }, []);

    const api = useMemo<ToastApi>(() => ({
        success: (t: string, d?:string) => show("success", t, d),
        error: (t: string, d?:string) => show("error", t, d),
        warning: (t: string, d?:string) => show("warning", t, d),
    }), [show]);

    return (
    <ToastContext.Provider value={api}>
      {children}
      <div className="fixed top-4 right-4 z-50 flex flex-col items-end gap-3">
        {toasts.map((t) => {
          const props = {
            text: t.title,
            description: t.description,
            onClose: () => dismiss(t.id),
          };
          if (t.variant === "success") return <SuccessToast key={t.id} {...props} />;
          if (t.variant === "error") return <FailToast key={t.id} {...props} />;
          return <WarningToast key={t.id} {...props} />;
        })}
      </div>
    </ToastContext.Provider>
  );
}
