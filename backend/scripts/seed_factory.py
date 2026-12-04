from abc import ABC, abstractmethod
from collections.abc import Sequence
from pathlib import Path
from typing import Protocol
from uuid import UUID

from sqlalchemy.orm import Session

from app.db import make_engine

from .seed_catalog import ImportCatalogSeed
from .seed_demo_account import DEMO_EMAIL, DEMO_PASSWORD, get_demo_shop, lock_shop
from .seed_inventory import ClearInventorySeed


class SeedOperation(Protocol):
    def run(self, db: Session, shop_id: UUID) -> str: ...


class SeedFactory(ABC):
    creates_demo_account = False

    @abstractmethod
    def create_seed(self) -> SeedOperation:
        """Create the operation that runs after the target shop is validated."""

    def run(self, *, shop_id: UUID | None = None) -> None:
        seed = self.create_seed()
        engine = make_engine()
        try:
            with Session(engine) as db, db.begin():
                target_id = shop_id or get_demo_shop(db, create=self.creates_demo_account)
                if target_id is None:
                    print("Demo shop does not exist.")
                    return
                lock_shop(db, target_id)
                result = seed.run(db, target_id)
        finally:
            engine.dispose()

        print(f"{result} Shop ID: {target_id}")
        if shop_id is None and self.creates_demo_account:
            print(f"Log in with {DEMO_EMAIL} / {DEMO_PASSWORD}")


class ImportSeedFactory(SeedFactory):
    creates_demo_account = True

    def __init__(self, data_dir: Path, skus: Sequence[str] | None):
        self.data_dir = data_dir
        self.skus = skus

    def create_seed(self) -> ImportCatalogSeed:
        return ImportCatalogSeed(self.data_dir, self.skus)


class ClearSeedFactory(SeedFactory):
    def create_seed(self) -> ClearInventorySeed:
        return ClearInventorySeed()
