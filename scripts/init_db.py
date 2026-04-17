#!/usr/bin/env python3
"""初始化数据库 — 创建所有表"""

import asyncio
import sys
from pathlib import Path

# 添加项目根目录到 path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from data.db import get_pool, close_pool


async def init_db() -> None:
    """执行迁移SQL"""
    pool = await get_pool()

    migration_path = Path(__file__).resolve().parent.parent / "data" / "migrations" / "001_init.sql"
    sql = migration_path.read_text(encoding="utf-8")

    async with pool.acquire() as conn:
        await conn.execute(sql)

    print("数据库初始化完成")
    await close_pool()


if __name__ == "__main__":
    asyncio.run(init_db())
