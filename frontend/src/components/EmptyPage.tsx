import { ReactNode } from "react";

export default function EmptyPage({
  icon,
  title,
  description,
  action,
}: {
  icon: ReactNode;
  title: string;
  description: string;
  action?: ReactNode;
}) {
  return (
    <section className="flex flex-1 justify-center items-center w-full h-full">
      <div className="flex min-h-[60vh] justify-center items-center gap-3 flex-col">
        {icon}
        <h2 className="text-2xl font-semibold text-scrim-shadow">{title}</h2>
        <p className="text-sm text-scrim-shadow">{description}</p>
        {action}
      </div>
    </section>
  );
}
