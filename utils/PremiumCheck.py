from datetime import datetime

from nextcord.ext import application_checks
from utils.DbHandler import db_handler


class PremiumManager:
    def __init__(self, bot):
        self.bot = bot

    async def is_premium(self, user_id: int) -> bool:
        """
        Check if a user has premium status and if it's still valid
        """
        async with self.bot.db_handler.pg_pool.acquire() as conn:
            record = await conn.fetchrow("""
                SELECT premium_user, premium_expiry 
                FROM user_data 
                WHERE user_id = $1
                """, user_id)

            if not record:
                return False

            if not record['premium_user']:
                return False

            # Check if premium has expired
            if record['premium_expiry'] and record['premium_expiry'] < datetime.now():
                # Premium has expired, update the database
                await conn.execute("""
                    UPDATE user_data 
                    SET premium_user = FALSE 
                    WHERE user_id = $1
                    """, user_id)
                return False

            return True

    async def add_premium(self, user_id: int, duration_days: int) -> bool:
        """
        Add or extend premium status for a user
        """
        try:
            async with self.bot.db_handler.pg_pool.acquire() as conn:
                await conn.execute("""
                    INSERT INTO user_data (user_id, premium_user, premium_expiry)
                    VALUES ($1, TRUE, NOW() + interval '1 day' * $2)
                    ON CONFLICT (user_id) 
                    DO UPDATE SET 
                        premium_user = TRUE,
                        premium_expiry = CASE 
                            WHEN user_data.premium_expiry > NOW() 
                            THEN user_data.premium_expiry + interval '1 day' * $2
                            ELSE NOW() + interval '1 day' * $2
                        END
                    """, user_id, duration_days)
                return True
        except Exception as e:
            print(f"Error adding premium status: {e}")
            return False


def premium_check():
    """
    Decorator to check if a user has premium status.

    This is an *application* (slash command) check, so it actually runs for
    slash commands — the old `commands.check` version was silently ignored
    by nextcord for slash commands.
    """

    async def predicate(interaction):
        if not hasattr(interaction.bot, 'premium_manager'):
            interaction.bot.premium_manager = PremiumManager(interaction.bot)

        is_premium = await interaction.bot.premium_manager.is_premium(interaction.user.id)

        if is_premium:
            return True
        else:
            await interaction.response.send_message(
                f'⚠️ {interaction.user.mention} **This command requires premium status!** Use `/premium` to learn more about premium features.',
                ephemeral=True,
            )
            return False

    return application_checks.check(predicate)
