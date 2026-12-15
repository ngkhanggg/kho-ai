import { ReactElement, ReactHTMLElement, ReactNode } from "react";

export default function EmptyPage({
  icon,
  title,
  description,
  button_description,
  onAction,
}: {
  icon: ReactNode;
  title: string;
  description: string;
  button_description?: string;
  onAction?: () => void;
}) {
  return (
    <section className="flex flex-1 justify-center items-center w-full h-full">
      <div className="flex min-h-[60vh] justify-center items-center gap-3 flex-col">
        {icon}
        <h2 className="text-2xl font-semibold text-scrim-shadow">{title}</h2>
        <p className="text-sm text-scrim-shadow">{description}</p>
        {/* TODO: When merge, replace this with button component instance */}
        {button_description && (
          <button className="bg-primary text-white-text cursor-pointer text-sm font-semibold px-4 py-3 rounded-lg" onClick={onAction}>
            {button_description}
          </button>
        )}
      </div>
    </section>
  );
}
