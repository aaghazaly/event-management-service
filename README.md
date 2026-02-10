# Event Management Service

A comprehensive Event Management Service built with FastAPI, PostgreSQL, Redis, and Kafka.

## Features

- **Event Management**: Create and manage events with one-to-one venue relationships
- **Venue Management**: Manage venues with capacity tracking per category
- **Chair Management**: Track individual chairs with status (AVAILABLE, PENDING, RESERVED)
- **Category Management**: Define chair categories with pricing
- **Kafka Integration**: Consume reservation events from `reservation-events-topic`
- **Redis Caching**: Efficient caching for improved performance
- **Background Tasks**:
  - Event cleanup every 5 minutes (reset chairs for finished events)
  - Daily analytics generation at midnight
- **Keyset Pagination**: Efficient pagination for all list endpoints
- **Role-Based Access**: SuperUser role required for create operations

## Architecture

```
Event (1:1) ←→ Venue (1:N) ←→ Chair (N:1) → Category
```

## Prerequisites

- Python 3.9+
- Docker and Docker Compose
- PostgreSQL 15+
- Redis 7+
- Kafka 3.5+

## Installation

1. Clone the repository:
```bash
cd event-managments-service
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Start infrastructure services:
```bash
docker-compose up -d
```

4. Create `.env` file:
```bash
cp .env.example .env
```

## Running the Application

### Development Mode

```bash
uvicorn app.main:app --reload
```

### Production Mode

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

Interactive API documentation: `http://localhost:8000/docs`

## API Endpoints

### Categories
- `POST /categories` - Create category (superUser)
- `GET /categories` - List all categories
- `GET /categories/{id}` - Get category by ID

### Venues
- `POST /venues` - Create venue (superUser)
- `GET /venues` - List venues (paginated)
- `GET /venues/{id}` - Get venue by ID

### Events
- `POST /events` - Create event (superUser)
- `GET /events` - List events (paginated)
- `GET /events/{id}` - Get event by ID

### Chairs
- `POST /chairs` - Create chair (superUser)
- `GET /chairs` - List chairs (paginated, with filters)
- `GET /chairs/{id}` - Get chair by ID
- `GET /chairs/events/{event_id}/available` - Get available chairs for event
- `PATCH /chairs/{id}/status` - Update chair status (AVAILABLE → PENDING/RESERVED only)

### Analytics
- `GET /analytics/reports/daily` - Get daily analytics report (superUser)
- `GET /analytics/reports/events/{event_id}` - Get event analytics (superUser)

## Authentication

The service does not implement authentication middleware. Instead, it requires the following headers:

- `X-Username`: Username of the requester
- `X-User-Role`: Role of the user (`superUser` for admin operations)

Example:
```bash
curl -X POST http://localhost:8000/events \
  -H "X-Username: admin" \
  -H "X-User-Role: superUser" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Concert 2024",
    "venue_id": 1,
    "date_time_from": "2024-12-31T18:00:00Z",
    "date_time_to": "2024-12-31T23:00:00Z"
  }'
```

## Kafka Integration

### Consuming Reservation Events

The service automatically consumes messages from `reservation-events-topic`. Expected message format:

```json
{
  "event_type": "CHAIR_RESERVED",
  "chair_id": 123,
  "reserved_by": "username",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

Supported event types:
- `CHAIR_RESERVED`
- `CHAIR_PENDING`
- `CHAIR_AVAILABLE`

### Testing Kafka Consumer

Produce a test message:
```bash
docker exec -it event-management-kafka kafka-console-producer \
  --bootstrap-server localhost:9092 \
  --topic reservation-events-topic

# Then paste:
{"event_type": "CHAIR_RESERVED", "chair_id": 1, "reserved_by": "user123", "timestamp": "2024-01-01T12:00:00Z"}
```

## Background Tasks

### Event Cleanup (Every 5 Minutes)
Automatically checks for events where `date_time_to < current_time` and resets all associated chairs to `AVAILABLE`.

### Daily Analytics (Midnight)
Generates comprehensive analytics reports including:
- Total events, venues, and chairs
- Chair status distribution
- Revenue by category
- Occupancy rates

## Database Schema

### Events Table
```sql
CREATE TABLE events (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    venue_id INTEGER NOT NULL UNIQUE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    created_by VARCHAR(255) NOT NULL,
    date_time_from TIMESTAMP NOT NULL,
    date_time_to TIMESTAMP NOT NULL,
    version BIGINT NOT NULL DEFAULT 0
);
```

### Venues Table
```sql
CREATE TABLE venues (
    id SERIAL PRIMARY KEY,
    number VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(255) NOT NULL,
    address VARCHAR(500) NOT NULL,
    total_chairs INTEGER NOT NULL,
    capacity JSON NOT NULL
);
```

### Chairs Table
```sql
CREATE TABLE chairs (
    id BIGSERIAL PRIMARY KEY,
    number VARCHAR(50) NOT NULL,
    venue_id INTEGER NOT NULL,
    event_id BIGINT,
    category_id INTEGER NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'AVAILABLE',
    reserved_by VARCHAR(255),
    version BIGINT NOT NULL DEFAULT 0,
    UNIQUE (venue_id, number)
);
```

### Categories Table
```sql
CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    type VARCHAR(50) NOT NULL UNIQUE,
    price NUMERIC(10, 2) NOT NULL
);
```

## Redis Caching

Cache keys follow the pattern: `{entity}:{id}` or `{entity}:list:{params}`

Cache TTL:
- Categories: 300 seconds (5 minutes)
- Venues: 300 seconds
- Events: 300 seconds
- Chairs: 60 seconds (more volatile)
- Analytics: 3600 seconds (1 hour)

## Pagination

All list endpoints support keyset pagination:

- `after_id`: Cursor for forward pagination
- `before_id`: Cursor for backward pagination
- `limit`: Number of items per page (default: 20, max: 100)

Example:
```bash
GET /events?after_id=10&limit=20
```

Response includes:
```json
{
  "items": [...],
  "has_next": true,
  "has_previous": false,
  "next_cursor": 30,
  "previous_cursor": 11
}
```

## Development

### Seed Sample Data

```bash
python seed_data.py
```

### View Logs

```bash
docker-compose logs -f
```

### Stop Services

```bash
docker-compose down
```

### Reset Database

```bash
docker-compose down -v
docker-compose up -d
```

## Project Structure

```
event-management-service/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration
│   ├── database.py          # Database setup
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   ├── api/                 # API routes
│   ├── services/            # Business logic
│   ├── tasks/               # Background tasks
│   └── utils/               # Utilities
├── docker-compose.yml       # Infrastructure
├── requirements.txt         # Dependencies
├── .env                     # Environment variables
└── README.md               # This file
```

## License

MIT
