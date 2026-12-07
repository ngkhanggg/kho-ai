// "image + name" cell used by every product-ish table
export default function ProductCell({
  name,
  imageUrl,
}: {
  name: string;
  imageUrl?: string;
}) {
  return (
    <div className="flex items-center gap-3">
      {imageUrl ? (
        <img src={imageUrl} alt="" className="h-8 w-8 shrink-0 rounded-lg object-cover" />
      ) : (
        <div className="h-8 w-8 shrink-0 rounded-lg bg-surface-container-high" />
      )}
      <span className="truncate">{name}</span>
    </div>
  );
}
