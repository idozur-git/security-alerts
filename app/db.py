from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

DATABASE_URL = "postgresql+psycopg://app:app@localhost:5432/alerts" #postgres database url, named alerts
#app:app is username and password to db as by docker-compose

engine = create_engine(DATABASE_URL, echo=True) #one per program, holds the DB connections
SessionLocal = sessionmaker(bind=engine) #factory: SessionLocal() returns a new session

class Base(DeclarativeBase): #father class that all tables in the program will extend, inherits from ORM library
    pass