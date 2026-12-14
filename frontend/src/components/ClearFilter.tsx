import type { ReactNode } from "react";

type ButtonProps = {
  text?: string;
  onClick?: () => void;
};

export default function ClearFilter({ text="Clear Filter", onClick }: ButtonProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      className="text-secondary underline underline-offset-8"
    >
      {text}
    </button>
  );
}