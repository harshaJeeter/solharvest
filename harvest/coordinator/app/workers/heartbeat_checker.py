"""Periodic checker that marks nodes as offline if heartbeat timeout exceeded."""
import asyncio

from app.database import async_session
from app.services.node_service import deactivate_node, get_stale_nodes


async def check_heartbeats() -> None:
    """Check all online nodes for stale heartbeats and mark them offline."""
    async with async_session() as db:
        stale_nodes = await get_stale_nodes(db)
        for node in stale_nodes:
            await deactivate_node(db, node.id)


async def heartbeat_checker_loop() -> None:
    """Run the heartbeat checker loop indefinitely."""
    while True:
        try:
            await check_heartbeats()
        except Exception:
            pass
        await asyncio.sleep(30)
