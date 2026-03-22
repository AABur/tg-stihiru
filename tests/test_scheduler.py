"""Tests for schedule slot computation and scheduler setup."""

from __future__ import annotations

from datetime import time
from unittest.mock import AsyncMock

from tg_stihiru.config import Config
from tg_stihiru.scheduler import compute_slots, setup_scheduler


def test_standard_schedule():
    """09:00 to 21:00 every 3 hours produces 5 slots."""
    slots = compute_slots(time(9, 0), time(21, 0), 3)
    assert slots == [(9, 0), (12, 0), (15, 0), (18, 0), (21, 0)]


def test_single_slot_when_start_equals_end():
    """When start == end, exactly one slot is returned."""
    slots = compute_slots(time(10, 0), time(10, 0), 1)
    assert slots == [(10, 0)]


def test_last_slot_does_not_exceed_end():
    """No slot is scheduled past the end time."""
    slots = compute_slots(time(9, 0), time(20, 0), 3)
    hours = [h for h, _ in slots]
    assert max(hours) <= 20


def test_interval_2():
    """Interval of 2 hours produces correct slots."""
    slots = compute_slots(time(8, 0), time(12, 0), 2)
    assert slots == [(8, 0), (10, 0), (12, 0)]


def test_interval_larger_than_window():
    """When interval > window, only start slot is returned."""
    slots = compute_slots(time(9, 0), time(10, 0), 5)
    assert slots == [(9, 0)]


def test_setup_scheduler_creates_correct_number_of_jobs():
    """setup_scheduler registers one job per computed slot."""
    config = Config(
        token="t",
        channel_id="@c",
        time_zone="Europe/Moscow",
        start_time=time(9, 0),
        end_time=time(21, 0),
        interval_hours=3,
        authors=["a"],
    )
    job_fn = AsyncMock()
    scheduler = setup_scheduler(job_fn, config)
    expected_slots = compute_slots(time(9, 0), time(21, 0), 3)
    assert len(scheduler.get_jobs()) == len(expected_slots)
