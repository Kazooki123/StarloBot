import nextcord
from nextcord.ext import commands
from nextcord.ui import Button, View


async def get_user_balance(bot, user_id):
    async with bot.db_handler.pg_pool.acquire() as connection:
        result = await connection.fetchrow(
            """
            SELECT wallet FROM user_data WHERE user_id = $1;
            """, user_id
        )
    return result['wallet'] if result else 0

async def update_user_balance(bot, user_id, amount):
    async with bot.db_handler.pg_pool.acquire() as connection:
        await connection.execute(
            """
            UPDATE user_data
            SET wallet = wallet + $1
            WHERE user_id = $2
            """, amount, user_id
        )

class MoneyRequestView(View):
    def __init__(self, sender_id, recipient_id, amount, bot):
        super().__init__(timeout=None)
        self.sender_id = sender_id
        self.recipient_id = recipient_id
        self.amount = amount
        self.bot = bot

    @nextcord.ui.button(label="Accept✅", style=nextcord.ButtonStyle.success)
    async def accept_callback(self, interaction: nextcord.Interaction, button: nextcord.ui.Button):
        if interaction.user.id != self.recipient_id:
            await interaction.response.send_message("You are not the intended recipient of this request.")
            return

        # Update database
        await update_user_balance(self.bot, self.recipient_id, -self.amount)
        await update_user_balance(self.bot, self.sender_id, self.amount)

        await interaction.response.send_message(f"Request accepted. {self.amount}🪙 has been transferred to {interaction.guild.get_member(self.sender_id).mention}.")
        await interaction.message.delete()

    @nextcord.ui.button(label="Deny❌", style=nextcord.ButtonStyle.danger)
    async def deny_callback(self, interaction, button: nextcord.ui.Button):
        if interaction.user.id != self.recipient_id:
            await interaction.response.send_message("You are not the intended recipient of this request.")
            return

        await interaction.response.send_message(f"Request denied. {self.amount}🪙 was not transferred.")
        await interaction.message.delete()


class Requests(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @nextcord.slash_command(name="request", description="Send a money request to another user")
    async def request(
        self,
        interaction,
        recipient: nextcord.User = nextcord.SlashOption(description="Who receives the request"),
        amount: int = nextcord.SlashOption(description="How much to request", min_value=1),
    ):
        sender_id = interaction.user.id
        recipient_id = recipient.id

        # Check if the sender has enough balance
        sender_balance = await get_user_balance(self.bot, sender_id)
        if sender_balance < amount:
            await interaction.response.send_message("You do not have enough balance to make this request.")
            return

        embed = nextcord.Embed(
            title="Money Request",
            description=f"{interaction.user.mention} wants to send a request of {amount}🪙 to {recipient.mention}",
            color=nextcord.Color.green()
        )

        view = MoneyRequestView(sender_id, recipient_id, amount, self.bot)

        try:
            await recipient.send(embed=embed, view=view)
            await interaction.response.send_message(f"Request sent to {recipient.mention} successfully.")
        except nextcord.Forbidden:
            await interaction.response.send_message(f"Failed to send a request. {recipient.mention} has DMs disabled.")


def setup(bot):
    bot.add_cog(Requests(bot))
