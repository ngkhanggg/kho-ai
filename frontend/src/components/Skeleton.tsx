export default function Skeleton({ className = "" }: { className?: string }) {
  return (
    <div
      aria-hidden="true"
      className={`rounded-md bg-surface-container-highest motion-safe:animate-pulse ${className}`}
    />
  );
}
