from fastapi import APIRouter, Query
from typing import List, Dict

from app.tasks.kafka_consumer import kafka_consumer_task

router = APIRouter(prefix="/kafka", tags=["kafka-messages"])


@router.get("/messages", response_model=List[Dict])
async def get_kafka_messages(
    limit: int = Query(20, ge=1, le=100, description="Number of messages to retrieve")
):
    """
    Get recent Kafka messages consumed from reservation-events-topic
    
    Messages are displayed in reverse chronological order (most recent first).
    Maximum of 100 messages are kept in memory.
    """
    messages = kafka_consumer_task.get_recent_messages(limit)
    return messages


@router.get("/messages/count")
async def get_message_count():
    """Get total count of messages in queue"""
    count = kafka_consumer_task.get_message_count()
    return {
        "total_messages": count,
        "max_capacity": 100,
        "is_full": count >= 100
    }


@router.get("/messages/status")
async def get_consumer_status():
    """Get Kafka consumer status"""
    return {
        "consumer_running": kafka_consumer_task.running,
        "topic": "reservation-events-topic",
        "messages_in_queue": kafka_consumer_task.get_message_count(),
        "mode": "DISPLAY_ONLY"
    }


@router.delete("/messages")
async def clear_messages():
    """Clear all messages from the queue"""
    count = kafka_consumer_task.clear_messages()
    return {
        "message": "Messages cleared successfully",
        "cleared_count": count
    }
