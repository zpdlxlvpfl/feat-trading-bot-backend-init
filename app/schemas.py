from typing import Literal, Optional

from pydantic import BaseModel, EmailStr, Field


class UserProfileSettingsBase(BaseModel):
    display_name: Optional[str] = None
    email: Optional[EmailStr] = None
    risk_tolerance: Literal["low", "medium", "high"] = "medium"
    max_trade_amount: float = Field(default=1000.0, gt=0)
    auto_trading_enabled: bool = False
    preferred_currency: str = "USD"
    notification_enabled: bool = True


class UserProfileSettingsCreate(UserProfileSettingsBase):
    user_id: str


class UserProfileSettingsUpdate(UserProfileSettingsBase):
    pass


class UserProfileSettingsResponse(UserProfileSettingsBase):
    id: int
    user_id: str

    model_config = {"from_attributes": True}
