import type { ReactNode } from "react";

type ButtonProps = {
  text?: string;
  onClick?: () => void;
  buttonStyle?: string;
  disabled?: boolean;
};

export default function ButtonWithoutIcon({
  text = "Button",
  onClick,
  buttonStyle,
  disabled,
}: ButtonProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={buttonStyle}
      disabled={disabled}
    >
      {text}
    </button>
  );
}
