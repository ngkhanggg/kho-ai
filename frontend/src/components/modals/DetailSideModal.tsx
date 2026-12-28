import { Fragment, type ReactNode } from "react";
import SideModal from "@/components/modals/SideModal";

export type Field<T> = {
  label: string;
  render: (item: T) => ReactNode;
};

type DetailSideModalProps<T> = {
  item: T | null; // the selected row; null before anything was selected
  open: boolean;
  onClose: () => void;
  title: string | ((item: T) => string);
  image?: (item: T) => { src: string; alt: string };
  media?: ReactNode;
  fields: Field<T>[];
};

// A detail panel for ANY row type
export default function DetailSideModal<T>({
  item,
  open,
  onClose,
  title,
  image,
  media,
  fields,
}: DetailSideModalProps<T>) {
  const picture = item && image ? image(item) : null;
  const heading = typeof title === "string" ? title : item ? title(item) : "";

  return (
    <SideModal open={open} onClose={onClose} title={heading}>
      {item && (
        <>
          {media}
          {picture?.src && (
            <img
              src={picture.src}
              alt={picture.alt}
              className="my-4 max-h-2/4 w-full rounded-3xl object-cover"
            />
          )}

          <dl className="grid grid-cols-3 gap-4">
            {fields.map((f) => (
              <Fragment key={f.label}>
                <dt>{f.label}</dt>
                <dd className="col-span-2 font-semibold text-sm">{f.render(item)}</dd>
              </Fragment>
            ))}
          </dl>
        </>
      )}
    </SideModal>
  );
}
