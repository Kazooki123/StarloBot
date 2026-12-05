import aiohttp
import nextcord
from nextcord import Embed, Color
from nextcord.ext import commands


class Animes(commands.Cog):
    """Search anime info via the free Jikan (MyAnimeList) API."""

    def __init__(self, bot):
        self.bot = bot

    @nextcord.slash_command(name="anime", description="Search for an anime and show its info!")
    async def anime(
        self,
        interaction: nextcord.Interaction,
        query: str = nextcord.SlashOption(description="The anime to search for", max_length=100),
    ):
        await interaction.response.defer()

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    "https://api.jikan.moe/v4/anime",
                    params={"q": query, "limit": 1, "sfw": "true"},
                ) as resp:
                    if resp.status != 200:
                        return await interaction.followup.send(
                            f"❌ **Anime search failed** (HTTP {resp.status}). Try again in a moment!"
                        )
                    data = (await resp.json()).get("data") or []

            if not data:
                return await interaction.followup.send(
                    f"❌ **No anime found for** `{query}`. Check the spelling and try again!"
                )

            a = data[0]
            embed = Embed(
                title=f"{a.get('title')} ({a.get('year') or '—'})",
                url=a.get("url"),
                description=(a.get("synopsis") or "No synopsis available.")[:500],
                color=Color.purple(),
            )
            embed.set_thumbnail(url=a.get("images", {}).get("jpg", {}).get("image_url"))
            embed.add_field(name="Score ⭐", value=str(a.get("score") or "—"), inline=True)
            embed.add_field(name="Episodes 📺", value=str(a.get("episodes") or "—"), inline=True)
            embed.add_field(name="Status 📌", value=a.get("status") or "—", inline=True)
            genres = ", ".join(g["name"] for g in a.get("genres", [])[:4]) or "—"
            embed.add_field(name="Genres 🎭", value=genres, inline=True)
            await interaction.followup.send(embed=embed)

        except Exception as e:
            await interaction.followup.send(f"❌ **An error occurred:** {str(e)[:200]}")


def setup(bot):
    bot.add_cog(Animes(bot))
