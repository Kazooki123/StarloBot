import nextcord
from nextcord.ext import commands, application_checks


class ReactionRole(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.role_message_id = None

    @nextcord.slash_command(name="setreactionrole", description="Set up a reaction role message (Manage Roles required)")
    @application_checks.has_permissions(manage_roles=True)
    async def setreactionrole(
        self,
        interaction: nextcord.Interaction,
        role: nextcord.Role = nextcord.SlashOption(description="Role given when reacting"),
        emoji: str = nextcord.SlashOption(description="Emoji users react with"),
    ):
        """Sets up a reaction role: react with the emoji to get the role."""
        await interaction.response.send_message(
            f"**React with {emoji}** to get the **{role.name} role!**"
        )
        # interaction.response.send_message returns None — fetch the real message
        message = await interaction.original_message()

        await message.add_reaction(emoji)
        self.role_message_id = message.id
        self.bot.reaction_roles[message.id] = (role.id, emoji)

    @setreactionrole.error
    async def setreactionrole_error(self, interaction: nextcord.Interaction, error):
        """Tell the user when they lack the Manage Roles permission."""
        if isinstance(error, application_checks.ApplicationMissingPermissions):
            await interaction.response.send_message(
                "❌ **You need the Manage Roles permission to use this command!**",
                ephemeral=True,
            )
        else:
            raise error

    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload):
        """
        Assigns role when a user reacts.
        """
        if payload.message_id in self.bot.reaction_roles:
            role_id, _emoji = self.bot.reaction_roles[payload.message_id]
            guild = self.bot.get_guild(payload.guild_id)
            role = guild.get_role(role_id)
            member = guild.get_member(payload.user_id)
            if role and member:
                await member.add_roles(role)

    @commands.Cog.listener()
    async def on_raw_reaction_remove(self, payload):
        """
        Removes role when a user removes their reaction
        """
        if payload.message_id in self.bot.reaction_roles:
            role_id, _emoji = self.bot.reaction_roles[payload.message_id]
            guild = self.bot.get_guild(payload.guild_id)
            role = guild.get_role(role_id)
            member = guild.get_member(payload.user_id)
            if role and member:
                await member.remove_roles(role)


def setup(bot):
    bot.reaction_roles = {}
    bot.add_cog(ReactionRole(bot))
