const range = (from: number, to: number) => Array.from({ length: to - from + 1}, (_, i) => from + i)

export function getPageRange( current: number, total: number, siblings = 1): (number | "ellipsis")[] {
    // Few pages
    if (total <= siblings * 2 + 5) return range(1, total);

    const left = Math.max(current - siblings, 1)
    const right = Math.min(current + siblings, total)

    const showLeftEllipsis = left > 2;
    const showRightEllipsis = right < total - 1;

    const edgeCount = 3 + 2 * siblings;

    if (!showLeftEllipsis && showRightEllipsis) {
        return [...range(1, edgeCount), "ellipsis", total];
    }

    if (showLeftEllipsis && !showRightEllipsis) {
        return [1, "ellipsis", ...range(total - edgeCount + 1, total)];
    }

    return [1, "ellipsis", ...range(left, right), "ellipsis", total];
}