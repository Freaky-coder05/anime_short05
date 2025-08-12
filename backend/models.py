from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String
import time

Base = declarative_base()

def now():
    return int(time.time())

class ShortURL(Base):
    __tablename__ = "shorturls"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, index=True, nullable=False)
    target = Column(String, nullable=False)
    source = Column(String, default="anime")
    clicks = Column(Integer, default=0)
    created_at = Column(Integer, default=now)
    last_click = Column(Integer, default=0)
