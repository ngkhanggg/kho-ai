import { createContext, useContext } from "react";

// toast.success("Sale recorded")  ->  message, optional custom title
type Notify = ( message: string, title?: string ) => void;

export type ToastApi = {
    success: Notify;
    error: Notify;
    warning: Notify;
}

export const ToastContext = createContext<ToastApi | null>(null);

export function useToast(): ToastApi {
    const context = useContext(ToastContext);
    if (!context) throw new Error("useToast must be inside ToastProvider.");
    return context;
}

