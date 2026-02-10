"""
Seed sample data for testing the Event Management Service
"""
import asyncio
from datetime import datetime, timedelta
from decimal import Decimal

from app.database import AsyncSessionLocal
from app.models import Category, CategoryType, Venue, Event, Chair, ChairStatus


async def seed_data():
    """Seed database with sample data"""
    async with AsyncSessionLocal() as session:
        print("Starting database seeding...")
        
        # 1. Create Categories
        print("\n1. Creating categories...")
        categories = [
            Category(type=CategoryType.VIP, price=Decimal("500.00")),
            Category(type=CategoryType.PREMIUM, price=Decimal("300.00")),
            Category(type=CategoryType.STANDARD, price=Decimal("150.00")),
            Category(type=CategoryType.ECONOMY, price=Decimal("75.00")),
        ]
        session.add_all(categories)
        await session.commit()
        print(f"Created {len(categories)} categories")
        
        # Refresh to get IDs
        for cat in categories:
            await session.refresh(cat)
        
        category_map = {cat.type: cat for cat in categories}
        
        # 2. Create Venues
        print("\n2. Creating venues...")
        venues = [
            Venue(
                number="V001",
                name="Grand Arena",
                address="123 Main Street, City Center",
                total_chairs=180,
                capacity={
                    "VIP": 20,
                    "PREMIUM": 40,
                    "STANDARD": 80,
                    "ECONOMY": 40
                }
            ),
            Venue(
                number="V002",
                name="Conference Hall Alpha",
                address="456 Business Avenue, Downtown",
                total_chairs=100,
                capacity={
                    "VIP": 10,
                    "PREMIUM": 30,
                    "STANDARD": 40,
                    "ECONOMY": 20
                }
            ),
            Venue(
                number="V003",
                name="Theater Royal",
                address="789 Arts Street, Cultural District",
                total_chairs=200,
                capacity={
                    "VIP": 30,
                    "PREMIUM": 50,
                    "STANDARD": 80,
                    "ECONOMY": 40
                }
            ),
        ]
        session.add_all(venues)
        await session.commit()
        print(f"Created {len(venues)} venues")
        
        # Refresh to get IDs
        for venue in venues:
            await session.refresh(venue)
        
        # 3. Create Events (only for first two venues, leave one venue free)
        print("\n3. Creating events...")
        now = datetime.now()
        
        events = [
            Event(
                name="Tech Conference 2024",
                venue_id=venues[0].id,
                created_by="admin",
                date_time_from=now + timedelta(days=30),
                date_time_to=now + timedelta(days=30, hours=8),
            ),
            Event(
                name="Music Concert",
                venue_id=venues[1].id,
                created_by="admin",
                date_time_from=now + timedelta(days=15),
                date_time_to=now + timedelta(days=15, hours=4),
            ),
        ]
        session.add_all(events)
        await session.commit()
        print(f"Created {len(events)} events")
        
        # Refresh to get IDs
        for event in events:
            await session.refresh(event)
        
        # 4. Create Chairs
        print("\n4. Creating chairs...")
        chairs = []
        
        # Create chairs for each venue
        for venue in venues:
            chair_number = 1
            
            # Get event for this venue (if exists)
            event_id = None
            for event in events:
                if event.venue_id == venue.id:
                    event_id = event.id
                    break
            
            # Create chairs based on capacity
            for category_type_str, count in venue.capacity.items():
                category_type = CategoryType(category_type_str)
                category = category_map[category_type]
                
                for _ in range(count):
                    # Mix of statuses for demonstration
                    if event_id and chair_number % 3 == 0:
                        status = ChairStatus.RESERVED
                        reserved_by = f"user{chair_number}"
                    elif event_id and chair_number % 5 == 0:
                        status = ChairStatus.PENDING
                        reserved_by = f"user{chair_number}"
                    else:
                        status = ChairStatus.AVAILABLE
                        reserved_by = None
                    
                    chair = Chair(
                        number=f"{category_type.value[0]}{chair_number:03d}",
                        venue_id=venue.id,
                        event_id=event_id,
                        category_id=category.id,
                        status=status,
                        reserved_by=reserved_by
                    )
                    chairs.append(chair)
                    chair_number += 1
        
        session.add_all(chairs)
        await session.commit()
        print(f"Created {len(chairs)} chairs")
        
        # 5. Print summary
        print("\n" + "=" * 50)
        print("DATABASE SEEDING COMPLETE")
        print("=" * 50)
        print(f"Categories: {len(categories)}")
        print(f"Venues: {len(venues)}")
        print(f"Events: {len(events)}")
        print(f"Chairs: {len(chairs)}")
        print("\nVenue Details:")
        for venue in venues:
            event_name = "No event yet"
            for event in events:
                if event.venue_id == venue.id:
                    event_name = event.name
                    break
            venue_chairs = [c for c in chairs if c.venue_id == venue.id]
            available = len([c for c in venue_chairs if c.status == ChairStatus.AVAILABLE])
            pending = len([c for c in venue_chairs if c.status == ChairStatus.PENDING])
            reserved = len([c for c in venue_chairs if c.status == ChairStatus.RESERVED])
            
            print(f"\n  {venue.name} ({venue.number})")
            print(f"    Event: {event_name}")
            print(f"    Total Chairs: {len(venue_chairs)}")
            print(f"    Available: {available}, Pending: {pending}, Reserved: {reserved}")
        
        print("\n" + "=" * 50)


if __name__ == "__main__":
    asyncio.run(seed_data())
