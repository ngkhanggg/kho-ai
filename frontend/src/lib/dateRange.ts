// lib/dateRange.ts
const VN_OFFSET = "+07:00";

// "2026-12-08" → "2026-12-08T00:00:00+07:00"
export const dayStart = (date: string) => `${date}T00:00:00${VN_OFFSET}`;

// "2026-12-08" → "2026-12-08T23:59:59.999999+07:00"
export const dayEnd = (date: string) => `${date}T23:59:59.999999${VN_OFFSET}`;

// "YYYY-MM-DD" strings sort correctly as plain text
export const isReversedRange = (from: string, to: string) =>
  Boolean(from && to && from > to);