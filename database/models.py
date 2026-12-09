from sqlalchemy import Column, Integer, String, Boolean, DateTime, BigInteger, ForeignKey, UniqueConstraint
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.sql import func
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'

    id = Column(BigInteger, primary_key=True)  # Telegram User ID
    username = Column(String, nullable=True)
    full_name = Column(String, nullable=True)
    is_premium = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    subscriptions = relationship("Subscription", back_populates="user", cascade="all, delete-orphan")

class Subscription(Base):
    __tablename__ = 'subscriptions'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey('users.id'), nullable=False)
    platform = Column(String, nullable=False)  # 'youtube' or 'twitch'
    channel_id = Column(String, nullable=False) # YT Channel ID or Twitch User ID
    channel_name = Column(String, nullable=False) # Display name
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="subscriptions")

    __table_args__ = (
        UniqueConstraint('user_id', 'platform', 'channel_id', name='uq_user_platform_channel'),
    )

class NotificationLog(Base):
    __tablename__ = 'notification_logs'

    id = Column(Integer, primary_key=True, autoincrement=True)
    platform = Column(String, nullable=False)
    channel_id = Column(String, nullable=False)
    content_id = Column(String, nullable=False) # Video ID or Stream ID
    sent_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        UniqueConstraint('platform', 'channel_id', 'content_id', name='uq_notification_log'),
    )
