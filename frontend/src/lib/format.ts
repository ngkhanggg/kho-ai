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

// 1 -> "1st", 2 -> "2nd", 11 -> "11th", 23 -> "23rd"
const ordinal = (n: number) => {
  const lastTwo = n % 100;
  if (lastTwo >= 11 && lastTwo <= 13) return `${n}th`;
  return `${n}${["th", "st", "nd", "rd"][n % 10] ?? "th"}`;
};

// "May 7th, 2026 23:59"
export const formatOrdinalDateTime = (iso: string) => {
  const d = new Date(iso);
  const month = d.toLocaleString("en-US", { month: "short" });
  const time = d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
  return `${month} ${ordinal(d.getDate())}, ${d.getFullYear()} ${time}`;
};

// "2027-01" -> a local date in that month (new Date("2027-01") is UTC and can shift a month)
const periodDate = (period: string) => {
  const [year, month] = period.split("-").map(Number);
  return new Date(year, month - 1);
};

// "2027-01" -> "January 2027"
export const formatPeriod = (period: string) =>
  periodDate(period).toLocaleString("en-US", { month: "long", year: "numeric" });

// "2027-01" -> "January"
export const formatPeriodMonth = (period: string) =>
  periodDate(period).toLocaleString("en-US", { month: "long" });
