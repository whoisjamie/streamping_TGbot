from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from database.models import User, Subscription
import logging

logger = logging.getLogger(__name__)

class SubscriptionService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_or_create_user(self, telegram_id: int, username: str = None, full_name: str = None) -> User:
        result = await self.session.execute(select(User).where(User.id == telegram_id))
        user = result.scalar_one_or_none()
        
        if not user:
            user = User(id=telegram_id, username=username, full_name=full_name)
            self.session.add(user)
            await self.session.commit()
        else:
            # Update info if changed
            if user.username != username or user.full_name != full_name:
                user.username = username
                user.full_name = full_name
                await self.session.commit()
        
        return user

    async def add_subscription(self, user_id: int, platform: str, channel_id: str, channel_name: str) -> tuple[bool, str]:
        """
        Returns (Success, Message)
        """
        # Ensure user exists
        user = await self.get_or_create_user(user_id)

        # Check limit for free users
        if not user.is_premium:
            current_subs = await self.get_user_subscriptions(user_id)
            from config.settings import settings
            if len(current_subs) >= settings.MAX_FREE_SUBSCRIPTIONS:
                return False, "limit_reached"

        # Check if already subscribed
        stmt = select(Subscription).where(
            Subscription.user_id == user_id,
            Subscription.platform == platform,
            Subscription.channel_id == channel_id
        )
        result = await self.session.execute(stmt)
        if result.scalar_one_or_none():
            return False, "already_subscribed"

        # Add subscription
        sub = Subscription(
            user_id=user_id,
            platform=platform,
            channel_id=channel_id,
            channel_name=channel_name
        )
        self.session.add(sub)
        try:
            await self.session.commit()
            return True, "subscribed"
        except IntegrityError:
            await self.session.rollback()
            return False, "error"

    async def remove_subscription(self, user_id: int, subscription_id: int) -> bool:
        stmt = delete(Subscription).where(
            Subscription.id == subscription_id,
            Subscription.user_id == user_id
        )
        result = await self.session.execute(stmt)
        await self.session.commit()
        return result.rowcount > 0

    async def get_user_subscriptions(self, user_id: int) -> list[Subscription]:
        stmt = select(Subscription).where(Subscription.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_all_subscriptions_by_platform(self, platform: str) -> list[Subscription]:
        stmt = select(Subscription).where(Subscription.platform == platform)
        result = await self.session.execute(stmt)
        return result.scalars().all()
