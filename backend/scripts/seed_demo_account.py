from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Shop, User
from app.security import hash_password, verify_password

DEMO_EMAIL = "demo@example.com"
DEMO_PASSWORD = "KhoAI-Demo-2026!"
DEMO_USER_ID = UUID("5b77f9d0-3466-49cd-9b8c-af43fb5d9906")


def get_demo_shop(db: Session, *, create: bool) -> UUID | None:
    # Serialize demo imports and clears, including when the account is absent.
    lock_key = int.from_bytes(DEMO_USER_ID.bytes[:8], "big", signed=True)
    db.execute(select(func.pg_advisory_xact_lock(lock_key)))

    user = db.scalar(select(User).where(func.lower(User.email) == DEMO_EMAIL))
    if user is None and not create:
        return None
    if user is None:
        shop = Shop(name="KhoAI Demo")
        db.add(shop)
        db.flush()
        user = User(
            user_id=DEMO_USER_ID,
            shop_id=shop.shop_id,
            full_name="KhoAI Demo Owner",
            email=DEMO_EMAIL,
            password_hash=hash_password(DEMO_PASSWORD),
        )
        db.add(user)
        db.flush()

    if user.user_id != DEMO_USER_ID:
        raise ValueError(f"{DEMO_EMAIL} is already in use by a different account")
    if create and not verify_password(DEMO_PASSWORD, user.password_hash):
        raise ValueError("The demo account password has changed")
    return user.shop_id


def lock_shop(db: Session, shop_id: UUID) -> None:
    query = select(Shop.shop_id).where(Shop.shop_id == shop_id).with_for_update()
    if db.scalar(query) is None:
        raise ValueError(f"Shop {shop_id} does not exist")
