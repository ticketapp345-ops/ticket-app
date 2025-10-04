#!/usr/bin/env python3
"""
Debug script to check clock state
"""

import asyncio
import sys
import os
from datetime import datetime, timezone, timedelta

# Add the api directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

from api.core.clock import utcnow, set_now, reset


async def debug_clock_state():
    """Debug clock state"""
    print("🔍 Debugging clock state")
    print("=" * 40)
    
    # Check current clock state
    clock_time = utcnow()
    real_time = datetime.now(timezone.utc)
    
    print(f"clock.utcnow(): {clock_time}")
    print(f"datetime.now(timezone.utc): {real_time}")
    print(f"Difference: {(real_time - clock_time).total_seconds()} seconds")
    print()
    
    # Reset clock to real time
    print("Resetting clock to real time...")
    reset()
    
    # Check again
    clock_time_after = utcnow()
    print(f"clock.utcnow() after reset: {clock_time_after}")
    print(f"datetime.now(timezone.utc): {real_time}")
    print(f"Difference after reset: {(real_time - clock_time_after).total_seconds()} seconds")
    
    print("=" * 40)
    print("Debug complete")


if __name__ == "__main__":
    asyncio.run(debug_clock_state())
