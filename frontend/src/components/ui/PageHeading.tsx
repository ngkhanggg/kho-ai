import type { ReactNode } from "react";

type PageHeadingProps = {
  title: string;
  info?: ReactNode; // beside the title, e.g. an InfoTooltip
  subtitle?: ReactNode;
};

export default function PageHeading({ title, info, subtitle }: PageHeadingProps) {
  const heading = <h1 className="text-scrim-shadow text-3xl font-semibold">{title}</h1>;
  if (!info && !subtitle) return heading;

  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center gap-3">
        {heading}
        {info}
      </div>
      {subtitle}
    </div>
  );
}
