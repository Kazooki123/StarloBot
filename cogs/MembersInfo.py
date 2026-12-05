import datetime

import nextcord
from nextcord.ext import commands


class MemberInfo(commands.Cog):
    """Displays member information and stores it in PostgreSQL."""

    def __init__(self, bot):
        self.bot = bot

    async def _store_member_info(self, member: nextcord.Member):
        """Best-effort upsert of member info into Postgres (member_info table)."""
        db = getattr(self.bot, "db_handler", None)
        if not db or not db.pg_pool:
            return

        async with db.pg_pool.acquire() as conn:
            await conn.execute(
                """
                CREATE TABLE IF NOT EXISTS member_info (
                    user_id BIGINT PRIMARY KEY,
                    username TEXT,
                    discriminator TEXT,
                    joined_server TIMESTAMP WITH TIME ZONE,
                    joined_discord TIMESTAMP WITH TIME ZONE,
                    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                )
                """
            )
            await conn.execute(
                """
                INSERT INTO member_info
                    (user_id, username, discriminator, joined_server, joined_discord, updated_at)
                VALUES ($1, $2, $3, $4, $5, NOW())
                ON CONFLICT (user_id) DO UPDATE SET
                    username = EXCLUDED.username,
                    discriminator = EXCLUDED.discriminator,
                    joined_server = EXCLUDED.joined_server,
                    joined_discord = EXCLUDED.joined_discord,
                    updated_at = NOW()
                """,
                member.id,
                member.name,
                member.discriminator,
                member.joined_at,
                member.created_at,
            )

    @nextcord.slash_command(name="memberinfo", description="Displays information of a Discord member")
    async def memberinfo(self, interaction: nextcord.Interaction, member: nextcord.Member = None):
        if member is None:
            member = interaction.user

        embed = nextcord.Embed(title="Member Information", color=nextcord.Color.blue())
        if member.avatar:
            embed.set_thumbnail(url=member.avatar.url)
        embed.add_field(name="Username:", value=member.name, inline=True)
        embed.add_field(name="Discriminator:", value=member.discriminator, inline=True)
        embed.add_field(name="ID:", value=str(member.id), inline=True)
        if member.joined_at:
            embed.add_field(name="Joined Server:", value=member.joined_at.strftime("%Y-%m-%d %H:%M:%S"), inline=True)
        embed.add_field(name="Joined Discord:", value=member.created_at.strftime("%Y-%m-%d %H:%M:%S"), inline=True)

        await interaction.response.send_message(embed=embed)

        # Store the info in Postgres after replying (deferred so a slow
        # database write can never block or break the visible response).
        try:
            await self._store_member_info(member)
        except Exception as e:
            print(f"memberinfo: could not store info for {member.id}: {type(e).__name__}: {e}")


def setup(bot):
    bot.add_cog(MemberInfo(bot))
