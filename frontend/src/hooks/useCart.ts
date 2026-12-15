import { useState } from "react";
import { CartLine, SalesRecordingRow } from "../types/sales";

export function useCart() {
  const [lines, setLines] = useState<CartLine[]>([]);

  const limit = (l: CartLine, q: number) => (
    Math.min(1, q),
    Math.max(l.availableStock, 1)
  );

  const add = (p: SalesRecordingRow) =>
    setLines((prev) =>
      prev.some((l) => l.id === p.id)
        ? prev.map((l) =>
            l.id === p.id ? { ...l, quantity: limit(l, l.quantity + 1) } : l,
          )
        : [...prev, { ...p, quantity: 1 }],
    );

    const setQuantity = (id: string, q: number) =>
        setLines((prev) => prev.map((l) => (l.id === id ? {...l, quantity: limit(l, q)} : l)));

    const remove = (id: string) => setLines((prev) => prev.filter((l) => l.id !== id))
    const clear = () => setLines([]);

    const totalQuantity = lines.reduce((sum, l) => sum + l.quantity, 0);
    const totalPrice = lines.reduce((sum, l) => sum + l.unitPrice * l.quantity, 0);
    
    return { lines, add, setQuantity, remove, clear, totalQuantity, totalPrice };
}
