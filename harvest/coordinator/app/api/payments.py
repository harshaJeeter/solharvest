"""Payment and wallet API endpoints."""
import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.config import settings
from app.database import get_db
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.payment import DepositRequest, TransactionResponse, WithdrawRequest
from app.utils.rate_limit import limiter

logger = logging.getLogger(__name__)

router = APIRouter(tags=["payments"])


@router.get("/wallet/balance")
async def get_balance(current_user: User = Depends(get_current_user)):
    """Get current user's SOL wallet balance."""
    return {
        "balance_sol": current_user.wallet_balance_sol,
        "solana_wallet": current_user.solana_wallet,
    }


@router.post("/wallet/deposit", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("10/minute")
async def deposit(
    request: Request,
    deposit_data: DepositRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Record a deposit after on-chain transaction is verified."""
    # Check if signature has already been used
    existing = await db.execute(
        select(Transaction).where(
            Transaction.solana_signature == deposit_data.solana_signature
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Transaction signature already used",
        )

    # Verify the transaction on-chain
    verified = await _verify_solana_transaction(
        signature=deposit_data.solana_signature,
        expected_amount_sol=deposit_data.amount_sol,
    )
    if not verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Transaction verification failed: transaction not found, not finalized, "
                   "amount mismatch, or recipient is not the platform wallet",
        )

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


async def _verify_solana_transaction(
    signature: str, expected_amount_sol: float
) -> bool:
    """Verify a Solana transaction on-chain.

    Checks that:
    - The transaction exists and is finalized
    - The transaction transfers the expected amount
    - The recipient is the platform wallet
    """
    import httpx

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.post(
                settings.SOLANA_RPC_URL,
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "getTransaction",
                    "params": [
                        signature,
                        {"encoding": "jsonParsed", "commitment": "finalized"},
                    ],
                },
            )
            if response.status_code != 200:
                logger.warning("Solana RPC returned status %d", response.status_code)
                return False

            data = response.json()
            result = data.get("result")
            if result is None:
                logger.warning("Transaction %s not found or not finalized", signature)
                return False

            # Check that the transaction did not fail
            meta = result.get("meta", {})
            if meta.get("err") is not None:
                logger.warning("Transaction %s has error: %s", signature, meta["err"])
                return False

            # Verify amount and recipient by inspecting post/pre balances
            # or parsed instructions. For SOL transfers, check the instructions.
            transaction_data = result.get("transaction", {})
            message = transaction_data.get("message", {})
            instructions = message.get("instructions", [])

            expected_lamports = int(expected_amount_sol * 1_000_000_000)

            for instruction in instructions:
                parsed = instruction.get("parsed")
                if not parsed:
                    continue
                if isinstance(parsed, dict):
                    info = parsed.get("info", {})
                    # Check for system program transfer
                    if parsed.get("type") == "transfer":
                        lamports = info.get("lamports", 0)
                        destination = info.get("destination", "")
                        # Verify recipient matches platform wallet
                        # and amount matches expected exactly
                        if (
                            lamports == expected_lamports
                            and destination == settings.PLATFORM_WALLET_ADDRESS
                        ):
                            return True

            logger.warning(
                "Transaction %s does not contain a valid transfer of %.4f SOL",
                signature,
                expected_amount_sol,
            )
            return False

    except Exception as e:
        logger.error("Solana transaction verification error: %s", e)
        return False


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
