from uuid import UUID

from app.db.session import build_session_factory
from app.models import ExpenseCategory, Merchant
from sqlalchemy import select

MERCHANTS = (
    (
        UUID("00000000-0000-4000-8000-000000000001"),
        "Synthetic Chai Corner",
        "food_beverage",
    ),
    (UUID("00000000-0000-4000-8000-000000000002"), "Synthetic Book Stall", "retail"),
)
CATEGORIES = (
    (UUID("00000000-0000-4000-8000-000000000101"), "CAT-RENT", "Rent", 10),
    (UUID("00000000-0000-4000-8000-000000000102"), "CAT-SUPPLY", "Supplies", 20),
    (UUID("00000000-0000-4000-8000-000000000103"), "CAT-UTIL", "Utilities", 30),
    (UUID("00000000-0000-4000-8000-000000000104"), "CAT-OTHER", "Other", 40),
)


def seed() -> None:
    factory = build_session_factory()
    with factory.begin() as session:
        for merchant_id, display_name, business_type in MERCHANTS:
            merchant = session.get(Merchant, merchant_id)
            if merchant is None:
                session.add(
                    Merchant(
                        id=merchant_id,
                        display_name=display_name,
                        business_type=business_type,
                        currency_code="INR",
                        timezone="Asia/Kolkata",
                    )
                )

        for category_id, key, name, order in CATEGORIES:
            category = session.scalar(
                select(ExpenseCategory).where(ExpenseCategory.category_key == key)
            )
            if category is None:
                session.add(
                    ExpenseCategory(
                        id=category_id,
                        category_key=key,
                        category_name=name,
                        is_active=True,
                        display_order=order,
                    )
                )


if __name__ == "__main__":
    seed()
