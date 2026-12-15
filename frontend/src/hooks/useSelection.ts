import { useState } from "react";

export function useSelection(visibleIds: string[], initialIds: string[] = []) {
    const [selected, setSelected] = useState<Set<string>>(() => new Set(initialIds));

    const allSelected = visibleIds.length > 0 && visibleIds.every((id) => selected.has(id));
    const someSelected = visibleIds.some((id) => selected.has(id));

    const toggle = (id: string) =>
        setSelected((prev) => {
            const next = new Set(prev);
            if (next.has(id)) next.delete(id);
            else next.add(id);
            return next;
        });
    
    const toggleAll = () => {
            setSelected((prev) => {
                const next = new Set(prev);
                for (const id of visibleIds) {
                    if (allSelected) next.delete(id);
                    else next.add(id);
                }
                return next;
            })
        }
    
    return {
        selected,
        count: selected.size,
        isSelected: (id: string) => selected.has(id),
        toggle,
        toggleAll,
        allSelected,
        someSelected,
        clear: () => setSelected(new Set())
    };
}

export type Selection = ReturnType<typeof useSelection>;