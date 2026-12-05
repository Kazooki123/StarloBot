import nextcord
from nextcord import Embed, Color
from nextcord.ext import commands
import subprocess
import asyncio
import os


class Browser(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        # browsertui.exe sits in the repo root (same folder as main.py)
        repo_root = os.path.dirname(os.path.abspath(__file__))
        self.tui_path = os.path.join(repo_root, "..", "browsertui.exe")

    @nextcord.slash_command(name="browse", description="Browse through the internet in a terminal-style browser!")
    async def browse(
        self,
        interaction: nextcord.Interaction,
        url: str = nextcord.SlashOption(description="The URL to open, e.g. https://archive.org/"),
    ):
        embed = Embed(
            title="☕ Mocha-Caffe TUI Browser",
            description=f"Fetching `{url}`...",
            color=Color.yellow()
        )
        # Defer, then edit: response.send_message returns None, so we can't hold the message.
        await interaction.response.defer()
        await interaction.edit_original_message(embed=embed)

        try:
            proc = await asyncio.create_subprocess_exec(
                self.tui_path, url,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )

            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=60)
            stdout = stdout.decode(errors="ignore")
            stderr = stderr.decode(errors="ignore")

            if stderr:
                embed = Embed(
                    title="❌ Error Running TUI",
                    description=f"```{stderr[:1900]}```",
                    color=Color.red()
                )
                return await interaction.edit_original_message(embed=embed)

            if len(stdout) > 1900:
                stdout = stdout[:1900] + "... (**truncated**)"

            embed = Embed(
                title="☁️ TUI Browser Output",
                description=f"```{stdout[:1900]}```",
                color=Color.green()
            )
            await interaction.edit_original_message(embed=embed)

        except asyncio.TimeoutError:
            embed = Embed(
                title="⏰ Timed Out",
                description="The browser took too long to load that page.",
                color=Color.red()
            )
            await interaction.edit_original_message(embed=embed)

        except Exception as e:
            embed = Embed(
                title="⚠️ Unexpected Error...",
                description=f"```{str(e)[:1900]}```",
                color=Color.red()
            )
            await interaction.edit_original_message(embed=embed)


def setup(bot):
    bot.add_cog(Browser(bot))
