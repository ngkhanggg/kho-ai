import type { ReactNode } from "react";

const TONE = {
  safe: "bg-safe-container border-on-safe-container text-on-safe-container",
  error: "bg-error-container border-on-error-container text-on-error-container",
} as const;

// One pill for every status in the app (product Active/Inactive, stock Normal/Low, ...)
export default function StatusChip({
  tone,
  children,
}: {
  tone: keyof typeof TONE;
  children: ReactNode;
}) {
  return (
    <span className={`rounded-3xl border px-4 py-1 ${TONE[tone]}`}>{children}</span>
  );
}
