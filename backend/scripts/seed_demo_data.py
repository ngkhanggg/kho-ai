from argparse import ArgumentParser
from pathlib import Path
from uuid import UUID

from .seed_factory import ClearSeedFactory, ImportSeedFactory

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "processed"
DEMO_SKUS = ("0108775015", "0108775044")


def run_menu() -> None:
    print("1. Import selected SKUs into the demo shop")
    print("2. Import all Parquet data into the demo shop")
    print("3. Clear the demo shop's products, stock and history")
    choice = input("Choose 1, 2 or 3: ").strip()
    if choice == "1":
        entry = input(f"Enter space-separated SKUs, or press Enter for {', '.join(DEMO_SKUS)}: ")
        ImportSeedFactory(DATA_DIR, entry.split() or DEMO_SKUS).run()
    elif choice == "2":
        ImportSeedFactory(DATA_DIR, None).run()
    elif choice == "3":
        print("This also removes products and stock changes made manually in the demo shop.")
        if input("Type CLEAR to confirm: ").strip() == "CLEAR":
            ClearSeedFactory().run()
        else:
            print("Clear canceled.")
    else:
        raise ValueError("Choose 1, 2 or 3")


def main() -> None:
    parser = ArgumentParser(description="Import or clear KhoAI demo data")
    parser.add_argument("data_dir", type=Path, nargs="?")
    parser.add_argument("shop_id", type=UUID, nargs="?")
    parser.add_argument("skus", nargs="*", metavar="SKU")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    try:
        if args.data_dir is not None:
            if args.shop_id is None or not args.skus:
                parser.error("provide DATA_DIR SHOP_ID SKU [SKU ...] to seed an existing shop")
            factory = ImportSeedFactory(args.data_dir, args.skus)
            if args.apply:
                factory.run(shop_id=args.shop_id)
            else:
                print(factory.create_seed().describe())
        elif args.apply:
            ImportSeedFactory(DATA_DIR, DEMO_SKUS).run()
        else:
            run_menu()
    except (ValueError, FileNotFoundError, EOFError) as exc:
        parser.exit(1, f"Seed failed: {exc or 'no input received'}\n")


if __name__ == "__main__":
    main()
