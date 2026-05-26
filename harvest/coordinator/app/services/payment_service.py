"""Payment service for SOL transactions."""
import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.transaction import Transaction
from app.models.user import User


async def process_deposit(
    db: AsyncSession,
    user_id: uuid.UUID,
    amount_sol: float,
    solana_signature: str,
) -> Transaction:
    """Process and record a SOL deposit."""
    transaction = Transaction(
        user_id=user_id,
        tx_type="deposit",
        amount_sol=amount_sol,
        solana_signature=solana_signature,
        status="confirmed",
        description="SOL deposit",
    )
    db.add(transaction)

    # Update user balance
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user:
        user.wallet_balance_sol += amount_sol

    await db.commit()
    await db.refresh(transaction)
    return transaction


async def process_withdrawal(
    db: AsyncSession,
    user_id: uuid.UUID,
    amount_sol: float,
    destination_wallet: str,
) -> Optional[Transaction]:
    """Process a SOL withdrawal."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user or user.wallet_balance_sol < amount_sol:
        return None

    fee = calculate_platform_fee(amount_sol)

    transaction = Transaction(
        user_id=user_id,
        tx_type="withdrawal",
        amount_sol=amount_sol,
        fee_sol=fee,
        status="pending",
        description=f"Withdrawal to {destination_wallet}",
    )
    db.add(transaction)

    user.wallet_balance_sol -= amount_sol
    await db.commit()
    await db.refresh(transaction)
    return transaction


async def create_escrow(
    db: AsyncSession,
    user_id: uuid.UUID,
    task_id: uuid.UUID,
    amount_sol: float,
) -> Transaction:
    """Create an escrow transaction for a task."""
    transaction = Transaction(
        user_id=user_id,
        task_id=task_id,
        tx_type="escrow",
        amount_sol=amount_sol,
        status="held",
        description="Task escrow",
    )
    db.add(transaction)

    # Deduct from user balance
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user:
        user.wallet_balance_sol -= amount_sol

    await db.commit()
    await db.refresh(transaction)
    return transaction


async def release_escrow(
    db: AsyncSession,
    task_id: uuid.UUID,
    provider_id: uuid.UUID,
) -> Optional[Transaction]:
    """Release escrow funds to the provider after task completion."""
    result = await db.execute(
        select(Transaction).where(
            Transaction.task_id == task_id,
            Transaction.tx_type == "escrow",
            Transaction.status == "held",
        )
    )
    escrow = result.scalar_one_or_none()
    if not escrow:
        return None

    fee = calculate_platform_fee(escrow.amount_sol)
    payout_amount = escrow.amount_sol - fee

    # Update escrow status
    escrow.status = "released"
    escrow.fee_sol = fee

    # Credit provider
    provider_result = await db.execute(select(User).where(User.id == provider_id))
    provider = provider_result.scalar_one_or_none()
    if provider:
        provider.wallet_balance_sol += payout_amount
        provider.total_earned_sol += payout_amount

    await db.commit()
    await db.refresh(escrow)
    return escrow


def calculate_platform_fee(amount_sol: float) -> float:
    """Calculate the platform fee for a transaction."""
    return amount_sol * (settings.PLATFORM_FEE_PERCENT / 100.0)
