import type { ReactNode } from "react";

type ButtonProps = {
  icon: ReactNode;
  text?: string;
  onClick?: () => void;
  buttonStyle?: string;
  disabled?: boolean;
};

export default function ButtonWithIcon({ icon, text="Button", onClick, buttonStyle, disabled }: ButtonProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      className={buttonStyle}
    >
      {icon}
      {text}
    </button>
  );
}