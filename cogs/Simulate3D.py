import io
import math

import nextcord
from nextcord.ext import commands


class Simulate3D(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @staticmethod
    def _render_rotating_cube(object_name: str, frames: int = 36) -> io.BytesIO:
        """Render a wireframe 3D object as a rotating GIF using only PIL."""
        from PIL import Image, ImageDraw

        if object_name == "pyramid":
            # Square pyramid
            verts = [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1), (0, 1.4, 0)]
            edges = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 4), (1, 4), (2, 4), (3, 4)]
        else:
            # Default: cube
            verts = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
                     (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
            edges = [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4),
                     (0, 4), (1, 5), (2, 6), (3, 7)]

        size = 256
        scale = 70

        def rotate(p, ax, ay):
            x, y, z = p
            # rotate around Y
            x, z = x * math.cos(ay) - z * math.sin(ay), x * math.sin(ay) + z * math.cos(ay)
            # rotate around X
            y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
            return x, y, z

        images = []
        for f in range(frames):
            ay = 2 * math.pi * f / frames
            ax = 0.5

            img = Image.new("RGB", (size, size), (15, 15, 25))
            draw = ImageDraw.Draw(img)

            pts = [rotate(v, ax, ay) for v in verts]
            # simple perspective projection
            proj = [(size / 2 + scale * x / (z + 4), size / 2 - scale * y / (z + 4)) for x, y, z in pts]

            for a, b in edges:
                draw.line([proj[a], proj[b]], fill=(120, 200, 255), width=2)
            for p in proj:
                draw.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=(255, 255, 255))

            images.append(img)

        buf = io.BytesIO()
        images[0].save(buf, format="GIF", save_all=True, append_images=images[1:], duration=80, loop=0)
        buf.seek(0)
        return buf

    @nextcord.slash_command(name="simulate3d", description="Simulates and displays a rotating 3D object!")
    async def simulate3d(
        self,
        interaction: nextcord.Interaction,
        shape: str = nextcord.SlashOption(
            description="Which object to simulate",
            choices=["cube", "pyramid"],
            default="cube",
        ),
    ):
        """Simulates 3D objects as a .gif"""
        await interaction.response.defer()

        try:
            gif = self._render_rotating_cube(shape.lower())
            file = nextcord.File(gif, filename=f"{shape}.gif")
            await interaction.followup.send(f"📐 **Rotating {shape}!**", file=file)
        except Exception as e:
            await interaction.followup.send(f"❌ **An error occurred while simulating:** {str(e)[:200]}")


def setup(bot):
    bot.add_cog(Simulate3D(bot))
