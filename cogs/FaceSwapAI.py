import os
import io
import aiohttp
import nextcord
from nextcord.ext import commands, application_checks


class FaceSwapAI(commands.Cog):

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.api_endpoint = os.getenv(
            "FACESWAP_API_ENDPOINT", "https://api.piapi.ai/api/faceswap"
        )

    @nextcord.slash_command(name="faceswap", description="Swap faces between two images")
    @application_checks.guild_only()
    async def faceswap(
        self,
        interaction: nextcord.Interaction,
        first_image: nextcord.Attachment = nextcord.SlashOption(
            description="First image (the face you want to use)"
        ),
        second_image: nextcord.Attachment = nextcord.SlashOption(
            description="Second image (the body / base image)"
        ),
    ):
        """Swap faces between two attached images."""
        # Check API key
        api_key = os.getenv("FACESWAP_API_KEY")
        if not api_key:
            embed = nextcord.Embed(
                title="Configuration error",
                description=(
                    "Face-swap is not configured. Missing environment variable `FACESWAP_API_KEY`."
                ),
                color=nextcord.Color.red(),
            )
            embed.set_footer(text="Ask the server admin to set FACESWAP_API_KEY")
            await interaction.response.send_message(embed=embed)
            return

        # The face-swap API can take a while — defer so Discord shows "thinking"
        await interaction.response.defer()

        # Gather the two images
        try:
            images = []
            async with aiohttp.ClientSession() as session:
                for att in (first_image, second_image):
                    img_bytes = await att.read()
                    if not img_bytes:
                        raise ValueError(f"Attachment `{att.filename}` was empty")
                    images.append(img_bytes)
        except Exception as e:
            embed = nextcord.Embed(
                title="Failed to read images",
                description=str(e),
                color=nextcord.Color.red(),
            )
            await interaction.followup.send(embed=embed)
            return

        # Call the external API with multipart form data
        headers = {"x-api-key": api_key}

        try:
            async with aiohttp.ClientSession() as session:
                data = aiohttp.FormData()
                data.add_field("image1", io.BytesIO(images[0]), filename="image1.jpg", content_type="image/jpeg")
                data.add_field("image2", io.BytesIO(images[1]), filename="image2.jpg", content_type="image/jpeg")

                async with session.post(self.api_endpoint, data=data, headers=headers, timeout=120) as resp:
                    text = await resp.text()
                    if resp.status != 200:
                        raise RuntimeError(f"API error: HTTP {resp.status} - {text}")
                    try:
                        result = await resp.json()
                    except Exception:
                        raise RuntimeError(f"Unexpected API response: {text}")

            out_url = None
            for key in ("output_url", "output", "url", "result", "image_url"):
                if isinstance(result, dict) and key in result:
                    out_url = result[key]
                    break

            if not out_url:
                raise RuntimeError(
                    "API did not return an output URL. Response keys: "
                    f"{', '.join(result.keys() if isinstance(result, dict) else [])}"
                )

            # Fetch the output image
            async with aiohttp.ClientSession() as session:
                async with session.get(out_url, timeout=60) as r2:
                    if r2.status != 200:
                        raise RuntimeError(f"Failed to download result image: HTTP {r2.status}")
                    out_bytes = await r2.read()

            file = nextcord.File(io.BytesIO(out_bytes), filename="faceswap_result.png")

            embed = nextcord.Embed(
                title="Faceswap Result",
                description="Here's the face-swapped image.",
                color=nextcord.Color.green(),
            )
            embed.set_image(url="attachment://faceswap_result.png")
            embed.set_footer(text="Powered by PiAPI AI")

            await interaction.followup.send(embed=embed, file=file)

        except Exception as e:
            embed = nextcord.Embed(
                title="Faceswap Failed!",
                description=str(e),
                color=nextcord.Color.red(),
            )
            embed.add_field(name="Tips", value="Make sure the images are valid and the bot has internet access.")
            await interaction.followup.send(embed=embed)


def setup(bot: commands.Bot):
    bot.add_cog(FaceSwapAI(bot))
