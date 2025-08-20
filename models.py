from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.orm import sessionmaker, declarative_base, relationship
import os


DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///poll.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class Poll(Base):
    __tablename__ = "polls"
id = Column(Integer, primary_key=True)
question = Column(String, nullable=False)
options = relationship("Option", back_populates="poll", cascade="all, delete-orphan")


class Option(Base):
    __tablename__ = "options"
id = Column(Integer, primary_key=True)
text = Column(String, nullable=False)
count = Column(Integer, default=0, nullable=False)
poll_id = Column(Integer, ForeignKey("polls.id"), nullable=False)
poll = relationship("Poll", back_populates="options")