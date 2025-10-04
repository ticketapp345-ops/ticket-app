import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId

async def check_arjun_tickets():
    # Connect to MongoDB
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["ticket_app"]
    
    # Find Arjun's user record
    arjun = await db.users.find_one({"email": "arjun.singh@demo.local"})
    if not arjun:
        print("❌ Arjun Singh not found in database!")
        return
    
    arjun_id = arjun["_id"]
    print(f"✅ Found Arjun Singh:")
    print(f"   ID: {arjun_id}")
    print(f"   Email: {arjun['email']}")
    print(f"   Name: {arjun['name']}")
    print(f"   Role: {arjun['role']}")
    
    # Find tickets assigned to Arjun
    print(f"\n🔍 Searching for tickets assigned to Arjun (assigneeId={arjun_id})...")
    tickets = await db.tickets.find({"assigneeId": arjun_id}).to_list(length=100)
    
    if not tickets:
        print("   ⚠️  No tickets assigned to Arjun")
    else:
        print(f"   ✅ Found {len(tickets)} ticket(s) assigned to Arjun:")
        for ticket in tickets:
            print(f"\n   Ticket: {ticket['title']}")
            print(f"      ID: {ticket['_id']}")
            print(f"      Status: {ticket['status']}")
            print(f"      Priority: {ticket['priority']}")
            print(f"      Assignee ID: {ticket.get('assigneeId')}")
    
    # Also check for any tickets with empty or null assigneeId
    print(f"\n🔍 Checking for unassigned tickets...")
    unassigned = await db.tickets.find({"$or": [
        {"assigneeId": None},
        {"assigneeId": {"$exists": False}}
    ]}).limit(5).to_list(length=5)
    
    print(f"   Found {len(unassigned)} unassigned ticket(s) (showing first 5):")
    for ticket in unassigned:
        print(f"      - {ticket['title']} (ID: {ticket['_id']}, Status: {ticket['status']})")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(check_arjun_tickets())

