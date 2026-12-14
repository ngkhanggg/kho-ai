
import { X } from "lucide-react";
import type { ReactNode } from "react";

export type ToastProps = {
  text: string;
  description?: string;
  onClose?: () => void;
};

type ToastShellProps = ToastProps & {
    icon: ReactNode;
    colors: string;
    role: "status" | "alert";
}

export default function ToastShell({  text, icon, colors, role, description, onClose }: ToastShellProps) {
  return (
    <div 
    role={role}
    className={`inline-flex items-center gap-4 p-2 rounded-xl border ${colors}`}>
      {icon}
        <div className="flex flex-col">
            <div className="text-lg">{text}</div>
            {description && <div className="text-sm text-">{description}</div>}
        </div>
        {onClose && (
                <button
                type="button"
                aria-label="close button"
                onClick={onClose}
                className="ml-2 cursor-pointer"
                >
                    <X size={16} />
                </button>
            )}
    </div>
  );
}