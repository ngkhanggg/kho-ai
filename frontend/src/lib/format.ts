// "07 Dec 2026, 14:05"
export const formatDateTime = (iso: string) =>
  new Date(iso).toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });

// 67000 -> "67,000"
export const formatNumber = (n: number) => n.toLocaleString("en-US");
