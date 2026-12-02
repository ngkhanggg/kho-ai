import { Funnel, Search } from "lucide-react";

export default function TableControl() {
  return (
    <>
      <div className="flex justify-between items-center py-4">
        <div className="flex flex-1 gap-2 bg-secondary-container p-4 rounded-lg">
          <Search /> Search by product name or SKU
        </div>

        <div className="flex flex-1 gap-8 justify-end">
          <div className="flex gap-2 bg-secondary-container p-4 rounded-lg">
            <Funnel /> Category: Category 1
          </div>
          <div className="flex gap-2 bg-secondary-container p-4 rounded-lg">
            <Funnel /> Status: Active
          </div>
        </div>
      </div>
      ;
    </>
  );
}
