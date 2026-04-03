from sqlalchemy import Boolean, Column, Float, Integer, String

from app.database import Base


class UserProfileSettings(Base):
    __tablename__ = "user_profile_settings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True, nullable=False)
    display_name = Column(String, nullable=True)
    email = Column(String, nullable=True)
    risk_tolerance = Column(String, default="medium")  # low / medium / high
    max_trade_amount = Column(Float, default=1000.0)
    auto_trading_enabled = Column(Boolean, default=False)
    preferred_currency = Column(String, default="USD")
    notification_enabled = Column(Boolean, default=True)
