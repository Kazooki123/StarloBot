from nextcord.ext import commands


class Leaderboards(commands.Cog):
    """Leaderboards — this feature is still in development."""

    def __init__(self, bot):
        self.bot = bot


def setup(bot):
    bot.add_cog(Leaderboards(bot))
