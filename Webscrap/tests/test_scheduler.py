"""Unit tests for Agent Scheduler Service and execution lock."""

from datetime import timedelta

import pytest

from app.agent.scheduler import AgentSchedulerService, CadenceType


@pytest.fixture
def scheduler():
    return AgentSchedulerService()


def test_scheduler_lock_prevents_overlap(scheduler):
    # First acquisition succeeds
    first = scheduler.acquire_run_lock("test_job_1")
    assert first is True
    assert scheduler.is_running is True

    # Second acquisition must fail (no overlapping runs)
    second = scheduler.acquire_run_lock("test_job_2")
    assert second is False

    # Release lock
    scheduler.release_run_lock()
    assert scheduler.is_running is False

    # Third acquisition now succeeds
    third = scheduler.acquire_run_lock("test_job_3")
    assert third is True
    scheduler.release_run_lock()


def test_scheduler_cadences_and_status(scheduler):
    status = scheduler.get_status()
    assert status["scheduler_active"] is True
    assert "critical_feeds_daily" in status["configured_cadences"]
    assert "routine_schemes_weekly" in status["configured_cadences"]

    next_date = scheduler.calculate_next_check(CadenceType.CRITICAL_FEEDS)
    assert next_date is not None

    scheduler.set_cadence_interval(CadenceType.CRITICAL_FEEDS, timedelta(hours=18))
    assert "18:00:00" in scheduler.get_cadence_settings()[CadenceType.CRITICAL_FEEDS.value]

