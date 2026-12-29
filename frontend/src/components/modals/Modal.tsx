import type { ReactNode } from "react";
import DimmedCover from "@/components/modals/DimmedCover";

const SIZE = {
  md: "min-w-1/3 max-w-md rounded-xl p-6",
  lg: "max-w-4xl rounded-2xl p-8",
} as const;

type ModalProps = {
  open: boolean;
  onClose: () => void;
  size?: keyof typeof SIZE;
  className?: string; // extra layout
  children: ReactNode;
};

export default function Modal({ open, onClose, size = "md", className = "", children }: ModalProps) {
  return (
    <>
      <DimmedCover open={open} onClick={onClose} />

      <div
        className={`fixed left-1/2 top-1/2 z-50 w-full max-h-[90vh] -translate-x-1/2 -translate-y-1/2 overflow-y-auto bg-surface-container-low shadow-xl transition duration-300 ${SIZE[size]} ${className} ${
          open ? "opacity-100 scale-100" : "opacity-0 scale-95 pointer-events-none"
        }`}
      >
        {children}
      </div>
    </>
  );
}
