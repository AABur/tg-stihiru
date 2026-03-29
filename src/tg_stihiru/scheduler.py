"""Schedule computation and APScheduler setup."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable, Coroutine
from datetime import time
from typing import Any

import pytz
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from tg_stihiru.config import Config

logger = logging.getLogger(__name__)


def compute_slots(start: time, end: time, interval_hours: int) -> list[tuple[int, int]]:
    """Compute daily publish time slots.

    Args:
        start: First slot time (e.g. 09:00).
        end: Last allowed slot time (e.g. 21:00).
        interval_hours: Hours between consecutive slots.

    Returns:
        List of (hour, minute) tuples, inclusive of start and end if they align.
    """
    slots: list[tuple[int, int]] = []
    current_minutes = start.hour * 60 + start.minute
    end_minutes = end.hour * 60 + end.minute
    while current_minutes <= end_minutes:
        slots.append((current_minutes // 60, current_minutes % 60))
        current_minutes += interval_hours * 60
    return slots


def setup_scheduler(
    job_fn: Callable[[], Coroutine[Any, Any, None]],
    config: Config,
) -> AsyncIOScheduler:
    """Create and configure the AsyncIOScheduler with daily publish slots.

    Args:
        job_fn: Async callable to invoke at each scheduled slot.
        config: Bot configuration with schedule parameters.

    Returns:
        Configured (but not yet started) AsyncIOScheduler.
    """
    tz = pytz.timezone(config.time_zone)
    # Pass the running event loop explicitly — required for Python 3.10+ compatibility
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = asyncio.get_event_loop()
    scheduler = AsyncIOScheduler(timezone=tz, event_loop=loop)

    slots = compute_slots(config.start_time, config.end_time, config.interval_hours)
    logger.info(
        "Scheduling %d daily slots in %s: %s",
        len(slots),
        config.time_zone,
        ", ".join(f"{h:02d}:{m:02d}" for h, m in slots),
    )

    for hour, minute in slots:
        scheduler.add_job(
            job_fn,
            CronTrigger(hour=hour, minute=minute, timezone=tz),
            misfire_grace_time=300,
        )

    return scheduler
