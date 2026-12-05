import nextcord
from nextcord.ext import commands


class Confessions(commands.Cog):
    """Anonymous confessions — feature is still in development."""

    def __init__(self, bot):
        self.bot = bot

    @nextcord.slash_command(name="confess", description="Send an anonymous confession to this channel!")
    async def confess(
        self,
        interaction: nextcord.Interaction,
        confession: str = nextcord.SlashOption(
            description="Your confession — it will be posted anonymously", max_length=1000
        ),
    ):
        # Only the bot knows who sent it — the message would be posted anonymously.
        await interaction.response.send_message(
            "**Confession feature is still in development!** 🚧 Your confession was not posted.",
            ephemeral=True,
        )


def setup(bot):
    bot.add_cog(Confessions(bot))
