import type { ReactNode } from "react";

type ButtonProps = {
  icon: ReactNode;
  text?: string;
  onClick?: () => void;
  buttonStyle?: string;
};

export default function ButtonWithIcon({ icon, text="Button", onClick, buttonStyle }: ButtonProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={buttonStyle}
    >
      {icon}
      {text}
    </button>
  );
}