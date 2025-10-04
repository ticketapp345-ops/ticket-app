#!/usr/bin/env python3
"""
Detailed debug script for SLA calculation
"""

import asyncio
import sys
import os
from datetime import datetime, timezone, timedelta

# Add the api directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

from api.models.ticket import Timer
from api.services.sla import used_seconds_inclusive, used_seconds_closed, running_open_segment
from api.services.biztime import working_seconds_between


async def debug_detailed():
    """Detailed debug of SLA calculation"""
    print("🔍 Detailed Debug of SLA Calculation")
    print("=" * 60)
    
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
    print(f"Timer: {open_timer}")
    print()
    
    # Step 1: Test used_seconds_closed
    print("Step 1: used_seconds_closed")
    used_closed = await used_seconds_closed([open_timer])
    print(f"  Result: {used_closed}")
    print()
    
    # Step 2: Test running_open_segment
    print("Step 2: running_open_segment")
    open_from = running_open_segment([open_timer])
    print(f"  Result: {open_from}")
    print()
    
    # Step 3: Test working_seconds_between for open segment
    print("Step 3: working_seconds_between for open segment")
    if open_from:
        working_seconds = await working_seconds_between(open_from, now)
        print(f"  Result: {working_seconds}")
    else:
        print("  No open segment found")
    print()
    
    # Step 4: Test used_seconds_inclusive
    print("Step 4: used_seconds_inclusive")
    used_inclusive = await used_seconds_inclusive([open_timer])
    print(f"  Result: {used_inclusive}")
    print()
    
    # Step 5: Manual calculation
    print("Step 5: Manual calculation")
    manual_used = used_closed
    if open_from:
        manual_used += await working_seconds_between(open_from, now)
    print(f"  Manual result: {manual_used}")
    print()
    
    print("=" * 60)
    print("Debug complete")


if __name__ == "__main__":
    asyncio.run(debug_detailed())
