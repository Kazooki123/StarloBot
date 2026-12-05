import nextcord
from nextcord import Embed
from nextcord.ext import commands


class FamilyTree(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @nextcord.slash_command(name="familytree", description="Shows your family in a graph tree.")
    async def family_tree(
        self,
        interaction: nextcord.Interaction,
        member: nextcord.Member = nextcord.SlashOption(
            description="Whose family tree to show (defaults to you)", required=False
        ),
    ):
        """
        Family trees are not available yet — the marriage/family system is
        still in development. This command stays registered so it can be
        filled in later without breaking the slash command list.
        """
        target = member or interaction.user
        embed = Embed(
            title=f"🌳 {target.display_name}'s Family Tree",
            description=(
                "**The family system is still in development!** 🌱\n\n"
                "Soon you'll be able to marry, adopt and build your family tree here."
            ),
            color=nextcord.Color.green(),
        )
        if target.display_avatar:
            embed.set_thumbnail(url=target.display_avatar.url)
        await interaction.response.send_message(embed=embed)


def setup(bot):
    bot.add_cog(FamilyTree(bot))
