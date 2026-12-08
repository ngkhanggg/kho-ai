import { ArrowLeft } from "lucide-react";
import type { ReactNode } from "react";

type ButtonProps = {
  onClick?: () => void;
};

export default function BackArrow({onClick}: ButtonProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      className="flex justify-center items-center text-secondary border-2 rounded-lg"
    >
        <ArrowLeft />
    </button>
  );
}