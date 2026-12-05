import nextcord
from nextcord.ext import commands
from utils.Paginator import Paginator


class Help(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.commands_per_page = 8
        self.bot_icon_url = "https://pbs.twimg.com/media/EhFNVcSXkAEhlPP?format=jpg&name=large"

    @nextcord.slash_command(name="customhelp")
    async def customhelp(self, interaction):
        all_commands = [
            {"name": "/ban", "value": "**Ban a member (Admin)**"},
            {"name": "/kick", "value": "**Kick a member from the server (Admin)**"},
            {"name": "/bibleverse", "value": "**Returns a bible verse**"},
            {"name": "/afk", "value": "**Set your status to AFK.**"},
            {"name": "/appeal", "value": "**Appeal for a unban.**"},
            {"name": "/playcards", "value": "**Play cards with your friends or opponent!**"},
            {"name": "/jokes", "value": "**Tells a random, cringe, edgy, funny joke**"},
            {"name": "/quote", "value": "**Get random quotes**"},
            {"name": "/steam", "value": "**Search for any Games in the Steam Library!**"},
            {"name": "/epicgames", "value": "**Search for any Games in the Epic Store Library!**"},
            {"name": "/wikipedia", "value": "**Search for Information in Wikipedia!**"},
            {"name": "/animal", "value": "**Shows a random image & fact of an animal!**"},
            {"name": "/searchimage", "value": "**Search and display an image using Google!**"},
            {"name": "/link_to_video", "value": "**Converts a YOUTUBE video link to an actual video**"},
            {"name": "/link_to_image", "value": "**Convert an image link to an actual image**"},
            {"name": "/apply", "value": "**Apply for a job to gain game currencies.**"},
            {"name": "/work", "value": "**To gain more money as a salary.**"},
            {"name": "/wallet", "value": "**To see what you have from your game wallet.**"},
            {"name": "/play", "value": "**Plays a music of your choice!**"},
            {"name": "/stop", "value": "**Stops the music.**"},
            {"name": "/disconnects", "value": "**Disconnects the bot from the voice channel.**"},
            {"name": "/userphone", "value": "**Call a user across Discord servers, you can be anonymous also.**"},
            {"name": "/bored", "value": "**Get a random activity when bored.**"},
            {"name": "/setempire", "value": "**Create your own empire and expand it!**"},
            {"name": "/premium", "value": "**Premium info — add, remove and list premium users (Admin subcommands).**"},
            {"name": "/sticknote", "value": "**Stick a message in a channel (set, edit, remove, list).**"},
            {"name": "/swears", "value": "**See who swears the most in this server!**"},
            {"name": "/activate", "value": "**Activate the Mitsuki Koga chatbot (GLM) in this channel!**"},
            {"name": "/deactivate", "value": "**Deactivate the Mitsuki Koga chatbot.**"},
            {"name": "/mitsuki", "value": "**Chat with Mitsuki Koga, the GLM-powered chatbot!**"},
            {"name": "/mitsukiinfo", "value": "**About the chatbot persona, the anime & the model.**"},
            {"name": "/resetchat", "value": "**Reset Mitsuki's memory of this channel.**"},
        ]

        total_pages = (len(all_commands) + self.commands_per_page - 1) // self.commands_per_page

        embeds = []
        for i in range(total_pages):
            start_index = i * self.commands_per_page
            end_index = min(start_index + self.commands_per_page, len(all_commands))
            page_commands = all_commands[start_index:end_index]

            embed = nextcord.Embed(
                title="🤖 Bot Commands | StarloBot",
                description="**List of available commands!🤩**",
                color=nextcord.Color.green()
            )

            for cmd in page_commands:
                embed.add_field(name=cmd["name"], value=cmd["value"], inline=False)

            embed.set_image(url=self.bot_icon_url)
            embed.set_footer(text=f"Page {i + 1}/{total_pages} • More commands to come!")

            embeds.append(embed)

        paginator = Paginator(interaction, embeds, timeout=120)
        await paginator.send()


def setup(bot):
    bot.add_cog(Help(bot))
