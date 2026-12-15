import type { ReactNode } from "react";

type ButtonProps = {
  text?: string;
  onClick?: () => void;
  buttonStyle?: string;
};

export default function ButtonWithoutIcon({ text="Button", onClick, buttonStyle }: ButtonProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={buttonStyle}
    >
      {text}
    </button>
  );
}