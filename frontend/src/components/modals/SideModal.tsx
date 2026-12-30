import { X } from "lucide-react";
import type { ReactNode } from "react";
import DimmedCover from "@/components/modals/DimmedCover";

type SideModalProps = {
  open: boolean;
  onClose: () => void;
  title: string;
  children?: ReactNode; // render nothing until there is data; the panel itself stays mounted for the slide animation
};

// Right-hand detail panel (product detail, inventory detail, ...)
export default function SideModal({ open, onClose, title, children }: SideModalProps) {
  return (
    <>
      <DimmedCover open={open} onClick={onClose} />

      <aside
        className={`min-w-1/3 fixed right-0 top-0 z-50 h-screen w-96 overflow-y-auto bg-surface p-6 shadow-xl transition-transform duration-300 ${
          open ? "translate-x-0" : "translate-x-full"
        }`}
      >
        <div className="flex justify-between">
          <h1 className="text-xl font-semibold">{title}</h1>
          <button type="button" onClick={onClose} aria-label="Close" className="mb-4 cursor-pointer">
            <X />
          </button>
        </div>
        {children}
      </aside>
    </>
  );
}
