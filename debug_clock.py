#!/usr/bin/env python3
"""
Debug script to test clock.utcnow()
"""

import asyncio
import sys
import os
from datetime import datetime, timezone, timedelta

# Add the api directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

from api.core.clock import utcnow


async def debug_clock():
    """Debug clock.utcnow() function"""
    print("🔍 Debugging clock.utcnow()")
    print("=" * 40)
    
    # Test clock.utcnow()
    clock_time = utcnow()
    print(f"clock.utcnow(): {clock_time}")
    
    # Test datetime.now(timezone.utc)
    datetime_time = datetime.now(timezone.utc)
    print(f"datetime.now(timezone.utc): {datetime_time}")
    
    # Compare
    diff = (datetime_time - clock_time).total_seconds()
    print(f"Difference: {diff} seconds")
    
    print("=" * 40)
    print("Debug complete")


if __name__ == "__main__":
    asyncio.run(debug_clock())
