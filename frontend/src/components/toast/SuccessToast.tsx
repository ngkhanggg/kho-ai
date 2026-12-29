
import { CircleCheckBig } from "lucide-react";
import type { ReactNode } from "react";
import ToastShell, { type ToastProps } from "@/components/toast/ToastShell";


export default function SuccessToast({  text="Success", description, onClose }: ToastProps) {
  return (
    <ToastShell
      role="status"
      colors="bg-safe-container text-on-safe-container"
      icon={<CircleCheckBig />}
      text={text}
      description={description}
      onClose={onClose}
    />
  );
}