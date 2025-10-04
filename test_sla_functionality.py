#!/usr/bin/env python3
"""
Comprehensive test script for SLA functionality
Tests timer operations, SLA calculations, and business hours logic
"""

import asyncio
import sys
import os
from datetime import datetime, timezone, timedelta
from typing import List

# Add the api directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

from api.models.ticket import Timer
from api.services.sla import (
    used_seconds_inclusive, 
    remaining_seconds_inclusive, 
    running_now,
    get_sla_status
)
from api.services.tenant_sla import calculate_ticket_sla
from api.services.biztime import working_seconds_between


async def test_timer_creation():
    """Test basic timer creation and properties"""
    print("🧪 Testing Timer Creation...")
    
    now = datetime.now(timezone.utc)
    timer = Timer(
        from_ts=now,
        to_ts=None,
        state="RUNNING"
    )
    
    assert timer.from_ts == now
    assert timer.to_ts is None
    assert timer.state == "RUNNING"
    print("✅ Timer creation: PASSED")


async def test_used_seconds_calculation():
    """Test used seconds calculation with different timer scenarios"""
    print("\n🧪 Testing Used Seconds Calculation...")
    
    # Use a weekday for testing (Monday = 0)
    now = datetime.now(timezone.utc)
    # Adjust to Monday if it's weekend
    if now.weekday() >= 5:  # Saturday or Sunday
        days_to_monday = (7 - now.weekday()) % 7
        if days_to_monday == 0:
            days_to_monday = 1
        now = now + timedelta(days=days_to_monday)
    
    # Test 1: Closed timer (2 hours)
    timers_closed = [
        Timer(
            from_ts=now - timedelta(hours=2),
            to_ts=now,
            state="RUNNING"
        )
    ]
    
    used_closed = await used_seconds_inclusive(timers_closed)
    print(f"   Closed timer (2h): {used_closed} seconds")
    assert used_closed == 7200, f"Expected 7200 seconds, got {used_closed}"
    
    # Test 2: Open timer (1 hour running)
    timers_open = [
        Timer(
            from_ts=now - timedelta(hours=1),
            to_ts=None,
            state="RUNNING"
        )
    ]
    
    used_open = await used_seconds_inclusive(timers_open, now=now)
    print(f"   Open timer (1h): {used_open} seconds")
    # Should be approximately 3600 seconds (1 hour)
    assert 3500 <= used_open <= 3700, f"Expected ~3600 seconds, got {used_open}"
    
    # Test 3: Multiple timers
    timers_multiple = [
        Timer(
            from_ts=now - timedelta(hours=2),
            to_ts=now - timedelta(hours=1),
            state="RUNNING"
        ),
        Timer(
            from_ts=now - timedelta(minutes=30),
            to_ts=None,
            state="RUNNING"
        )
    ]
    
    used_multiple = await used_seconds_inclusive(timers_multiple, now=now)
    print(f"   Multiple timers: {used_multiple} seconds")
    # Should be approximately 1.5 hours (5400 seconds)
    assert 5300 <= used_multiple <= 5500, f"Expected ~5400 seconds, got {used_multiple}"
    
    print("✅ Used seconds calculation: PASSED")


async def test_remaining_seconds_calculation():
    """Test remaining seconds calculation"""
    print("\n🧪 Testing Remaining Seconds Calculation...")
    
    # Use a weekday for testing
    now = datetime.now(timezone.utc)
    if now.weekday() >= 5:  # Saturday or Sunday
        days_to_monday = (7 - now.weekday()) % 7
        if days_to_monday == 0:
            days_to_monday = 1
        now = now + timedelta(days=days_to_monday)
    
    # Test 1: 4-hour SLA with 1 hour used
    timers = [
        Timer(
            from_ts=now - timedelta(hours=1),
            to_ts=None,
            state="RUNNING"
        )
    ]
    
    remaining = await remaining_seconds_inclusive(4, timers, now=now)  # 4 hours SLA
    print(f"   4h SLA, 1h used: {remaining} seconds remaining")
    # Should be approximately 3 hours (10800 seconds)
    assert 10700 <= remaining <= 10900, f"Expected ~10800 seconds, got {remaining}"
    
    # Test 2: 1-hour SLA with 1.5 hours used (over SLA)
    timers_over = [
        Timer(
            from_ts=now - timedelta(hours=1, minutes=30),
            to_ts=None,
            state="RUNNING"
        )
    ]
    
    remaining_over = await remaining_seconds_inclusive(1, timers_over, now=now)  # 1 hour SLA
    print(f"   1h SLA, 1.5h used: {remaining_over} seconds remaining")
    # Should be negative (over SLA)
    assert remaining_over < 0, f"Expected negative remaining time, got {remaining_over}"
    
    print("✅ Remaining seconds calculation: PASSED")


async def test_running_status():
    """Test running status detection"""
    print("\n🧪 Testing Running Status Detection...")
    
    now = datetime.now(timezone.utc)
    
    # Test 1: No running timers
    timers_stopped = [
        Timer(
            from_ts=now - timedelta(hours=1),
            to_ts=now,
            state="RUNNING"
        )
    ]
    
    is_running_stopped = running_now(timers_stopped)
    assert not is_running_stopped, "Should not be running"
    
    # Test 2: Running timer
    timers_running = [
        Timer(
            from_ts=now - timedelta(hours=1),
            to_ts=None,
            state="RUNNING"
        )
    ]
    
    is_running_active = running_now(timers_running)
    assert is_running_active, "Should be running"
    
    print("✅ Running status detection: PASSED")


async def test_sla_status_comprehensive():
    """Test comprehensive SLA status calculation"""
    print("\n🧪 Testing Comprehensive SLA Status...")
    
    # Use a weekday for testing
    now = datetime.now(timezone.utc)
    if now.weekday() >= 5:  # Saturday or Sunday
        days_to_monday = (7 - now.weekday()) % 7
        if days_to_monday == 0:
            days_to_monday = 1
        now = now + timedelta(days=days_to_monday)
    
    # Test scenario: 2-hour SLA with 1 hour used
    timers = [
        Timer(
            from_ts=now - timedelta(hours=1),
            to_ts=None,
            state="RUNNING"
        )
    ]
    
    sla_status = await get_sla_status(2, timers, now=now)  # 2 hours SLA
    
    print(f"   SLA Status: {sla_status}")
    
    # Verify all required fields
    assert "sla_hours" in sla_status
    assert "used_seconds" in sla_status
    assert "remaining_seconds" in sla_status
    assert "used_percentage" in sla_status
    assert "remaining_percentage" in sla_status
    assert "status" in sla_status
    assert "total_sla_seconds" in sla_status
    
    # Verify values
    assert sla_status["sla_hours"] == 2
    assert sla_status["total_sla_seconds"] == 7200  # 2 hours
    assert 3500 <= sla_status["used_seconds"] <= 3700  # ~1 hour
    assert 3500 <= sla_status["remaining_seconds"] <= 3700  # ~1 hour remaining
    assert sla_status["status"] in ["HEALTHY", "WARNING", "CRITICAL", "OVER_SLA"]
    
    print("✅ Comprehensive SLA status: PASSED")


async def test_business_hours_calculation():
    """Test business hours calculation"""
    print("\n🧪 Testing Business Hours Calculation...")
    
    # Use a weekday for testing
    now = datetime.now(timezone.utc)
    if now.weekday() >= 5:  # Saturday or Sunday
        days_to_monday = (7 - now.weekday()) % 7
        if days_to_monday == 0:
            days_to_monday = 1
        now = now + timedelta(days=days_to_monday)
    
    # Test business hours calculation between two times
    start_time = now - timedelta(hours=2)
    end_time = now
    
    # This should work with the fallback calculation (24/7)
    business_seconds = await working_seconds_between(start_time, end_time)
    print(f"   Business seconds between {start_time} and {end_time}: {business_seconds}")
    
    # Should be approximately 2 hours (7200 seconds)
    assert 7000 <= business_seconds <= 7400, f"Expected ~7200 seconds, got {business_seconds}"
    
    print("✅ Business hours calculation: PASSED")


async def test_edge_cases():
    """Test edge cases and error conditions"""
    print("\n🧪 Testing Edge Cases...")
    
    # Test 1: Empty timer list
    empty_timers = []
    used_empty = await used_seconds_inclusive(empty_timers)
    assert used_empty == 0, f"Expected 0 seconds for empty timers, got {used_empty}"
    
    # Test 2: Zero SLA hours
    now = datetime.now(timezone.utc)
    if now.weekday() >= 5:  # Saturday or Sunday
        days_to_monday = (7 - now.weekday()) % 7
        if days_to_monday == 0:
            days_to_monday = 1
        now = now + timedelta(days=days_to_monday)
    timers = [
        Timer(
            from_ts=now - timedelta(hours=1),
            to_ts=None,
            state="RUNNING"
        )
    ]
    
    remaining_zero = await remaining_seconds_inclusive(0, timers)
    assert remaining_zero == 0, f"Expected 0 remaining for 0 SLA hours, got {remaining_zero}"
    
    # Test 3: Timer with same start and end time
    timers_instant = [
        Timer(
            from_ts=now,
            to_ts=now,
            state="RUNNING"
        )
    ]
    
    used_instant = await used_seconds_inclusive(timers_instant)
    assert used_instant == 0, f"Expected 0 seconds for instant timer, got {used_instant}"
    
    print("✅ Edge cases: PASSED")


async def test_timer_scenarios():
    """Test realistic timer scenarios"""
    print("\n🧪 Testing Realistic Timer Scenarios...")
    
    now = datetime.now(timezone.utc)
    if now.weekday() >= 5:  # Saturday or Sunday
        days_to_monday = (7 - now.weekday()) % 7
        if days_to_monday == 0:
            days_to_monday = 1
        now = now + timedelta(days=days_to_monday)
    
    # Scenario 1: Work session with breaks
    timers_work_session = [
        Timer(
            from_ts=now - timedelta(hours=3),
            to_ts=now - timedelta(hours=2),
            state="RUNNING"
        ),
        Timer(
            from_ts=now - timedelta(hours=1),
            to_ts=None,
            state="RUNNING"
        )
    ]
    
    used_work = await used_seconds_inclusive(timers_work_session, now=now)
    print(f"   Work session with breaks: {used_work} seconds used")
    assert 7000 <= used_work <= 7500, f"Expected ~7200 seconds, got {used_work}"
    
    # Scenario 2: Overtime work (over SLA)
    timers_overtime = [
        Timer(
            from_ts=now - timedelta(hours=3),
            to_ts=None,
            state="RUNNING"
        )
    ]
    
    remaining_overtime = await remaining_seconds_inclusive(2, timers_overtime, now=now)  # 2h SLA
    print(f"   Overtime work: {remaining_overtime} seconds remaining")
    assert remaining_overtime < 0, f"Expected negative remaining time, got {remaining_overtime}"
    
    print("✅ Realistic timer scenarios: PASSED")


async def run_all_tests():
    """Run all tests"""
    print("🚀 Starting Comprehensive SLA Functionality Tests")
    print("=" * 60)
    
    try:
        await test_timer_creation()
        await test_used_seconds_calculation()
        await test_remaining_seconds_calculation()
        await test_running_status()
        await test_sla_status_comprehensive()
        await test_business_hours_calculation()
        await test_edge_cases()
        await test_timer_scenarios()
        
        print("\n" + "=" * 60)
        print("🎉 ALL TESTS PASSED! SLA functionality is working correctly.")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


if __name__ == "__main__":
    success = asyncio.run(run_all_tests())
    sys.exit(0 if success else 1)
