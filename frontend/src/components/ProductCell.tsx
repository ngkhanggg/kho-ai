// "image + name" cell used by every product-ish table
import { useState } from "react";

export default function ProductCell({
  name,
  imageUrl,
}: {
  name: string;
  imageUrl?: string;
}) {
  const [failedUrl, setFailedUrl] = useState<string | null>(null);

  return (
    <div className="flex items-center gap-3">
      {imageUrl && failedUrl !== imageUrl ? (
        <img
          src={imageUrl}
          alt=""
          loading="lazy"
          onError={() => setFailedUrl(imageUrl)}
          className="h-8 w-8 shrink-0 rounded-lg object-cover"
        />
      ) : (
        <div className="h-8 w-8 shrink-0 rounded-lg bg-surface-container-high" />
      )}
      <span className="truncate">{name}</span>
    </div>
  );
}
