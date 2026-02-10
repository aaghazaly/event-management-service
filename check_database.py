"""
Check and create database if it doesn't exist
"""
import asyncio
import asyncpg
from app.config import settings

async def create_database():
    """Create database if it doesn't exist"""
    
    # Parse connection URL to get credentials
    # URL format: postgresql+asyncpg://user:password@host:port/database
    url = settings.DATABASE_URL.replace("postgresql+asyncpg://", "")
    
    # Extract parts
    credentials, rest = url.split("@")
    user, password = credentials.split(":")
    host_port, database = rest.rsplit("/", 1)
    host, port = host_port.split(":") if ":" in host_port else (host_port, "5432")
    
    print(f"Connecting to PostgreSQL at {host}:{port}")
    print(f"User: {user}")
    print(f"Database: {database}")
    
    try:
        # Connect to default 'postgres' database to check/create our database
        conn = await asyncpg.connect(
            user=user,
            password=password,
            host=host,
            port=int(port),
            database='postgres'
        )
        
        # Check if database exists
        exists = await conn.fetchval(
            "SELECT 1 FROM pg_database WHERE datname = $1",
            database
        )
        
        if exists:
            print(f"✓ Database '{database}' already exists")
        else:
            print(f"Creating database '{database}'...")
            await conn.execute(f'CREATE DATABASE "{database}"')
            print(f"✓ Database '{database}' created successfully")
        
        await conn.close()
        print("\n✓ Database check complete!")
        return True
        
    except asyncpg.exceptions.InvalidPasswordError:
        print(f"\n❌ ERROR: Invalid password for user '{user}'")
        print("Please check your credentials in .env file")
        return False
    except Exception as e:
        print(f"\n❌ ERROR: {type(e).__name__}: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure PostgreSQL is running")
        print("2. Check your credentials in .env file")
        print("3. Ensure the PostgreSQL user exists and has proper permissions")
        return False


if __name__ == "__main__":
    success = asyncio.run(create_database())
    if not success:
        exit(1)
