import asyncio
import json
from aiokafka import AIOKafkaConsumer
from datetime import datetime
from collections import deque
from typing import List, Dict

from app.config import settings


class KafkaConsumerTask:
    """Kafka consumer for reservation events - Display only mode"""
    
    def __init__(self):
        self.consumer = None
        self.running = False
        # Store last 100 messages in memory for API access
        self.message_queue = deque(maxlen=100)
    
    async def start(self):
        """Start Kafka consumer"""
        try:
            self.consumer = AIOKafkaConsumer(
                settings.KAFKA_TOPIC_RESERVATION_EVENTS,
                bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
                group_id=settings.KAFKA_CONSUMER_GROUP,
                # Don't deserialize here - we'll handle it manually
                value_deserializer=lambda m: m.decode('utf-8') if m else None,
                auto_offset_reset='latest',
                enable_auto_commit=True
            )
            
            await self.consumer.start()
            self.running = True
            
            print(f"✓ Kafka consumer started for topic: {settings.KAFKA_TOPIC_RESERVATION_EVENTS}")
            print(f"  Mode: DISPLAY ONLY (messages will not update database)")
            print(f"  Bootstrap servers: {settings.KAFKA_BOOTSTRAP_SERVERS}")
            print(f"  Listening for messages...")
            
            async for message in self.consumer:
                if not self.running:
                    break
                if message.value:
                    await self.process_message(message.value)
                    
        except Exception as e:
            print(f"❌ Kafka consumer error: {e}")
            print(f"   This is normal if Kafka is not running. The API will work without it.")
        finally:
            await self.stop()
    
    async def stop(self):
        """Stop Kafka consumer"""
        self.running = False
        if self.consumer:
            await self.consumer.stop()
            print("Kafka consumer stopped")
    
    async def process_message(self, message_str: str):
        """
        Process and display reservation event message
        Does NOT update database - only logs and stores for API retrieval
        
        Handles both JSON and plain text messages
        """
        try:
            # Try to parse as JSON first
            try:
                message_data = json.loads(message_str)
                is_json = True
            except (json.JSONDecodeError, ValueError):
                # Not JSON, treat as plain text
                message_data = {"raw_message": message_str, "type": "text"}
                is_json = False
            
            # Add received timestamp
            enriched_message = {
                "received_at": datetime.now().isoformat(),
                "is_json": is_json,
                "data": message_data
            }
            
            # Store in memory queue
            self.message_queue.append(enriched_message)
            
            # Display the message
            print("\n" + "=" * 70)
            print("📨 KAFKA MESSAGE RECEIVED")
            print("=" * 70)
            
            if is_json:
                # Display JSON message nicely
                print(f"Message Type:  JSON")
                print(f"Received At:   {enriched_message['received_at']}")
                print("-" * 70)
                
                # Display key fields if they exist
                if "reservationId" in message_data:
                    print(f"Reservation ID: {message_data.get('reservationId')}")
                if "eventName" in message_data:
                    print(f"Event Name:     {message_data.get('eventName')}")
                if "venueName" in message_data:
                    print(f"Venue Name:     {message_data.get('venueName')}")
                if "chairNumber" in message_data:
                    print(f"Chair Number:   {message_data.get('chairNumber')}")
                if "username" in message_data:
                    print(f"Username:       {message_data.get('username')}")
                if "status" in message_data:
                    print(f"Status:         {message_data.get('status')}")
                if "amount" in message_data:
                    print(f"Amount:         ${message_data.get('amount')}")
                
                print("-" * 70)
                print("Full JSON:")
                print(json.dumps(message_data, indent=2))
            else:
                # Display plain text message
                print(f"Message Type:  Plain Text")
                print(f"Received At:   {enriched_message['received_at']}")
                print("-" * 70)
                print(f"Content: {message_str}")
            
            print("=" * 70 + "\n")
            
        except Exception as e:
            print(f"❌ Error processing message: {e}")
            print(f"   Raw message: {message_str}")
    
    def get_recent_messages(self, limit: int = 20) -> List[Dict]:
        """Get recent messages from the queue"""
        messages = list(self.message_queue)
        # Return most recent first
        messages.reverse()
        return messages[:limit]
    
    def get_message_count(self) -> int:
        """Get total number of messages in queue"""
        return len(self.message_queue)
    
    def clear_messages(self) -> int:
        """Clear all messages from queue and return count of cleared messages"""
        count = len(self.message_queue)
        self.message_queue.clear()
        return count


# Global instance
kafka_consumer_task = KafkaConsumerTask()
