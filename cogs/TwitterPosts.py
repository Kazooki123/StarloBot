from nextcord.ext import commands


class TwitterPosts(commands.Cog):
    """TwitterPosts — this feature is still in development."""

    def __init__(self, bot):
        self.bot = bot


def setup(bot):
    bot.add_cog(TwitterPosts(bot))
