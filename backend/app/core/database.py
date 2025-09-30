from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from neo4j import GraphDatabase
from qdrant_client import QdrantClient
import redis
import asyncio
from typing import AsyncGenerator

from app.core.config import settings

# PostgreSQL
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Redis
redis_client = redis.from_url(settings.REDIS_URL)

# Neo4j
neo4j_driver = GraphDatabase.driver(
    settings.NEO4J_URL,
    auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
)

# Qdrant
qdrant_client = QdrantClient(url=settings.QDRANT_URL)

def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_redis():
    """Get Redis client"""
    return redis_client

def get_neo4j():
    """Get Neo4j session"""
    return neo4j_driver.session()

def get_qdrant():
    """Get Qdrant client"""
    return qdrant_client

async def init_db():
    """Initialize databases"""
    # Create PostgreSQL tables
    Base.metadata.create_all(bind=engine)
    
    # Initialize Qdrant collections
    try:
        await init_qdrant_collections()
    except Exception as e:
        print(f"Failed to initialize Qdrant: {e}")
    
    # Initialize Neo4j constraints
    try:
        await init_neo4j_constraints()
    except Exception as e:
        print(f"Failed to initialize Neo4j: {e}")

async def init_qdrant_collections():
    """Initialize Qdrant collections for embeddings"""
    from qdrant_client.models import Distance, VectorParams
    
    collections = [
        {
            "name": "documents",
            "vectors": VectorParams(size=384, distance=Distance.COSINE)
        },
        {
            "name": "conversations",
            "vectors": VectorParams(size=384, distance=Distance.COSINE)
        }
    ]
    
    for collection in collections:
        try:
            qdrant_client.create_collection(
                collection_name=collection["name"],
                vectors_config=collection["vectors"]
            )
        except Exception as e:
            print(f"Collection {collection['name']} might already exist: {e}")

async def init_neo4j_constraints():
    """Initialize Neo4j constraints and indexes"""
    with neo4j_driver.session() as session:
        constraints = [
            "CREATE CONSTRAINT user_id IF NOT EXISTS FOR (u:User) REQUIRE u.id IS UNIQUE",
            "CREATE CONSTRAINT conversation_id IF NOT EXISTS FOR (c:Conversation) REQUIRE c.id IS UNIQUE",
            "CREATE CONSTRAINT message_id IF NOT EXISTS FOR (m:Message) REQUIRE m.id IS UNIQUE",
            "CREATE INDEX user_email IF NOT EXISTS FOR (u:User) ON (u.email)",
            "CREATE INDEX conversation_created_at IF NOT EXISTS FOR (c:Conversation) ON (c.created_at)",
            "CREATE INDEX message_timestamp IF NOT EXISTS FOR (m:Message) ON (m.timestamp)"
        ]
        
        for constraint in constraints:
            try:
                session.run(constraint)
            except Exception as e:
                print(f"Constraint might already exist: {e}")

async def close_db_connections():
    """Close all database connections"""
    redis_client.close()
    neo4j_driver.close()
    qdrant_client.close()