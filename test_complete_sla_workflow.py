#!/usr/bin/env python3
"""
Complete SLA Workflow Test
Tests the entire SLA system from timer creation to SLA calculations
"""
import asyncio
import sys
import os
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Any

# Add the api directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

class CompleteSLAWorkflowTest:
    def __init__(self):
        self.test_results = []
        self.test_ticket_id = "test_sla_workflow_001"
        self.test_tenant_id = "test_tenant_001"
        
    async def run_all_tests(self):
        """Run all SLA workflow tests"""
        print("🚀 Starting Complete SLA Workflow Test")
        print("=" * 60)
        
        tests = [
            ("Timer Model Validation", self.test_timer_model),
            ("SLA Service Imports", self.test_sla_imports),
            ("Basic Timer Creation", self.test_basic_timer_creation),
            ("Timer State Transitions", self.test_timer_state_transitions),
            ("SLA Calculations - Closed Timers", self.test_sla_closed_timers),
            ("SLA Calculations - Open Timers", self.test_sla_open_timers),
            ("SLA Calculations - Multiple Timers", self.test_sla_multiple_timers),
            ("SLA Calculations - Over SLA", self.test_sla_over_sla),
            ("Business Hours Integration", self.test_business_hours),
            ("SLA Status Comprehensive", self.test_sla_status_comprehensive),
            ("Edge Cases", self.test_edge_cases),
            ("Real-world Scenarios", self.test_real_world_scenarios)
        ]
        
        for test_name, test_func in tests:
            print(f"\n🧪 {test_name}...")
            try:
                result = await test_func()
                self.test_results.append((test_name, result, None))
                if result:
                    print(f"✅ {test_name}: PASSED")
                else:
                    print(f"❌ {test_name}: FAILED")
            except Exception as e:
                self.test_results.append((test_name, False, str(e)))
                print(f"❌ {test_name}: ERROR - {e}")
        
        self.print_summary()
    
    async def test_timer_model(self) -> bool:
        """Test Timer model with all states"""
        try:
            from api.models.ticket import Timer
            
            # Test all timer states
            states = ["RUNNING", "PAUSED", "CLOSED"]
            for state in states:
                timer = Timer(
                    from_ts=datetime.now(timezone.utc),
                    to_ts=datetime.now(timezone.utc) if state != "RUNNING" else None,
                    state=state
                )
                assert timer.state == state, f"Expected state {state}, got {timer.state}"
            
            return True
        except Exception as e:
            print(f"   Error: {e}")
            return False
    
    async def test_sla_imports(self) -> bool:
        """Test all SLA service imports"""
        try:
            from api.services.sla import (
                used_seconds_inclusive, 
                remaining_seconds_inclusive, 
                get_sla_status,
                used_seconds_closed,
                running_now
            )
            from api.services.biztime import working_seconds_between, get_tenant_calendar
            from api.services.tenant_sla import calculate_ticket_sla
            return True
        except Exception as e:
            print(f"   Import error: {e}")
            return False
    
    async def test_basic_timer_creation(self) -> bool:
        """Test basic timer creation and properties"""
        try:
            from api.models.ticket import Timer
            
            now = datetime.now(timezone.utc)
            
            # Test RUNNING timer
            running_timer = Timer(
                from_ts=now - timedelta(hours=1),
                to_ts=None,
                state="RUNNING"
            )
            assert running_timer.state == "RUNNING"
            assert running_timer.to_ts is None
            
            # Test CLOSED timer
            closed_timer = Timer(
                from_ts=now - timedelta(hours=2),
                to_ts=now - timedelta(hours=1),
                state="CLOSED"
            )
            assert closed_timer.state == "CLOSED"
            assert closed_timer.to_ts is not None
            
            return True
        except Exception as e:
            print(f"   Error: {e}")
            return False
    
    async def test_timer_state_transitions(self) -> bool:
        """Test timer state transitions"""
        try:
            from api.models.ticket import Timer
            
            now = datetime.now(timezone.utc)
            start_time = now - timedelta(hours=2)
            
            # Simulate timer lifecycle
            # 1. Start timer
            timer = Timer(from_ts=start_time, to_ts=None, state="RUNNING")
            assert timer.state == "RUNNING"
            
            # 2. Pause timer
            pause_time = now - timedelta(hours=1)
            timer = Timer(from_ts=start_time, to_ts=pause_time, state="PAUSED")
            assert timer.state == "PAUSED"
            
            # 3. Resume timer (new timer instance)
            resume_time = now - timedelta(minutes=30)
            timer = Timer(from_ts=resume_time, to_ts=None, state="RUNNING")
            assert timer.state == "RUNNING"
            
            # 4. Close timer
            close_time = now
            timer = Timer(from_ts=resume_time, to_ts=close_time, state="CLOSED")
            assert timer.state == "CLOSED"
            
            return True
        except Exception as e:
            print(f"   Error: {e}")
            return False
    
    async def test_sla_closed_timers(self) -> bool:
        """Test SLA calculations with closed timers"""
        try:
            from api.services.sla import used_seconds_inclusive, remaining_seconds_inclusive
            from api.models.ticket import Timer
            
            now = datetime.now(timezone.utc)
            
            # Test 1: Single closed timer (2 hours)
            timers = [
                Timer(
                    from_ts=now - timedelta(hours=2),
                    to_ts=now,
                    state="CLOSED"
                )
            ]
            
            used = await used_seconds_inclusive(timers, now=now)
            remaining = await remaining_seconds_inclusive(4, timers, now=now)  # 4 hour SLA
            
            assert used == 7200, f"Expected 7200 seconds, got {used}"
            assert remaining == 7200, f"Expected 7200 seconds remaining, got {remaining}"
            
            # Test 2: Multiple closed timers
            timers = [
                Timer(from_ts=now - timedelta(hours=1), to_ts=now - timedelta(minutes=30), state="CLOSED"),
                Timer(from_ts=now - timedelta(minutes=30), to_ts=now, state="CLOSED")
            ]
            
            used = await used_seconds_inclusive(timers, now=now)
            assert used == 3600, f"Expected 3600 seconds, got {used}"
            
            return True
        except Exception as e:
            print(f"   Error: {e}")
            return False
    
    async def test_sla_open_timers(self) -> bool:
        """Test SLA calculations with open timers"""
        try:
            from api.services.sla import used_seconds_inclusive, remaining_seconds_inclusive
            from api.models.ticket import Timer
            
            now = datetime.now(timezone.utc)
            
            # Test open timer (1 hour running)
            timers = [
                Timer(
                    from_ts=now - timedelta(hours=1),
                    to_ts=None,
                    state="RUNNING"
                )
            ]
            
            used = await used_seconds_inclusive(timers, now=now)
            remaining = await remaining_seconds_inclusive(2, timers, now=now)  # 2 hour SLA
            
            # Should be approximately 1 hour (3600 seconds)
            assert 3500 <= used <= 3700, f"Expected ~3600 seconds, got {used}"
            assert 3500 <= remaining <= 3700, f"Expected ~3600 seconds remaining, got {remaining}"
            
            return True
        except Exception as e:
            print(f"   Error: {e}")
            return False
    
    async def test_sla_multiple_timers(self) -> bool:
        """Test SLA calculations with multiple timers"""
        try:
            from api.services.sla import used_seconds_inclusive, remaining_seconds_inclusive
            from api.models.ticket import Timer
            
            now = datetime.now(timezone.utc)
            
            # Complex timer scenario: 1h closed + 30min closed + 30min open
            timers = [
                Timer(from_ts=now - timedelta(hours=2), to_ts=now - timedelta(hours=1), state="CLOSED"),
                Timer(from_ts=now - timedelta(hours=1), to_ts=now - timedelta(minutes=30), state="CLOSED"),
                Timer(from_ts=now - timedelta(minutes=30), to_ts=None, state="RUNNING")
            ]
            
            used = await used_seconds_inclusive(timers, now=now)
            remaining = await remaining_seconds_inclusive(2, timers, now=now)  # 2 hour SLA
            
            # Should be approximately 2 hours (7200 seconds) - 1h closed + 1h open
            assert 7000 <= used <= 7400, f"Expected ~7200 seconds, got {used}"
            
            return True
        except Exception as e:
            print(f"   Error: {e}")
            return False
    
    async def test_sla_over_sla(self) -> bool:
        """Test SLA calculations when over SLA"""
        try:
            from api.services.sla import used_seconds_inclusive, remaining_seconds_inclusive
            from api.models.ticket import Timer
            
            now = datetime.now(timezone.utc)
            
            # Test over SLA scenario: 3 hours used, 1 hour SLA
            timers = [
                Timer(
                    from_ts=now - timedelta(hours=3),
                    to_ts=None,
                    state="RUNNING"
                )
            ]
            
            used = await used_seconds_inclusive(timers, now=now)
            remaining = await remaining_seconds_inclusive(1, timers, now=now)  # 1 hour SLA
            
            # Should be over SLA (negative remaining)
            assert used > 3600, f"Expected > 3600 seconds used, got {used}"
            assert remaining < 0, f"Expected negative remaining time, got {remaining}"
            
            return True
        except Exception as e:
            print(f"   Error: {e}")
            return False
    
    async def test_business_hours(self) -> bool:
        """Test business hours integration"""
        try:
            from api.services.biztime import working_seconds_between
            
            # Test business hours calculation
            start = datetime.now(timezone.utc)
            end = start + timedelta(hours=2)
            
            # This should work without errors
            seconds = await working_seconds_between(start, end)
            assert seconds >= 0, f"Expected non-negative seconds, got {seconds}"
            
            return True
        except Exception as e:
            print(f"   Error: {e}")
            return False
    
    async def test_sla_status_comprehensive(self) -> bool:
        """Test comprehensive SLA status calculation"""
        try:
            from api.services.sla import get_sla_status
            from api.models.ticket import Timer
            
            now = datetime.now(timezone.utc)
            
            # Test scenario: 2-hour SLA with 1 hour used
            timers = [
                Timer(
                    from_ts=now - timedelta(hours=1),
                    to_ts=None,
                    state="RUNNING"
                )
            ]
            
            sla_status = await get_sla_status(2, timers, now=now)
            
            # Verify status structure
            required_fields = ['sla_hours', 'used_seconds', 'remaining_seconds', 'status']
            for field in required_fields:
                assert field in sla_status, f"Missing field: {field}"
            
            # Verify calculations
            assert sla_status['sla_hours'] == 2
            assert sla_status['used_seconds'] > 0
            assert sla_status['remaining_seconds'] > 0
            assert sla_status['status'] in ['HEALTHY', 'WARNING', 'BREACH']
            
            return True
        except Exception as e:
            print(f"   Error: {e}")
            return False
    
    async def test_edge_cases(self) -> bool:
        """Test edge cases"""
        try:
            from api.services.sla import used_seconds_inclusive, remaining_seconds_inclusive
            from api.models.ticket import Timer
            
            now = datetime.now(timezone.utc)
            
            # Test 1: Empty timers
            used = await used_seconds_inclusive([], now=now)
            remaining = await remaining_seconds_inclusive(2, [], now=now)
            assert used == 0, f"Expected 0 seconds used, got {used}"
            assert remaining == 7200, f"Expected 7200 seconds remaining, got {remaining}"
            
            # Test 2: Zero SLA hours (should be negative since timer is running)
            timers = [Timer(from_ts=now - timedelta(hours=1), to_ts=None, state="RUNNING")]
            remaining = await remaining_seconds_inclusive(0, timers, now=now)
            assert remaining < 0, f"Expected negative remaining time, got {remaining}"
            
            # Test 3: Instant timer (same start and end time)
            timers = [Timer(from_ts=now, to_ts=now, state="CLOSED")]
            used = await used_seconds_inclusive(timers, now=now)
            assert used == 0, f"Expected 0 seconds used, got {used}"
            
            return True
        except Exception as e:
            print(f"   Error: {e}")
            return False
    
    async def test_real_world_scenarios(self) -> bool:
        """Test real-world SLA scenarios"""
        try:
            from api.services.sla import used_seconds_inclusive, remaining_seconds_inclusive, get_sla_status
            from api.models.ticket import Timer
            
            now = datetime.now(timezone.utc)
            
            # Scenario 1: Work session with breaks
            timers_work_session = [
                Timer(from_ts=now - timedelta(hours=3), to_ts=now - timedelta(hours=2), state="CLOSED"),  # 1h work
                Timer(from_ts=now - timedelta(hours=2), to_ts=now - timedelta(hours=1, minutes=30), state="CLOSED"),  # 30min break
                Timer(from_ts=now - timedelta(hours=1, minutes=30), to_ts=None, state="RUNNING")  # 1.5h work
            ]
            
            used_work = await used_seconds_inclusive(timers_work_session, now=now)
            assert 10000 <= used_work <= 11000, f"Expected ~10800 seconds, got {used_work}"
            
            # Scenario 2: Overtime work (over SLA)
            timers_overtime = [
                Timer(from_ts=now - timedelta(hours=3), to_ts=None, state="RUNNING")
            ]
            
            remaining_overtime = await remaining_seconds_inclusive(2, timers_overtime, now=now)  # 2h SLA
            assert remaining_overtime < 0, f"Expected negative remaining time, got {remaining_overtime}"
            
            # Scenario 3: Multiple work sessions
            timers_multiple = [
                Timer(from_ts=now - timedelta(hours=4), to_ts=now - timedelta(hours=3), state="CLOSED"),  # 1h
                Timer(from_ts=now - timedelta(hours=2), to_ts=now - timedelta(hours=1), state="CLOSED"),  # 1h
                Timer(from_ts=now - timedelta(minutes=30), to_ts=None, state="RUNNING")  # 30min
            ]
            
            used_multiple = await used_seconds_inclusive(timers_multiple, now=now)
            assert 8000 <= used_multiple <= 8500, f"Expected ~8100 seconds, got {used_multiple}"
            
            return True
        except Exception as e:
            print(f"   Error: {e}")
            return False
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for _, result, _ in self.test_results if result)
        failed = sum(1 for _, result, _ in self.test_results if not result)
        total = len(self.test_results)
        
        print(f"Total Tests: {total}")
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        if failed > 0:
            print("\n❌ FAILED TESTS:")
            for test_name, result, error in self.test_results:
                if not result:
                    print(f"  - {test_name}: {error or 'Failed'}")
        
        if passed == total:
            print("\n🎉 ALL TESTS PASSED! SLA workflow is fully functional!")
        else:
            print(f"\n⚠️  {failed} test(s) failed. Please review the issues above.")
        
        print("=" * 60)

async def main():
    """Run the complete SLA workflow test"""
    test = CompleteSLAWorkflowTest()
    await test.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())
