#!/usr/bin/env python3
"""
Debug script for business time calculation
"""

import asyncio
import sys
import os
from datetime import datetime, timezone, timedelta

# Add the api directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

from api.services.biztime import working_seconds_between, to_ist, business_window, clip_to_window
from api.services.biztime import DEFAULT_WORK_DAYS, DEFAULT_WORK_START, DEFAULT_WORK_END


async def debug_business_time():
    """Debug business time calculation step by step"""
    print("🔍 Debugging Business Time Calculation")
    print("=" * 50)
    
    # Test times
    now = datetime.now(timezone.utc)
    start_time = now - timedelta(hours=2)
    end_time = now
    
    print(f"Start time: {start_time}")
    print(f"End time: {end_time}")
    print(f"Duration: {(end_time - start_time).total_seconds()} seconds")
    
    # Test IST conversion
    start_ist = to_ist(start_time)
    end_ist = to_ist(end_time)
    print(f"Start IST: {start_ist}")
    print(f"End IST: {end_ist}")
    print(f"Same day: {start_ist.date() == end_ist.date()}")
    
    # Test business window
    work_date = start_ist.date()
    print(f"Work date: {work_date}")
    print(f"Weekday: {work_date.weekday()} (0=Monday, 6=Sunday)")
    print(f"Default work days: {DEFAULT_WORK_DAYS}")
    print(f"Is working day: {work_date.weekday() in DEFAULT_WORK_DAYS}")
    
    # Test business window calculation
    window_start, window_end = business_window(work_date)
    print(f"Business window start: {window_start}")
    print(f"Business window end: {window_end}")
    
    # Test clip_to_window
    clipped_seconds = clip_to_window(start_time, end_time)
    print(f"Clipped seconds: {clipped_seconds}")
    
    # Test working_seconds_between
    working_seconds = await working_seconds_between(start_time, end_time)
    print(f"Working seconds between: {working_seconds}")
    
    print("\n" + "=" * 50)
    print("Debug complete")


if __name__ == "__main__":
    asyncio.run(debug_business_time())
