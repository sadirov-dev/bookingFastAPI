from sqlalchemy.engine import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.declarative import declarative_base


from mysite.config import required_env

DB_URL = required_env("DATABASE_URL")
engine = create_engine(DB_URL)


SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()