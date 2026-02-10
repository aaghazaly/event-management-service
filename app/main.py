import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.services.cache import cache_service
from app.tasks.kafka_consumer import kafka_consumer_task
from app.tasks.event_cleanup import start_event_cleanup_scheduler
from app.tasks.analytics_generator import start_analytics_scheduler

# Import routers
from app.api import categories, venues, events, chairs, analytics, kafka_messages


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events"""
    # Startup
    print("Starting Event Management Service...")
    
    # Initialize database
    await init_db()
    print("Database initialized")
    
    # Connect to Redis
    await cache_service.connect()
    print("Redis connected")
    
    # Start Kafka consumer in background
    asyncio.create_task(kafka_consumer_task.start())
    
    # Start schedulers
    event_cleanup_scheduler = start_event_cleanup_scheduler()
    analytics_scheduler = start_analytics_scheduler()
    
    print("All background tasks started")
    print("=" * 50)
    print("Event Management Service is ready!")
    print("=" * 50)
    
    yield
    
    # Shutdown
    print("Shutting down Event Management Service...")
    
    # Stop Kafka consumer
    await kafka_consumer_task.stop()
    
    # Stop schedulers
    event_cleanup_scheduler.shutdown(wait=False)
    analytics_scheduler.shutdown(wait=False)
    
    # Disconnect Redis
    await cache_service.disconnect()
    
    print("Event Management Service shut down complete")


# Create FastAPI application
app = FastAPI(
    title="Event Management Service",
    description="Event Management Service with PostgreSQL, Redis, and Kafka",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(categories.router)
app.include_router(venues.router)
app.include_router(events.router)
app.include_router(chairs.router)
app.include_router(analytics.router)
app.include_router(kafka_messages.router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "Event Management Service",
        "version": "1.0.0",
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "database": "connected",
        "redis": "connected" if cache_service.redis_client else "disconnected",
        "kafka": "connected" if kafka_consumer_task.running else "disconnected"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=settings.DEBUG
    )
