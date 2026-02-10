"""
Test Kafka producer to send reservation events
This script helps test the Kafka consumer functionality
"""
import json
import asyncio
from datetime import datetime
from aiokafka import AIOKafkaProducer


async def send_reservation_event(
    event_type: str,
    chair_id: int,
    reserved_by: str = None
):
    """
    Send a reservation event to Kafka
    
    Args:
        event_type: CHAIR_RESERVED, CHAIR_PENDING, or CHAIR_AVAILABLE
        chair_id: Chair ID to update
        reserved_by: Username (optional, required for RESERVED/PENDING)
    """
    producer = AIOKafkaProducer(
        bootstrap_servers='localhost:9092',
        value_serializer=lambda v: json.dumps(v).encode('utf-8')
    )
    
    await producer.start()
    
    try:
        message = {
            "event_type": event_type,
            "chair_id": chair_id,
            "reserved_by": reserved_by,
            "timestamp": datetime.now().isoformat()
        }
        
        print(f"Sending message: {message}")
        
        await producer.send_and_wait(
            'reservation-events-topic',
            value=message
        )
        
        print(f"✓ Message sent successfully")
    
    finally:
        await producer.stop()


async def main():
    """Main function with example usage"""
    print("Kafka Reservation Event Producer")
    print("=" * 50)
    
    # Example 1: Reserve a chair
    print("\n1. Reserving chair #1...")
    await send_reservation_event("CHAIR_RESERVED", 1, "john_doe")
    await asyncio.sleep(1)
    
    # Example 2: Set chair to pending
    print("\n2. Setting chair #2 to pending...")
    await send_reservation_event("CHAIR_PENDING", 2, "jane_smith")
    await asyncio.sleep(1)
    
    # Example 3: Make chair available
    print("\n3. Making chair #3 available...")
    await send_reservation_event("CHAIR_AVAILABLE", 3)
    await asyncio.sleep(1)
    
    print("\n" + "=" * 50)
    print("All test messages sent!")
    print("\nCheck the application logs to see the consumer processing these events.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nTest producer stopped")
