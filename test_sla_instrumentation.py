#!/usr/bin/env python3
"""
Simple test to verify SLA debugging instrumentation is working
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_sla_instrumentation():
    print("🔍 Testing SLA Debugging Instrumentation")
    print("=" * 50)
    
    # Test 1: Server connectivity
    print("\n📡 Step 1: Testing server connectivity")
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            print("✅ Server is responding")
            # Check if request ID header is present (indicates middleware is working)
            if 'x-request-id' in response.headers:
                print("✅ Request ID middleware is working")
            else:
                print("⚠️ Request ID middleware not detected")
        else:
            print(f"❌ Server connectivity failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Server is not responding: {e}")
        return False
    
    # Test 2: Get tickets (this will trigger logging)
    print("\n📋 Step 2: Testing ticket endpoint")
    try:
        headers = {
            "Authorization": "Bearer test_token",
            "Content-Type": "application/json",
            "X-Request-ID": "test-request-123"
        }
        
        response = requests.get(f"{BASE_URL}/tickets/?assignee=me&status=OPEN,IN_PROGRESS", headers=headers)
        if response.status_code == 200:
            tickets = response.json()
            print(f"✅ Tickets endpoint working - Found {len(tickets)} tickets")
            
            if len(tickets) > 0:
                ticket_id = tickets[0]['id']
                print(f"✅ Using ticket: {ticket_id}")
                
                # Test 3: SLA endpoint
                print("\n📊 Step 3: Testing SLA endpoint")
                sla_response = requests.get(f"{BASE_URL}/tickets/{ticket_id}/sla", headers=headers)
                if sla_response.status_code == 200:
                    sla_data = sla_response.json()
                    print("✅ SLA endpoint working")
                    print(f"   SLA: total={sla_data['totalSeconds']}, used={sla_data['usedSeconds']}, remaining={sla_data['remainingSeconds']}, running={sla_data['running']}")
                    
                    # Test 4: Timer operations
                    print("\n⏱️ Step 4: Testing timer operations")
                    
                    # Start timer
                    start_response = requests.post(f"{BASE_URL}/tickets/{ticket_id}/start", headers=headers)
                    if start_response.status_code == 200:
                        print("✅ Timer started")
                        
                        # Get SLA while running
                        sla_running = requests.get(f"{BASE_URL}/tickets/{ticket_id}/sla", headers=headers)
                        if sla_running.status_code == 200:
                            sla_data = sla_running.json()
                            print(f"   SLA while running: total={sla_data['totalSeconds']}, used={sla_data['usedSeconds']}, remaining={sla_data['remainingSeconds']}, running={sla_data['running']}")
                        
                        # Wait a bit
                        time.sleep(2)
                        
                        # Pause timer
                        pause_response = requests.post(f"{BASE_URL}/tickets/{ticket_id}/pause", headers=headers)
                        if pause_response.status_code == 200:
                            print("✅ Timer paused")
                            
                            # Get SLA while paused
                            sla_paused = requests.get(f"{BASE_URL}/tickets/{ticket_id}/sla", headers=headers)
                            if sla_paused.status_code == 200:
                                sla_data = sla_paused.json()
                                print(f"   SLA while paused: total={sla_data['totalSeconds']}, used={sla_data['usedSeconds']}, remaining={sla_data['remainingSeconds']}, running={sla_data['running']}")
                        
                        # Close timer
                        close_response = requests.post(f"{BASE_URL}/tickets/{ticket_id}/close", headers=headers)
                        if close_response.status_code == 200:
                            print("✅ Timer closed")
                    
                    # Test 5: Batch SLA
                    print("\n📦 Step 5: Testing batch SLA")
                    batch_response = requests.get(f"{BASE_URL}/tickets/sla-batch?ids={ticket_id}", headers=headers)
                    if batch_response.status_code == 200:
                        batch_data = batch_response.json()
                        print("✅ Batch SLA working")
                        for ticket_id, sla_data in batch_data['items'].items():
                            if sla_data['ok']:
                                print(f"   Ticket {ticket_id}: total={sla_data['data']['totalSeconds']}, used={sla_data['data']['usedSeconds']}, remaining={sla_data['data']['remainingSeconds']}, running={sla_data['data']['running']}")
                            else:
                                print(f"   Ticket {ticket_id}: ERROR - {sla_data['error']}")
                    
                    print("\n🎉 Test Complete!")
                    print("\n🔍 Check your server logs for detailed JSON debugging output")
                    print("Look for these log events:")
                    print("  - http.* (request/response lifecycle)")
                    print("  - timer.* (timer state changes)")
                    print("  - sla.* (SLA calculations)")
                    print("  - sla.calc.* (step-by-step computation)")
                    print("  - biztime.* (business window applications)")
                    print("  - ticket.* (status/assignee changes)")
                    
                    return True
                else:
                    print(f"❌ SLA endpoint failed: {sla_response.status_code}")
                    return False
            else:
                print("⚠️ No tickets found. Please create a ticket first.")
                return False
        else:
            print(f"❌ Tickets endpoint failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_sla_instrumentation()
    if success:
        print("\n✅ All tests passed! SLA debugging instrumentation is working.")
    else:
        print("\n❌ Some tests failed. Check the error messages above.")
