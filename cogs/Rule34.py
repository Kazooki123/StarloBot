import random

import aiohttp
import nextcord
from nextcord.ext import commands, application_checks


API_URL = "https://api.rule34.xxx/index.php"


class Rule34Search(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @nextcord.slash_command(name="rule34", description="Searches images from rule34 (NSFW channels only).")
    @application_checks.is_nsfw()
    async def rule34search(
        self,
        interaction: nextcord.Interaction,
        query: str = nextcord.SlashOption(description="Tags to search for", max_length=200),
        limit: int = nextcord.SlashOption(description="How many results to pick from", default=20, min_value=1, max_value=100),
    ):
        """Searches metadata and images from rule34. Only usable in NSFW channels."""
        await interaction.response.defer(ephemeral=True)

        params = {
            "page": "dapi",
            "s": "post",
            "q": "index",
            "tags": query,
            "limit": limit,
            "json": 1,
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(API_URL, params=params) as resp:
                    if resp.status != 200:
                        return await interaction.followup.send(
                            f"❌ **Search failed** (HTTP {resp.status}).", ephemeral=True
                        )
                    posts = await resp.json(content_type=None)

            if not posts:
                return await interaction.followup.send(
                    f"❌ **No results found for** `{query}`.", ephemeral=True
                )

            post = random.choice(posts)
            image_url = post.get("file_url") or post.get("preview_url")
            if not image_url:
                return await interaction.followup.send(
                    "❌ **Result had no image.** Try again.", ephemeral=True
                )

            embed = nextcord.Embed(
                title="🔍 Rule34 result",
                description=f"Tags: `{query}`",
                color=nextcord.Color.dark_purple(),
            )
            embed.set_image(url=image_url)
            embed.set_footer(text=f"Score: {post.get('score', '—')} | ID: {post.get('id', '—')}")
            await interaction.followup.send(embed=embed, ephemeral=True)

        except Exception as e:
            await interaction.followup.send(f"❌ **An error occurred:** {str(e)[:200]}", ephemeral=True)

    @rule34search.error
    async def rule34_error(self, interaction: nextcord.Interaction, error):
        if isinstance(error, application_checks.ApplicationNSFWChannelRequired):
            await interaction.response.send_message(
                "❌ **This command can only be used in an NSFW channel!**",
                ephemeral=True,
            )
        else:
            raise error


def setup(bot):
    bot.add_cog(Rule34Search(bot))
