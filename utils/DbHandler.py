import asyncpg
from dotenv import load_dotenv
import os
from typing import Optional

load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env'))


class DatabaseHandler:
    """PostgreSQL-only database handler (MongoDB support was removed).

    Every feature now talks to Postgres through the asyncpg pool in
    ``self.pg_pool`` — cogs access it via ``bot.db_handler.pg_pool``.
    """

    def __init__(self):
        self.pg_pool: Optional[asyncpg.Pool] = None

        # Load environment variables with validation
        self.postgres_url = os.getenv('POSTGRES_URL')

        if not self.postgres_url:
            raise ValueError("Missing required environment variable: POSTGRES_URL")

        print("Environment variables loaded successfully:")
        print(f"POSTGRES_URL: Found")

    async def initialize(self):
        """Initialize the PostgreSQL connection pool"""
        await self.init_postgres()

    async def init_postgres(self):
        """Initialize PostgreSQL connection pool"""
        try:
            self.pg_pool = await asyncpg.create_pool(
                self.postgres_url,
                min_size=5,
                max_size=20,
                command_timeout=60
            )
            await self.check_tables()
            print("PostgreSQL connection established successfully!")
        except Exception as e:
            print(f"PostgreSQL connection error: {e}")
            raise

    async def check_tables(self):
        """Check if necessary database tables exist"""
        async with self.pg_pool.acquire() as conn:
            # Check if user_data table exists
            result = await conn.fetchval("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = 'user_data'
                )
            """)
            if not result:
                await self.create_tables()
                print("Database tables created successfully!")
            else:
                print("Database tables already exist!")

    async def create_tables(self):
        """Create necessary database tables if they don't exist"""
        async with self.pg_pool.acquire() as conn:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS user_data (
                    user_id BIGINT PRIMARY KEY,
                    premium_user BOOLEAN DEFAULT FALSE,
                    premium_expiry TIMESTAMP WITH TIME ZONE,
                    birthday DATE,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                )
            """)

            await conn.execute("""
                CREATE TABLE IF NOT EXISTS user_levels (
                    user_id BIGINT,
                    guild_id BIGINT,
                    xp INTEGER DEFAULT 0,
                    level INTEGER DEFAULT 1,
                    last_xp_gain TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    PRIMARY KEY (user_id, guild_id)
                )
            """)
            
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS guild_settings (
                    guild_id BIGINT PRIMARY KEY,
                    mod_channel_id BIGINT,
                    level_channel_id BIGINT,
                    welcome_channel_id BIGINT,
                    log_channel_id BIGINT,
                    prefix VARCHAR(10) DEFAULT '!'
                )
            """)

            await conn.execute("""
                CREATE TABLE IF NOT EXISTS afk_status (
                    user_id BIGINT,
                    guild_id BIGINT,
                    reason TEXT,
                    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    PRIMARY KEY (user_id, guild_id)
                )
            """)
            
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS fact_channels (
                    channel_id BIGINT PRIMARY KEY
                )
            """)

            await conn.execute("""
                CREATE TABLE IF NOT EXISTS member_info (
                    user_id BIGINT PRIMARY KEY,
                    username TEXT,
                    discriminator TEXT,
                    joined_server TIMESTAMP WITH TIME ZONE,
                    joined_discord TIMESTAMP WITH TIME ZONE,
                    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                )
            """)

    async def close(self):
        if self.pg_pool:
            await self.pg_pool.close()

db_handler = DatabaseHandler()
