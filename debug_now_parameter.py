#!/usr/bin/env python3
"""
Debug script to test the now parameter
"""

import asyncio
import sys
import os
from datetime import datetime, timezone, timedelta

# Add the api directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

from api.models.ticket import Timer
from api.services.sla import used_seconds_inclusive


async def debug_now_parameter():
    """Debug the now parameter in used_seconds_inclusive"""
    print("🔍 Debugging now parameter in used_seconds_inclusive")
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
    
    # Test 1: Without explicit now parameter
    print("Test 1: Without explicit now parameter")
    result1 = await used_seconds_inclusive([open_timer])
    print(f"  Result: {result1}")
    print()
    
    # Test 2: With explicit now parameter
    print("Test 2: With explicit now parameter")
    result2 = await used_seconds_inclusive([open_timer], now=now)
    print(f"  Result: {result2}")
    print()
    
    # Test 3: With explicit now parameter (slightly different time)
    print("Test 3: With explicit now parameter (slightly different)")
    result3 = await used_seconds_inclusive([open_timer], now=now + timedelta(seconds=1))
    print(f"  Result: {result3}")
    print()
    
    print("=" * 60)
    print("Debug complete")


if __name__ == "__main__":
    asyncio.run(debug_now_parameter())
