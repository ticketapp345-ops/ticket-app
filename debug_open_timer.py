#!/usr/bin/env python3
"""
Debug script for open timer calculation
"""

import asyncio
import sys
import os
from datetime import datetime, timezone, timedelta

# Add the api directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

from api.models.ticket import Timer
from api.services.sla import used_seconds_inclusive, running_open_segment
from api.services.biztime import working_seconds_between


async def debug_open_timer():
    """Debug open timer calculation"""
    print("🔍 Debugging Open Timer Calculation")
    print("=" * 50)
    
    # Use a weekday for testing
    now = datetime.now(timezone.utc)
    if now.weekday() >= 5:  # Saturday or Sunday
        days_to_monday = (7 - now.weekday()) % 7
        if days_to_monday == 0:
            days_to_monday = 1
        now = now + timedelta(days=days_to_monday)
    
    # Create an open timer (1 hour ago)
    open_timer = Timer(
        from_ts=now - timedelta(hours=1),
        to_ts=None,
        state="RUNNING"
    )
    
    print(f"Current time: {now}")
    print(f"Timer start: {open_timer.from_ts}")
    print(f"Timer end: {open_timer.to_ts}")
    print(f"Duration: {(now - open_timer.from_ts).total_seconds()} seconds")
    
    # Test running_open_segment
    open_from = running_open_segment([open_timer])
    print(f"Open from: {open_from}")
    
    # Test working_seconds_between
    if open_from:
        working_seconds = await working_seconds_between(open_from, now)
        print(f"Working seconds between {open_from} and {now}: {working_seconds}")
    
    # Test used_seconds_inclusive
    used_seconds = await used_seconds_inclusive([open_timer])
    print(f"Used seconds inclusive: {used_seconds}")
    
    print("\n" + "=" * 50)
    print("Debug complete")


if __name__ == "__main__":
    asyncio.run(debug_open_timer())
