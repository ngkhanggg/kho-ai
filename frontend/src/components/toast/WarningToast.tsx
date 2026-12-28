import { TriangleAlert } from "lucide-react";
import type { ReactNode } from "react";
import ToastShell, { type ToastProps } from "@/components/toast/ToastShell";

export default function WarningToast({  text="Warning", description, onClose }: ToastProps) {
  return (
    <ToastShell
      role="alert"
      colors="bg-warning-container text-on-warning-container"
      icon={<TriangleAlert />}
      text={text}
      description={description}
      onClose={onClose}
    />
  );
}