from decimal import Decimal

from sqlalchemy import CheckConstraint, Integer, Numeric, UniqueConstraint, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class CartItem(Base):
    __tablename__ = "cart_items"
    __table_args__ = (
        UniqueConstraint('user_id', 'product_id', name='unique_user_product'),
        CheckConstraint("quantity > 0", name="check_positive_quantity"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    product_id: Mapped[int] = mapped_column(
        Integer, index=True, nullable=False
    )
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    user_id: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
    price_at_add: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), default=Decimal("0.00"), nullable=False
    )
class Currency(Base):
    __tablename__ = "currencies"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    code: Mapped[str] = mapped_column(nullable=False, index=True, unique=True)
    symbol: Mapped[str]
    is_active: Mapped[bool] = mapped_column(default=True)
    is_default: Mapped[bool] = mapped_column(default=False, index=True)

class CartSettings(Base):
    __tablename__ = "cart_settings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, index=True, nullable=False, unique=True
    )
    currency_code: Mapped[int] = mapped_column(
        ForeignKey("currencies.code"), index=True, nullable=False
    )

Index('idx_currencies_single_default',
      Currency.is_default,
      postgresql_where=Currency.is_default.is_(True),
      unique=True)
