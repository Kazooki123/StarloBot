import nextcord
from nextcord.ext import commands
import re
import json
import os
import time


BADWORDS_JSON = os.path.join(os.path.dirname(__file__), '..', 'json', 'badwords.json')

# Simple per-user cooldown (seconds between uses of a command).
# nextcord has no built-in cooldown for slash commands, so we track it manually.
COOLDOWN_SECONDS = 10


class SendDM(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self._last_used = {}  # {(user_id, command_name): monotonic_timestamp}

        try:
            with open(BADWORDS_JSON, 'r') as f:
                data = json.load(f)
                self.badwords = data.get('badwords', [])
        except Exception as e:
            print(f"⚠️ Error loading badwords json file: {e}")
            self.badwords = []

    def filter_message(self, message):
        filtered = message
        for word in self.badwords:
            pattern = rf'\b({word})\b'
            filtered = re.sub(pattern, r'||\1||', filtered, flags=re.IGNORECASE)
        return filtered

    def on_cooldown(self, interaction) -> float:
        """Returns remaining cooldown in seconds, or 0.0 and starts a new one."""
        key = (interaction.user.id, interaction.data.get('name'))
        now = time.monotonic()
        last = self._last_used.get(key)
        if last is not None and now - last < COOLDOWN_SECONDS:
            return COOLDOWN_SECONDS - (now - last)
        self._last_used[key] = now
        return 0.0

    @nextcord.slash_command(name="dm", description="Send an anonymous or signed DM to a server member")
    async def dm(
        self,
        interaction: nextcord.Interaction,
        member: nextcord.Member = nextcord.SlashOption(description="Member who receives the DM"),
        message: str = nextcord.SlashOption(description="The message to send", max_length=1500),
        anonymous: bool = nextcord.SlashOption(description="Hide your name from the message?", default=False),
    ):
        remaining = self.on_cooldown(interaction)
        if remaining > 0:
            await interaction.response.send_message(
                f"⏳ **Slow down!** Try again in **{remaining:.1f} seconds**.",
                ephemeral=True,
            )
            return

        # Prevent self-DMs
        if interaction.user.id == member.id:
            await interaction.response.send_message("❌ **Error:** You can't send DMs to yourself!")
            return

        filtered_message = self.filter_message(message)

        try:
            if anonymous:
                await member.send(f"📩 **Anonymous Message**\n{filtered_message}")
                sender_feedback = "anonymously"
            else:
                await member.send(f"📩 **Message from {interaction.user.display_name}**\n{filtered_message}")
                sender_feedback = "with your name visible"

            if filtered_message != message:
                await interaction.response.send_message(f"✅ **Message sent {sender_feedback}!** (Some content was spoiler-tagged)")
            else:
                await interaction.response.send_message(f"✅ **Message sent {sender_feedback}!**")

        except nextcord.Forbidden:
            await interaction.response.send_message("❌ **Cannot send DM.** User may have DMs disabled or blocked the bot.")

    @nextcord.slash_command(name="reply", description="Reply to your ongoing DM conversation with the bot")
    async def reply(
        self,
        interaction: nextcord.Interaction,
        message: str = nextcord.SlashOption(description="The message to reply with", max_length=1500),
    ):
        if not isinstance(interaction.channel, nextcord.DMChannel):
            await interaction.response.send_message(f"❌ {interaction.user.mention} **This command can only be used in DMs with the bot!**")
            return

        filtered_message = self.filter_message(message)

        await interaction.response.send_message("⚠️ The reply feature is still in development.")


def setup(bot):
    bot.add_cog(SendDM(bot))
