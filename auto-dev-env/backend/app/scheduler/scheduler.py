from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.executors.asyncio import AsyncIOExecutor

from app.core.config import settings

scheduler = AsyncIOScheduler()


def init_scheduler():
    """Initialize APScheduler with PostgreSQL jobstore"""
    jobstore = SQLAlchemyJobStore(
        url=settings.database_url.replace("asyncpg", "psycopg"),
        engine_options={"pool_pre_ping": True},
    )

    executor = AsyncIOExecutor()

    scheduler.configure(
        jobstores={"default": jobstore},
        executors={"default": executor},
        job_defaults={"coalesce": True, "max_instances": 1},
        timezone="UTC",
    )

    return scheduler


async def start_scheduler():
    """Start the scheduler"""
    if not scheduler.running:
        scheduler.start()


async def stop_scheduler():
    """Stop the scheduler"""
    if scheduler.running:
        scheduler.shutdown()
