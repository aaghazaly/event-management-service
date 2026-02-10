
sudo docker build -t aaaghazaly/event-management-service:latest .

docker build -t event-service .

docker push aaaghazaly/event-management-service:latest


# Ubuntu Desktop 20.04 ( has host networking that allows the container to share your computer's network stack directly )

sudo docker run -d \
  --name event-management-service \
  --network="host" \
  --env-file .env \
  aaaghazaly/event-management-service  


# Windows 10 


docker run -d ^
  --name event-service ^
  -p 8000:8000 ^
  -e DATABASE_URL="postgresql+asyncpg://postgres:1234@host.docker.internal:5432/event_management_db" ^
  -e REDIS_URL="redis://host.docker.internal:6379/0" ^
  -e KAFKA_BOOTSTRAP_SERVERS="host.docker.internal:9092" ^
  event-service



========================================
Testing Guide
1. Create Categories
curl -X POST http://localhost:8000/categories \
  -H "X-Username: admin" \
  -H "X-User-Role: superUser" \
  -H "Content-Type: application/json" \
  -d '{"type": "VIP", "price": 500.00}'
  
  
  
  
2. Create Venue
curl -X POST http://localhost:8000/venues \
  -H "X-Username: admin" \
  -H "X-User-Role: superUser" \
  -H "Content-Type: application/json" \
  -d '{
    "number": "V0023",
    "name": " Arena",
    "address": "13 Main St",
    "total_chairs": 150,
    "capacity": {"VIP": 20, "STANDARD": 80}
  }'
  
http://localhost:8000/docs



# Get VIP price
curl http://localhost:8000/categories/type/VIP/price
# Get PREMIUM price
curl http://localhost:8000/categories/type/PREMIUM/price
# Get STANDARD price
curl http://localhost:8000/categories/type/STANDARD/price
# Get ECONOMY price
curl http://localhost:8000/categories/type/ECONOMY/price
 
# GET EVENTS FOR api call
curl http://localhost:8000/events/all
 
  
ALTER TABLE events DROP CONSTRAINT IF EXISTS events_venue_id_key;  
  
consume kafka topic   
curl http://localhost:8000/kafka/messages/status
curl http://localhost:8000/kafka/messages 
  
3. Create Event
curl -X POST http://localhost:8000/events \
  -H "X-Username: admin" \
  -H "X-User-Role: superUser" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "abdo Conference 2024",
    "venue_id": 1,
    "date_time_from": "2025-12-31T18:00:00Z",
    "date_time_to": "2025-12-31T23:00:00Z"
  }'
  
  
4. List Events (Paginated)
curl http://localhost:8000/events?limit=10


5. Get Available Chairs
curl http://localhost:8000/chairs/events/1/available


6. Update Chair Status
curl -X PATCH http://localhost:8000/chairs/4/status \
  -H "X-Username: abdelrhman" \
  -H "X-User-Role: user" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "RESERVED",
    "reserved_by": "abdelrhman"
  }'
  



curl -X PATCH http://localhost:8000/chairs/19/status \
  -H "X-Username: abdelrhman" \
  -H "X-User-Role: user" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "RESERVED",
    "reserved_by": "abdelrhman"
  }'
  
  
  
7. Test Kafka Consumer
# In one terminal, monitor logs
docker-compose logs -f



# In another terminal, send test event
python test_kafka_producer.py



8. Get Analytics
curl http://localhost:8000/analytics/reports/daily \
  -H "X-Username: admin" \
  -H "X-User-Role: superUser"
  
  
  
  
  
  
  
  
  
  
 =============================================================================================== 
python3 -m venv .venv

source .venv/bin/activate

python -m uvicorn app.main:app --reload

pip install -r requirements.txt



sudo docker run -d \
  --name redis-stack-server \
  -p 6379:6379 \
  redis/redis-stack-server:latest

sudo docker run -d \
  --name redis-stack-server \
  -p 6379:6379 \
  -e REDIS_ARGS="--requirepass StrongPassword123" \
  redis/redis-stack-server:latest
    
  
  
  
=============================================================================================================================



1-
cd /usr/local/kafka  

# Start Zookeeper using the default configuration:

sudo bin/zookeeper-server-start.sh config/zookeeper.properties



# With Zookeeper running, you can now start the Kafka broker.

    # Open another terminal and navigate to the Kafka directory:

cd /usr/local/kafka

# Start the Kafka broker:

sudo bin/kafka-server-start.sh config/server.properties



# Create a Kafka Topic
 
cd /usr/local/kafka

# Create a new topic:

sudo bin/kafka-topics.sh --create --topic reservation-events-topic --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1

# Produce Messages to the Kafka Topic

cd /usr/local/kafka

# Start the Kafka producer:

sudo bin/kafka-console-producer.sh --topic reservation-events-topic --bootstrap-server localhost:9092



#Consume Messages from the Kafka Topic

cd /usr/local/kafka

# Start the Kafka consumer:

sudo bin/kafka-console-consumer.sh --topic reservation-events-topic --from-beginning --bootstrap-server localhost:9092
