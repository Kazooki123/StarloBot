from nextcord.ext import commands


class RedditPosts(commands.Cog):
    """RedditPosts — this feature is still in development."""

    def __init__(self, bot):
        self.bot = bot


def setup(bot):
    bot.add_cog(RedditPosts(bot))
