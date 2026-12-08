import { X } from "lucide-react";
import type { ReactNode } from "react";

type ButtonProps = {
  text?: string;
  description?: string;
};

export default function WarningToast({  text="Warning", description }: ButtonProps) {
  return (
    <div className="inline-flex items-center gap-4 bg-warning-container p-2 rounded-xl border-1 text-on-warning-container">
        <X/>
        <div className="flex flex-col">
            <div className="text-2xl">{text}</div>
            <div>{description}</div>
        </div>
    </div>
  );
}