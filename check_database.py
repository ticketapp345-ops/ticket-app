#!/usr/bin/env python3
"""
Check MongoDB database for ticket assignments
"""
import asyncio
import sys
import os
from bson import ObjectId

# Add the api directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

from db.mongo import get_client, close_db

async def check_assignments():
    """Check ticket assignments in MongoDB"""
    client = None
    try:
        from motor.motor_asyncio import AsyncIOMotorClient
        from core.config import settings
        
        # Connect to MongoDB
        client = AsyncIOMotorClient(settings.MONGODB_URI)
        db = client[settings.DB_NAME]
        
        print("\n" + "="*70)
        print("  MONGODB DATABASE - TICKET ASSIGNMENTS")
        print("="*70 + "\n")
        
        # Get the two tickets from your logs
        ticket_ids = [
            "68d851286b45cce76863870a",
            "68dc078756cccc8dc0385e4e"
        ]
        
        for ticket_id_str in ticket_ids:
            try:
                ticket_id = ObjectId(ticket_id_str)
                ticket = await db.tickets.find_one({"_id": ticket_id})
                
                if ticket:
                    print(f"📋 Ticket ID: {ticket_id_str}")
                    print(f"   Title: {ticket.get('title', 'N/A')}")
                    print(f"   Status: {ticket.get('status', 'N/A')}")
                    print(f"   Priority: {ticket.get('priority', 'N/A')}")
                    
                    # Check assignment
                    assignee_id = ticket.get('assigneeId')
                    if assignee_id:
                        print(f"   ✅ ASSIGNED!")
                        print(f"   AssigneeId (ObjectId): {assignee_id}")
                        
                        # Get assignee details
                        assignee = await db.users.find_one({"_id": assignee_id})
                        if assignee:
                            print(f"   👤 Assignee Name: {assignee.get('name', 'N/A')}")
                            print(f"   📧 Assignee Email: {assignee.get('email', 'N/A')}")
                            print(f"   🎭 Assignee Role: {assignee.get('role', 'N/A')}")
                        else:
                            print(f"   ⚠️  Assignee user not found in database")
                    else:
                        print(f"   ❌ UNASSIGNED (assigneeId is null)")
                    
                    # Check audit trail
                    audit = ticket.get('audit', [])
                    if audit:
                        print(f"\n   📝 Recent Audit Entries:")
                        for entry in audit[-3:]:  # Last 3 entries
                            action = entry.get('action', 'N/A')
                            by = entry.get('by', 'N/A')
                            at = entry.get('at', 'N/A')
                            print(f"      - {action} by {by} at {at}")
                    
                    print()
                else:
                    print(f"❌ Ticket {ticket_id_str} not found\n")
                    
            except Exception as e:
                print(f"❌ Error processing ticket {ticket_id_str}: {e}\n")
        
        # Summary: Count all assigned tickets
        print("="*70)
        print("  SUMMARY - ALL TICKETS")
        print("="*70 + "\n")
        
        total_tickets = await db.tickets.count_documents({})
        assigned_tickets = await db.tickets.count_documents({"assigneeId": {"$ne": None}})
        unassigned_tickets = total_tickets - assigned_tickets
        
        print(f"Total Tickets: {total_tickets}")
        print(f"Assigned Tickets: {assigned_tickets} ✅")
        print(f"Unassigned Tickets: {unassigned_tickets} ⏸️")
        print(f"Assignment Rate: {(assigned_tickets/total_tickets*100):.1f}%")
        
        # Show recently assigned tickets
        print(f"\n📊 Recently Assigned Tickets (Last 10):")
        print("-" * 70)
        
        cursor = db.tickets.find({"assigneeId": {"$ne": None}}).sort("updatedAt", -1).limit(10)
        count = 0
        async for ticket in cursor:
            count += 1
            assignee_id = ticket.get('assigneeId')
            assignee = await db.users.find_one({"_id": assignee_id})
            assignee_name = assignee.get('name', 'Unknown') if assignee else 'Unknown'
            
            print(f"{count}. {ticket.get('title', 'N/A')[:40]}")
            print(f"   ID: {ticket['_id']}")
            print(f"   Assigned to: {assignee_name}")
            print(f"   Updated: {ticket.get('updatedAt', 'N/A')}")
            print()
        
        print("="*70)
        print("✅ Database check complete!")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if client:
            await close_db()

if __name__ == "__main__":
    asyncio.run(check_assignments())

