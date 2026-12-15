type DimmedCoverProps = {
  open: boolean;
  onClick: () => void;
};

export default function DimmedCover({ open, onClick }: DimmedCoverProps) {
  return (
    <div
      onClick={onClick}
      className={`fixed inset-0 z-40 bg-black/50 transition-opacity duration-300 ${
        open ? "opacity-100" : "opacity-0 pointer-events-none"
      }`}
    />
  );
}