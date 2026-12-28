import { CircleX } from "lucide-react";
import ToastShell, { type ToastProps } from "@/components/toast/ToastShell";

export default function FailToast({  text="Fail", description, onClose }: ToastProps) {
  return (
    <ToastShell
      role="alert"
      colors="bg-error-container text-on-error-container"
      icon={<CircleX />}
      text={text}
      description={description}
      onClose={onClose}
    />
  );
}