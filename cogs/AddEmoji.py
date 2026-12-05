import nextcord
import aiohttp
from nextcord.ext import commands, application_checks


class AddEmoji(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @nextcord.slash_command(name="addemoji", description="Add a custom emoji from an image URL")
    @application_checks.has_permissions(manage_emojis=True)
    async def addemoji(
        self,
        interaction: nextcord.Interaction,
        name: str = nextcord.SlashOption(description="Name for the new emoji", max_length=32),
        url: str = nextcord.SlashOption(description="Direct image URL for the emoji"),
    ):
        """Adds a custom emoji. Example: /addemoji name:uwu url:https://image.uwu"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        image_data = await response.read()
                        emoji = await interaction.guild.create_custom_emoji(name=name, image=image_data)
                        await interaction.response.send_message(f"**📦 Added emoji:** {emoji}")
                    else:
                        await interaction.response.send_message("❌ Failed to download the image or it's too big.")
        except Exception as e:
            await interaction.response.send_message(f"⚠️ **Error:** {e}", ephemeral=True)

    @addemoji.error
    async def addemoji_error(self, interaction: nextcord.Interaction, error):
        """Tell the user when they lack the Manage Emojis permission."""
        if isinstance(error, application_checks.ApplicationMissingPermissions):
            await interaction.response.send_message(
                "❌ **You need the Manage Emojis permission to use this command!**",
                ephemeral=True,
            )
        else:
            raise error


def setup(bot):
    bot.add_cog(AddEmoji(bot))
