# API Quick Reference

## Headers Required for All Requests

```
X-Username: <your-username>
X-User-Role: <superUser|user>
```

## Categories

### Create Category (superUser only)
```bash
POST /categories
{
  "type": "VIP",
  "price": 500.00
}
```

### List Categories
```bash
GET /categories
```

### Get Category
```bash
GET /categories/{id}
```

### Get Category Price by Type
```bash
GET /categories/type/{category_type}/price

# Examples:
GET /categories/type/VIP/price
GET /categories/type/PREMIUM/price
GET /categories/type/STANDARD/price
GET /categories/type/ECONOMY/price

# Response:
{
  "category_type": "VIP",
  "price": 500.00
}
```

## Venues

### Create Venue (superUser only)
```bash
POST /venues
{
  "number": "V001",
  "name": "Grand Arena",
  "address": "123 Main Street",
  "total_chairs": 100,
  "capacity": {
    "VIP": 20,
    "PREMIUM": 30,
    "STANDARD": 50
  }
}
```

### List Venues (Paginated)
```bash
GET /venues?after_id=10&limit=20
GET /venues?before_id=30&limit=20
```

### Get Venue
```bash
GET /venues/{id}
```

## Events

### Create Event (superUser only)
```bash
POST /events
{
  "name": "Tech Conference 2024",
  "venue_id": 1,
  "date_time_from": "2024-12-31T18:00:00Z",
  "date_time_to": "2024-12-31T23:00:00Z"
}

# Requirements:
# - date_time_from must be in the FUTURE (after current time)
# - date_time_from must be before date_time_to
# - Multiple events can use the same venue at DIFFERENT times
# - Time conflicts are prevented - cannot create overlapping events for the same venue
```

### List Events (Paginated)
```bash
GET /events?after_id=5&limit=10
```

### Get Event
```bash
GET /events/{id}
```

## Chairs

### Create Chair (superUser only)
```bash
POST /chairs
{
  "number": "A001",
  "venue_id": 1,
  "event_id": 1,
  "category_id": 1,
  "status": "AVAILABLE"
}
```

### List Chairs (with filters)
```bash
GET /chairs?venue_id=1
GET /chairs?event_id=1&status=AVAILABLE
GET /chairs?after_id=100&limit=50
```

### Get Available Chairs for Event
```bash
GET /chairs/events/{event_id}/available
```

### Update Chair Status
```bash
PATCH /chairs/{id}/status
{
  "status": "RESERVED",
  "reserved_by": "john_doe"
}

# Note: Only transitions from AVAILABLE to PENDING or RESERVED are allowed
```

### Get Chair
```bash
GET /chairs/{id}
```

## Analytics

### Get Daily Report (superUser only)
```bash
GET /analytics/reports/daily?report_date=2024-01-15
```

### Get Event Analytics (superUser only)
```bash
GET /analytics/reports/events/{event_id}
```

## Kafka Messages

### Get Recent Kafka Messages
```bash
GET /kafka/messages?limit=20
```

### Get Message Count
```bash
GET /kafka/messages/count
```

### Get Consumer Status
```bash
GET /kafka/messages/status
```

### Clear All Messages
```bash
DELETE /kafka/messages
```

## Pagination Response Format

```json
{
  "items": [...],
  "has_next": true,
  "has_previous": false,
  "next_cursor": 30,
  "previous_cursor": null
}
```

## Status Codes

- `200 OK` - Successful GET/PATCH
- `201 Created` - Successful POST
- `400 Bad Request` - Invalid input
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found

## Example cURL Commands

### Create Event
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

### Get Available Chairs
```bash
curl http://localhost:8000/chairs/events/1/available \
  -H "X-Username: user123" \
  -H "X-User-Role: user"
```

### Reserve a Chair
```bash
curl -X PATCH http://localhost:8000/chairs/1/status \
  -H "X-Username: user123" \
  -H "X-User-Role: user" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "RESERVED",
    "reserved_by": "user123"
  }'
```

### View Kafka Messages
```bash
# Get recent messages
curl http://localhost:8000/kafka/messages?limit=10

# Get consumer status
curl http://localhost:8000/kafka/messages/status

# Get message count
curl http://localhost:8000/kafka/messages/count
```
