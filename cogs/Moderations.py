import nextcord
from nextcord.ext import commands, application_checks
import asyncio


async def is_admin(interaction: nextcord.Interaction) -> bool:
    """Slash-command check: caller must have Administrator or Manage Server."""
    if interaction.guild is None or interaction.user is None:
        return False
    perms = interaction.user.guild_permissions
    return perms.administrator or perms.manage_guild


class Moderations(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.deleted_messages = []

    @nextcord.slash_command(name="modsetchannel", description="Set the moderation channel. Only works when the channel is private")
    @application_checks.check(is_admin)
    async def modsetchannel(self, interaction: nextcord.Interaction):
        if not interaction.channel.overwrites_for(interaction.guild.default_role).send_messages is False:
            return await interaction.response.send_message("❌ This command only works in private/mod-only channels!")

        async with self.bot.db_handler.pg_pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO guild_settings (guild_id, mod_channel_id)
                VALUES ($1, $2)
                ON CONFLICT (guild_id)
                DO UPDATE SET mod_channel_id = $2
            """, interaction.guild.id, interaction.channel.id)

        await interaction.response.send_message(f"✅ Set {interaction.channel.mention} as the moderation channel!")

    @nextcord.slash_command(name="ban", description="Ban a user.")
    @application_checks.check(is_admin)
    async def ban(
        self,
        interaction: nextcord.Interaction,
        member: nextcord.Member = nextcord.SlashOption(description="Member to ban"),
        reason: str = nextcord.SlashOption(description="Reason for the ban", default="No reason provided"),
    ):
        if interaction.user.top_role <= member.top_role:
            return await interaction.response.send_message("❌ **You can't ban a member with a higher or equal role!**")

        await member.ban(reason=reason)
        await interaction.response.send_message(f"👩🏼‍⚖️ {member.mention} **has been banned!** Reason: **{reason}**")

    @nextcord.slash_command(name="kick", description="Kick a user out of the server.")
    @application_checks.check(is_admin)
    async def kick(
        self,
        interaction: nextcord.Interaction,
        member: nextcord.Member = nextcord.SlashOption(description="Member to kick"),
        reason: str = nextcord.SlashOption(description="Reason for the kick", default="No reason provided"),
    ):
        if interaction.user.top_role <= member.top_role:
            return await interaction.response.send_message("❌ **You can't kick a member with a higher or equal role!**")

        await member.kick(reason=reason)
        await interaction.response.send_message(f"👢 {member.mention} **has been kicked!** Reason: **{reason}**")

    @nextcord.slash_command(name="warn", description="Warn a user.")
    @application_checks.check(is_admin)
    async def warn(
        self,
        interaction: nextcord.Interaction,
        member: nextcord.Member = nextcord.SlashOption(description="Member to warn"),
        reason: str = nextcord.SlashOption(description="Reason for the warning", default="No reason provided"),
    ):
        await interaction.response.send_message(f"⚠️ {member.mention} **has been warned!** Reason: **{reason}**")

    @nextcord.slash_command(name="mute", description="Mute a user.")
    @application_checks.check(is_admin)
    async def mute(
        self,
        interaction: nextcord.Interaction,
        member: nextcord.Member = nextcord.SlashOption(description="Member to mute"),
        minutes: int = nextcord.SlashOption(description="Mute duration in minutes", default=5, min_value=1, max_value=1440),
    ):
        muted_role = nextcord.utils.get(interaction.guild.roles, name="Muted")

        if not muted_role:
            muted_role = await interaction.guild.create_role(name="Muted")
            for channel in interaction.guild.channels:
                await channel.set_permissions(muted_role, send_messages=False)

        await member.add_roles(muted_role)
        # First (and only) direct response — everything after uses followup
        await interaction.response.send_message(f"🔇 {member.mention} **has been muted** for **{minutes}** minutes!")

        await asyncio.sleep(minutes * 60)
        await member.remove_roles(muted_role)
        await interaction.followup.send(f"🔊 {member.mention} is now **unmuted**.")

    @nextcord.slash_command(name="editnickname", description="Edit the nickname of a user.")
    @application_checks.check(is_admin)
    async def editnickname(
        self,
        interaction: nextcord.Interaction,
        member: nextcord.Member = nextcord.SlashOption(description="Member whose nickname changes"),
        new_nickname: str = nextcord.SlashOption(description="The new nickname", max_length=32),
    ):
        await member.edit(nick=new_nickname)
        await interaction.response.send_message(f"✏️ {member.mention}'s Nickname changed to **{new_nickname}**")

    @nextcord.slash_command(name="channellock", description="Lock a specific channel.")
    @application_checks.check(is_admin)
    async def channellock(self, interaction: nextcord.Interaction):
        await interaction.channel.set_permissions(interaction.guild.default_role, send_messages=False)
        await interaction.response.send_message("🔒 **This channel has been locked!**")

    @nextcord.slash_command(name="channelunlock", description="Unlock a specific channel.")
    @application_checks.check(is_admin)
    async def channelunlock(self, interaction: nextcord.Interaction):
        await interaction.channel.set_permissions(interaction.guild.default_role, send_messages=True)
        await interaction.response.send_message("🔓 **This channel has been unlocked!**")

    @nextcord.slash_command(name="archivechannel", description="Archive a channel, creates a new category when a channel is archived!")
    @application_checks.check(is_admin)
    async def archive_channels(self, interaction: nextcord.Interaction):
        """
        Archive channels that locked
        Will create an empty category and place it very below
        """
        await interaction.response.send_message("📂 **Archiving is still a work in progress!**")

    @nextcord.slash_command(name="raidalert", description="Alert the staff and admin that there's a Raid!")
    @application_checks.check(is_admin)
    async def raidalert(self, interaction: nextcord.Interaction):
        await interaction.response.send_message("🚨 **RAID ALERT!!** All channels are being locked. Admins, check logs!")

        for channel in interaction.guild.channels:
            try:
                await channel.set_permissions(interaction.guild.default_role, send_messages=False)
            except nextcord.HTTPException:
                pass

    @nextcord.slash_command(name="purge", description="Purge a channel (be cautious)")
    @application_checks.check(is_admin)
    async def purge(
        self,
        interaction: nextcord.Interaction,
        amount: int = nextcord.SlashOption(description="Number of messages to purge", default=10, min_value=1, max_value=100),
    ):
        deleted = await interaction.channel.purge(limit=amount)
        self.deleted_messages.extend(deleted)
        await interaction.response.send_message(f"🧹 **Purged {len(deleted)} messages!**", delete_after=5)

    @nextcord.slash_command(name="restore", description="Restore member messages after an accident (There are limits)")
    @application_checks.check(is_admin)
    async def restore(self, interaction: nextcord.Interaction):
        if not self.deleted_messages:
            return await interaction.response.send_message("⚠️ **No messages to restore!**")

        await interaction.response.send_message("🔁 **Restoring messages...**")

        for msg in reversed(self.deleted_messages):
            try:
                embed = nextcord.Embed(
                    description=msg.content,
                    color=0xffffff
                )
                embed.set_author(
                    name=msg.author.display_name,
                    icon_url=msg.author.avatar.url if msg.author.avatar else None,
                )
                await interaction.channel.send(embed=embed)
            except Exception as e:
                print(f"Could not restore message {getattr(msg, 'id', '?')}: {e}")

        self.deleted_messages = []

    # Shared error handler: tells the user when they fail the admin check
    @modsetchannel.error
    @ban.error
    @kick.error
    @warn.error
    @mute.error
    @editnickname.error
    @channellock.error
    @channelunlock.error
    @archive_channels.error
    @raidalert.error
    @purge.error
    @restore.error
    async def moderation_error(self, interaction: nextcord.Interaction, error):
        """Handle failed admin checks for moderation commands."""
        if isinstance(error, application_checks.ApplicationCheckFailure):
            await interaction.response.send_message(
                "❌ **You need Administrator or Manage Server permissions to use this command!**",
                ephemeral=True,
            )
        else:
            raise error


def setup(bot):
    bot.add_cog(Moderations(bot))
