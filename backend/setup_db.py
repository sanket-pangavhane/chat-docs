#!/usr/bin/env python3
"""
Database setup script for RAG System
Run this script to create database tables and enable pgvector extension
"""

import sys
from sqlalchemy import create_engine, text
from app.core.config import settings
from app.core.database import Base
from app.models import *


def setup_database():
    """Setup database with pgvector extension and create tables"""
    try:
        engine = create_engine(settings.database_url)

        with engine.connect() as conn:
            print("✅ Database connection successful")

            try:
                conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
                conn.commit()
                print("✅ pgvector extension enabled")
            except Exception as e:
                print(f"⚠️  Warning: Could not enable pgvector extension: {e}")
                print("   Please run 'CREATE EXTENSION vector;' manually")

        Base.metadata.create_all(bind=engine)
        print("✅ Database tables created successfully")

        print("\n🎉 Database setup complete!")
        print("\nNext steps:")
        print("1. Copy .env.example to .env and fill in your values")
        print("2. Run: uvicorn app.main:app --reload")
        print("3. Visit http://localhost:8000/docs for API documentation")

    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        print("\nPlease ensure:")
        print("1. PostgreSQL is running")
        print("2. Database exists and connection details are correct")
        print("3. pgvector extension is available")
        sys.exit(1)


if __name__ == "__main__":
    setup_database()
