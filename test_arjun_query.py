import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId

async def test_arjun_query():
    # Connect to MongoDB
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["ticket_app"]
    
    # Find Arjun's user record
    arjun = await db.users.find_one({"email": "arjun.singh@demo.local"})
    if not arjun:
        print("❌ Arjun Singh not found in database!")
        return
    
    arjun_id = arjun["_id"]
    print(f"✅ Found Arjun Singh: {arjun_id}")
    
    # Test the exact query from "My Work" page
    print(f"\n🔍 Testing 'My Work' query...")
    print(f"Query: assigneeId={arjun_id} AND status IN ['OPEN', 'IN_PROGRESS', 'IN_REVIEW', 'REWORK']")
    
    my_work_tickets = await db.tickets.find({
        "assigneeId": arjun_id,
        "status": {"$in": ["OPEN", "IN_PROGRESS", "IN_REVIEW", "REWORK"]}
    }).to_list(length=100)
    
    print(f"   Found {len(my_work_tickets)} ticket(s) for 'My Work' page")
    
    # Also check what status the assigned ticket actually has
    print(f"\n🔍 Checking the assigned ticket...")
    assigned_ticket = await db.tickets.find_one({"_id": ObjectId("68d851286b45cce76863870d")})
    if assigned_ticket:
        print(f"   Ticket: {assigned_ticket['title']}")
        print(f"   Status: {assigned_ticket['status']}")
        print(f"   AssigneeId: {assigned_ticket.get('assigneeId')}")
        print(f"   Matches Arjun's ID: {assigned_ticket.get('assigneeId') == arjun_id}")
        
        if assigned_ticket.get('assigneeId') == arjun_id:
            print(f"   ✅ Ticket is assigned to Arjun")
            if assigned_ticket['status'] in ["OPEN", "IN_PROGRESS", "IN_REVIEW", "REWORK"]:
                print(f"   ✅ Status should be visible in 'My Work'")
            else:
                print(f"   ❌ Status '{assigned_ticket['status']}' is NOT in the filter!")
                print(f"   💡 'My Work' only shows: OPEN, IN_PROGRESS, IN_REVIEW, REWORK")
        else:
            print(f"   ❌ Ticket is NOT assigned to Arjun")
    else:
        print(f"   ❌ Assigned ticket not found!")
    
    # Show all tickets assigned to Arjun (any status)
    print(f"\n🔍 All tickets assigned to Arjun (any status)...")
    all_arjun_tickets = await db.tickets.find({"assigneeId": arjun_id}).to_list(length=100)
    print(f"   Found {len(all_arjun_tickets)} ticket(s) assigned to Arjun:")
    for ticket in all_arjun_tickets:
        print(f"      - {ticket['title']} (Status: {ticket['status']})")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(test_arjun_query())
