"""Rating service for node reputation."""
import uuid
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.node import Node
from app.models.rating import Rating


async def rate_node(
    db: AsyncSession,
    node_id: uuid.UUID,
    task_id: uuid.UUID,
    rater_id: uuid.UUID,
    score: int,
    comment: Optional[str] = None,
) -> Rating:
    """Rate a node after task completion."""
    rating = Rating(
        node_id=node_id,
        task_id=task_id,
        rater_id=rater_id,
        score=max(1, min(5, score)),
        comment=comment,
    )
    db.add(rating)
    await db.commit()
    await db.refresh(rating)

    # Recalculate reputation
    await calculate_reputation(db, node_id)

    return rating


async def calculate_reputation(db: AsyncSession, node_id: uuid.UUID) -> float:
    """Calculate node reputation as weighted average of ratings + task completion rate."""
    # Get average rating
    avg_result = await db.execute(
        select(func.avg(Rating.score)).where(Rating.node_id == node_id)
    )
    avg_rating = avg_result.scalar() or 0.0

    # Get node stats
    node_result = await db.execute(select(Node).where(Node.id == node_id))
    node = node_result.scalar_one_or_none()
    if not node:
        return 0.0

    # Weighted reputation: 70% ratings, 30% reliability score
    reputation = (avg_rating / 5.0) * 0.7 + node.reliability_score * 0.3

    # Update the node's owner reputation
    node.reliability_score = min(1.0, reputation)
    await db.commit()

    return reputation
