#!/usr/bin/env python3
"""
Debug script to test timezone handling
"""

import asyncio
import sys
import os
from datetime import datetime, timezone, timedelta

# Add the api directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

from api.models.ticket import Timer
from api.services.sla import used_seconds_inclusive
from api.services.biztime import working_seconds_between, to_ist


async def debug_timezone():
    """Debug timezone handling"""
    print("🔍 Debugging timezone handling")
    print("=" * 50)
    
    # Use a weekday for testing
    now = datetime.now(timezone.utc)
    if now.weekday() >= 5:  # Saturday or Sunday
        days_to_monday = (7 - now.weekday()) % 7
        if days_to_monday == 0:
            days_to_monday = 1
        now = now + timedelta(days=days_to_monday)
    
    # Create an open timer (1 hour ago)
    timer_start = now - timedelta(hours=1)
    open_timer = Timer(
        from_ts=timer_start,
        to_ts=None,
        state="RUNNING"
    )
    
    print(f"Now: {now}")
    print(f"Timer start: {timer_start}")
    print(f"Duration: {(now - timer_start).total_seconds()} seconds")
    print()
    
    # Test IST conversion
    now_ist = to_ist(now)
    timer_start_ist = to_ist(timer_start)
    print(f"Now IST: {now_ist}")
    print(f"Timer start IST: {timer_start_ist}")
    print(f"Same day IST: {now_ist.date() == timer_start_ist.date()}")
    print()
    
    # Test working_seconds_between directly
    print("Direct working_seconds_between test:")
    direct_result = await working_seconds_between(timer_start, now)
    print(f"  Result: {direct_result}")
    print()
    
    # Test used_seconds_inclusive
    print("used_seconds_inclusive test:")
    inclusive_result = await used_seconds_inclusive([open_timer])
    print(f"  Result: {inclusive_result}")
    print()
    
    print("=" * 50)
    print("Debug complete")


if __name__ == "__main__":
    asyncio.run(debug_timezone())
