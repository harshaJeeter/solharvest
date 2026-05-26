"""Payment and wallet API endpoints."""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.config import settings
from app.database import get_db
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.payment import DepositRequest, TransactionResponse, WithdrawRequest

router = APIRouter(tags=["payments"])


@router.get("/wallet/balance")
async def get_balance(current_user: User = Depends(get_current_user)):
    """Get current user's SOL wallet balance."""
    return {
        "balance_sol": current_user.wallet_balance_sol,
        "solana_wallet": current_user.solana_wallet,
    }


@router.post("/wallet/deposit", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
async def deposit(
    deposit_data: DepositRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Record a deposit after on-chain transaction is verified."""
    # Create transaction record
    transaction = Transaction(
        user_id=current_user.id,
        tx_type="deposit",
        amount_sol=deposit_data.amount_sol,
        solana_signature=deposit_data.solana_signature,
        status="confirmed",
        description="SOL deposit",
    )
    db.add(transaction)

    # Update user balance
    current_user.wallet_balance_sol += deposit_data.amount_sol
    await db.commit()
    await db.refresh(transaction)

    return transaction


@router.post("/wallet/withdraw", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
async def withdraw(
    withdraw_data: WithdrawRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Initiate a withdrawal."""
    if current_user.wallet_balance_sol < withdraw_data.amount_sol:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient balance",
        )

    if withdraw_data.amount_sol < settings.MIN_PAYOUT_SOL:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Minimum withdrawal is {settings.MIN_PAYOUT_SOL} SOL",
        )

    # Calculate fee
    fee = withdraw_data.amount_sol * (settings.PLATFORM_FEE_PERCENT / 100.0)

    # Create transaction record
    transaction = Transaction(
        user_id=current_user.id,
        tx_type="withdrawal",
        amount_sol=withdraw_data.amount_sol,
        fee_sol=fee,
        status="pending",
        description=f"Withdrawal to {withdraw_data.destination_wallet}",
    )
    db.add(transaction)

    # Deduct from balance
    current_user.wallet_balance_sol -= withdraw_data.amount_sol
    await db.commit()
    await db.refresh(transaction)

    return transaction


@router.get("/transactions", response_model=List[TransactionResponse])
async def list_transactions(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get transaction history with pagination."""
    offset = (page - 1) * per_page
    result = await db.execute(
        select(Transaction)
        .where(Transaction.user_id == current_user.id)
        .order_by(Transaction.created_at.desc())
        .offset(offset)
        .limit(per_page)
    )
    transactions = result.scalars().all()
    return transactions
