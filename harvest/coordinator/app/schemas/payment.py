"""Payment-related Pydantic schemas."""
import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class DepositRequest(BaseModel):
    """Schema for recording a deposit."""
    amount_sol: float
    solana_signature: str


class WithdrawRequest(BaseModel):
    """Schema for initiating a withdrawal."""
    amount_sol: float
    destination_wallet: str


class TransactionResponse(BaseModel):
    """Schema for transaction response."""
    id: uuid.UUID
    tx_type: str
    amount_sol: float
    fee_sol: float = 0.0
    solana_signature: Optional[str] = None
    status: str = "pending"
    description: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}
