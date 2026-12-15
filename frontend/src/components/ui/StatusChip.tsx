import type { ReactNode } from "react";

const TONE = {
  safe: "bg-safe-container border-on-safe-container text-on-safe-container",
  error: "bg-error-container border-on-error-container text-on-error-container",
  warning:
    "bg-warning-container border-on-warning-container text-on-warning-container",
  primary:
    "bg-primary-container border-on-primary-container text-on-primary-container",
  neutral: "border-outline text-on-surface",
} as const;

export type ChipTone = keyof typeof TONE;

export default function StatusChip({
  tone,
  icon,
  children,
}: {
  tone: ChipTone;
  icon?: ReactNode;
  children: ReactNode;
}) {
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-3xl border px-4 py-1 ${TONE[tone]}`}
    >
      {icon}
      {children}
    </span>
  );
}
