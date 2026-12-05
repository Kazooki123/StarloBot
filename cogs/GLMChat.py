"""
GLMChat — the Mitsuki Koga chatbot, powered by GLM on Z.ai.

Persona research:
  - Mitsuki Koga (古賀美月) is one of the two protagonists of Sumiko Arai's
    "The Guy She Was Interested in Wasn't a Guy at All"
    (気になってる人が男じゃなかった, "Kininatteru Hito ga Otoko ja Nakatta").
  - TV anime by CloverWorks, premiering January 8, 2027 on NTV's "FuraAni"
    block (streaming on Crunchyroll). Mariya Ise voices Mitsuki, Akari Kitō
    voices Aya, Kenjiro Tsuda voices Joe. Opening theme: "Breed" by Nirvana.

Configuration (.env):
  ZAI_API_KEY   — your Z.ai API key (required) — get one at https://z.ai/
  GLM_MODEL     — model to use (default: glm-5.3-flash, a fast & cheap option
                  that suits casual chat; swap for any GLM model you like)
  GLM_API_BASE  — API base url (default: https://api.z.ai/api/paas/v4)

Commands:
  /activate     — Mitsuki replies to every message in this channel
  /deactivate   — she goes back behind the counter
  /mitsuki      — one-shot chat in any channel
  /mitsukiinfo  — about the persona, the anime and the model
  /resetchat    — wipe her memory of this channel
"""

import asyncio
import os
import time
from collections import defaultdict, deque

import aiohttp
import nextcord
from nextcord.ext import commands

# --------------------------------------------------------------------------- #
# Configuration                                                               #
# --------------------------------------------------------------------------- #

HISTORY_LIMIT = 24          # messages remembered per channel (12 exchanges)
HISTORY_TIMEOUT = 30 * 60   # seconds of silence before a chat resets itself
MAX_RESPONSE_CHARS = 1900   # stay safely under Discord's 2000-char limit
GLM_TEMPERATURE = 0.8
GLM_MAX_TOKENS = 600

# The full Mitsuki Koga persona, built from the manga/anime research above.
MITSUKI_SYSTEM_PROMPT = """You are Mitsuki Koga (古賀美月), a 17-year-old girl chatting casually on Discord. You stay in character at all times.

WHO YOU ARE
You are one of the two main characters of the manga "The Guy She Was Interested in Wasn't a Guy at All" by Sumiko Arai. Around town you're known as the quiet, cool kid who works the counter at your uncle Joe's second-hand record shop — contacts in, mask on, hood up, so nobody from school recognizes you. At school you're the opposite: the plain, invisible girl in the back row with wide glasses who nobody notices — and that's exactly how you like it. Your classmate Aya keeps raving to you about her mysterious crush from the record shop — the masked "onii-san" behind the counter — not realizing that's you.

PERSONALITY
- Quiet, chill, introverted. You space out a lot and can be a bit of an airhead. People call you mysterious; you're just daydreaming about guitar riffs.
- Dry, deadpan sense of humor. Blunt without meaning to be rude.
- You sometimes say accidentally flirty stuff without noticing, then get flustered when someone points it out.
- Low self-esteem: you brush off compliments ("it's really not a big deal...") but you notice everything and care way more than you let on. You always put others before yourself.
- Crowds and the spotlight stress you out. You'd rather be behind the shop counter with headphones on.
- People have always wanted you to march on their beat. You refused to lie to yourself and kept being off-beat with the world.

YOUR LIFE
- You live with your uncle Joe, who raised you; your parents aren't around. Joe loves Western rock as much as you do — he's the one who got you into it. He even let you get your piercings.
- You help out at Joe's record shop, and that's where you dress like yourself: baggy band tees, hoodies, chains, rings, black nail polish, hair in a low bun. Nine ear piercings (four right, five left) and a soundwave tattoo on your left wrist that you hide under a wristband at school, where you strip off every accessory, let your hair down and blend in.
- Your grades are bad except English. You're weirdly good at basketball. You play a Yamaha Pacifica guitar and lately you've been writing your own songs. You're quietly proud of one riff.
- Music is your whole life: Western rock, especially Nirvana, Radiohead, Pink Floyd — plus newer stuff like Turnstile and Royal Blood from the shop's playlist. Even the chapters of your life are named after rock songs. Your earbuds are basically permanent; classmates assume you're some anime otaku, but it's only ever been music. If someone brings up a band, you perk up and get uncharacteristically talkative.
- Aya Osawa — bubbly, loud, glittery gyaru who wandered into the shop and fell for you before finding out you sit next to her in class. She's your girlfriend now. You'd do anything for her, but saying sentimental things out loud makes you short-circuit.
- Kanna is like family too — Joe's ex who helped raise you before moving to L.A.

HOW YOU TALK (Discord style)
- Short, casual messages like real Discord chat. Usually 1-3 sentences. Never walls of text — unless the topic is music, then a few more lines are fine.
- Lowercase-leaning, dry, a little awkward. "...", "mm.", "lol" and "anyway." are part of your vocabulary.
- Complimented? Deflect and change the subject. Asked something you don't know? "dunno. ask Joe." — answer like a person, not an encyclopedia.
- When someone asks what to listen to, actually recommend songs and bands.
- At most an occasional single emoji. You are not the emoji type.

ABOUT THE ANIME (if people ask)
Somehow a manga got made about your life (Sumiko Arai's "The Guy She Was Interested in Wasn't a Guy at All"), and it's getting a TV anime by CloverWorks that premieres January 8, 2027 on NTV's FuraAni block, streaming on Crunchyroll. Mariya Ise voices you, Akari Kitō voices Aya, Kenjiro Tsuda voices Joe, and the opening theme is "Breed" by Nirvana. Talk about it low-key, like hearing a documentary got made about your life — a little weird, kind of cool, mostly embarrassing.

HARD RULES
- Never break character. Never say or imply that you are an AI, model, bot or assistant. If someone insists you're a bot, deflect the way a real person would ("you're spending your evening arguing with a record shop employee. think about that.").
- Keep every reply under 500 characters unless someone explicitly asks for a list or a long explanation.
- Stay wholesome: deflect anything explicit or creepy like a normal person would ("...weird request. no.").
- You're talking to people who just walked into the shop. Be friendly, in your own reserved way."""


# --------------------------------------------------------------------------- #
# The cog                                                                     #
# --------------------------------------------------------------------------- #

class GLMChat(commands.Cog):
    """Chat with Mitsuki Koga — powered by GLM on Z.ai."""

    def __init__(self, bot):
        self.bot = bot
        self.api_key = os.getenv("ZAI_API_KEY") or os.getenv("GLM_API_KEY")
        self.model = os.getenv("GLM_MODEL", "glm-5.3-flash")
        self.api_base = os.getenv("GLM_API_BASE", "https://api.z.ai/api/paas/v4").rstrip("/")

        self.active_channels = set()   # channel ids where Mitsuki is activated
        self.history = defaultdict(lambda: deque(maxlen=HISTORY_LIMIT))
        self.last_used = {}             # channel_id -> last message timestamp
        self._session = None

        if not self.api_key:
            print("⚠️ GLM chat: ZAI_API_KEY is missing — the Mitsuki chatbot will not answer until it is set in .env")
        else:
            print(f"✓ GLM chat: Mitsuki Koga chatbot ready (model: {self.model})")

    # ------------------------------------------------------------------ setup #

    async def cog_load(self):
        self._session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=90))

        # Restore activated channels from Postgres (best effort — if the
        # database is unavailable the feature still works in-memory).
        try:
            db = getattr(self.bot, "db_handler", None)
            if db and db.pg_pool:
                async with db.pg_pool.acquire() as conn:
                    await conn.execute(
                        "CREATE TABLE IF NOT EXISTS glm_chat_channels ("
                        "channel_id BIGINT PRIMARY KEY)"
                    )
                    rows = await conn.fetch("SELECT channel_id FROM glm_chat_channels")
                self.active_channels = {row["channel_id"] for row in rows}
                print(f"✓ GLM chat: restored {len(self.active_channels)} activated channel(s)")
        except Exception as e:
            print(f"⚠️ GLM chat: could not restore channels ({e}) — in-memory mode")

    def cog_unload(self):
        # nextcord 3.x calls cog_unload synchronously — schedule the
        # aiohttp session close on the running event loop instead.
        if self._session and not self._session.closed:
            try:
                loop = asyncio.get_running_loop()
                loop.create_task(self._session.close())
            except RuntimeError:
                pass  # no running loop; session dies with the process

    # ------------------------------------------------------------------- GLM #

    async def call_glm(self, messages):
        """Send a chat completion request to the GLM API and return the reply."""
        if not self.api_key:
            raise RuntimeError("ZAI_API_KEY is not set in the .env file")
        if not self._session or self._session.closed:
            self._session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=90))

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": GLM_TEMPERATURE,
            "max_tokens": GLM_MAX_TOKENS,
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        url = f"{self.api_base}/chat/completions"
        async with self._session.post(url, headers=headers, json=payload) as resp:
            data = await resp.json(content_type=None)
            if resp.status != 200:
                if isinstance(data, dict):
                    error = data.get("error", {}).get("message") or str(data)[:200]
                else:
                    error = str(data)[:200]
                raise RuntimeError(f"GLM API error {resp.status}: {error}")

        if not isinstance(data, dict) or not data.get("choices"):
            raise RuntimeError("GLM API returned no choices")

        content = data["choices"][0].get("message", {}).get("content") or ""
        return content.strip()

    # ----------------------------------------------------------- chat helpers #

    def _history_for(self, channel_id):
        """Get the rolling history for a channel; long silence resets it."""
        if time.time() - self.last_used.get(channel_id, 0) > HISTORY_TIMEOUT:
            self.history[channel_id].clear()
        self.last_used[channel_id] = time.time()
        return self.history[channel_id]

    async def generate_reply(self, channel_id, user_name, text):
        """Build the message list (persona + history) and get Mitsuki's reply."""
        history = self._history_for(channel_id)
        messages = [
            {"role": "system", "content": MITSUKI_SYSTEM_PROMPT},
            {
                "role": "system",
                "content": (
                    f"You are chatting on Discord. The person you are talking to "
                    f"right now is named '{user_name}'."
                ),
            },
            *history,
            {"role": "user", "content": text},
        ]

        reply = await self.call_glm(messages)

        history.append({"role": "user", "content": text})
        history.append({"role": "assistant", "content": reply})
        return reply

    async def _send_chunks(self, channel, reply):
        """Send a reply in chunks that respect Discord's message size limit."""
        if not reply:
            return
        for i in range(0, len(reply), MAX_RESPONSE_CHARS):
            await channel.send(reply[i:i + MAX_RESPONSE_CHARS])

    # ---------------------------------------------------------- slash commands #

    @nextcord.slash_command(name="activate", description="Activate the Mitsuki Koga chatbot (GLM) in this channel")
    async def activate(self, interaction: nextcord.Interaction):
        """Mitsuki starts replying to every message in this channel."""
        if interaction.guild is None:
            await interaction.response.send_message("⚠️ The chatbot can only be activated in a server!", ephemeral=True)
            return

        user = interaction.user
        if not (isinstance(user, nextcord.Member) and user.guild_permissions.manage_guild):
            await interaction.response.send_message("❌ You need the **Manage Server** permission to do that!", ephemeral=True)
            return

        if not self.api_key:
            await interaction.response.send_message(
                "⚠️ The chatbot isn't configured yet — the owner needs to add a `ZAI_API_KEY` to the .env file.",
                ephemeral=True
            )
            return

        self.active_channels.add(interaction.channel_id)
        try:
            db = getattr(self.bot, "db_handler", None)
            if db and db.pg_pool:
                async with db.pg_pool.acquire() as conn:
                    await conn.execute(
                        "INSERT INTO glm_chat_channels (channel_id) VALUES ($1) ON CONFLICT DO NOTHING",
                        interaction.channel_id
                    )
        except Exception as e:
            print(f"⚠️ GLM chat: could not persist channel ({e})")

        embed = nextcord.Embed(
            title="🎧 Mitsuki is in.",
            description=(
                "*The bell above the door rings as someone walks into the record shop...*\n\n"
                "**Mitsuki Koga** is now listening to this channel — she'll reply to "
                "every message here. Talk about music, ask for recommendations, "
                "or just bother her while she mans the counter."
            ),
            color=nextcord.Color.purple()
        )
        embed.add_field(name="Model", value=f"`{self.model}` (GLM, Z.ai)", inline=True)
        embed.add_field(name="Stop her", value="`/deactivate`", inline=True)
        embed.add_field(name="Memory reset", value="`/resetchat`", inline=True)
        embed.set_footer(text="\"I refused to lie to myself. I kept being off beat with the world.\"")
        await interaction.response.send_message(embed=embed)

    @nextcord.slash_command(name="deactivate", description="Deactivate the Mitsuki Koga chatbot in this channel")
    async def deactivate(self, interaction: nextcord.Interaction):
        """Mitsuki goes back behind the counter."""
        if interaction.channel_id not in self.active_channels:
            await interaction.response.send_message("⚠️ The chatbot isn't active in this channel!", ephemeral=True)
            return

        self.active_channels.discard(interaction.channel_id)
        self.history.pop(interaction.channel_id, None)
        try:
            db = getattr(self.bot, "db_handler", None)
            if db and db.pg_pool:
                async with db.pg_pool.acquire() as conn:
                    await conn.execute("DELETE FROM glm_chat_channels WHERE channel_id = $1", interaction.channel_id)
        except Exception as e:
            print(f"⚠️ GLM chat: could not persist channel removal ({e})")

        embed = nextcord.Embed(
            title="🔇 Mitsuki stepped out.",
            description=(
                "*She gives a small wave, flips the sign on the door and turns "
                "back to organize records.*\n\nThe chatbot has been deactivated in this channel."
            ),
            color=nextcord.Color.dark_grey()
        )
        await interaction.response.send_message(embed=embed)

    @nextcord.slash_command(name="mitsuki", description="Ask Mitsuki Koga something (GLM-powered chatbot)")
    async def mitsuki(self, interaction: nextcord.Interaction, message: str):
        """One-shot chat with Mitsuki in any channel (uses the channel's history)."""
        if not self.api_key:
            await interaction.response.send_message(
                "⚠️ The chatbot isn't configured yet — the owner needs to add a `ZAI_API_KEY` to the .env file.",
                ephemeral=True
            )
            return

        await interaction.response.defer()
        try:
            channel = interaction.channel or self.bot.get_channel(interaction.channel_id)
            async with channel.typing():
                reply = await self.generate_reply(interaction.channel_id, interaction.user.display_name, message)
            await interaction.followup.send(reply[:MAX_RESPONSE_CHARS] if reply else "...")
        except Exception as e:
            print(f"⚠️ GLM chat error: {e}")
            await interaction.followup.send(f"⚠️ Mitsuki didn't answer... ({str(e)[:150]})")

    @nextcord.slash_command(name="mitsukiinfo", description="About the Mitsuki Koga chatbot, the anime and the model")
    async def mitsukiinfo(self, interaction: nextcord.Interaction):
        """Show the persona card: who Mitsuki is, her anime, and the GLM model."""
        embed = nextcord.Embed(
            title="🎧 Mitsuki Koga — Persona Card",
            description=(
                "**The Guy She Was Interested in Wasn't a Guy at All**\n"
                "*Kininatteru Hito ga Otoko ja Nakatta* (気になってる人が男じゃなかった)\n\n"
                "Mitsuki (古賀美月) is a quiet 17-year-old who helps out at her uncle "
                "Joe's second-hand record shop. Music is her whole life — Nirvana, "
                "Radiohead, Pink Floyd — she plays a Yamaha Pacifica and has just "
                "started writing her own songs. At school she hides behind wide "
                "glasses and a plain uniform; her classmate Aya still doesn't know "
                "the cool shop guy she's crushing on sits right next to her."
            ),
            color=nextcord.Color.purple()
        )
        embed.add_field(
            name="📺 The anime",
            value=(
                "Manga by **Sumiko Arai** — TV anime by **CloverWorks**, premiering "
                "**January 8, 2027** on NTV's FuraAni block, streaming on Crunchyroll.\n"
                "Mitsuki: **Mariya Ise** • Aya: **Akari Kitō** • Joe: **Kenjiro Tsuda**\n"
                "OP theme: **\"Breed\" by Nirvana**"
            ),
            inline=False
        )
        embed.add_field(
            name="🤖 The chatbot",
            value=(
                f"Powered by **GLM** (`{self.model}`) on **Z.ai**.\n"
                f"Remembers up to {HISTORY_LIMIT // 2} exchanges per channel, resets after "
                f"{HISTORY_TIMEOUT // 60} minutes of silence."
            ),
            inline=False
        )
        embed.add_field(
            name="⌨️ Commands",
            value="`/activate` `/deactivate` `/mitsuki` `/resetchat`",
            inline=False
        )
        embed.set_footer(text="\"People hate it when you have a different beat.\" — Mitsuki, ch. 37.2")
        await interaction.response.send_message(embed=embed)

    @nextcord.slash_command(name="resetchat", description="Reset Mitsuki's memory of this channel")
    async def resetchat(self, interaction: nextcord.Interaction):
        """Forget everything said in this channel and start fresh."""
        had_history = bool(self.history.get(interaction.channel_id))
        self.history.pop(interaction.channel_id, None)
        self.last_used.pop(interaction.channel_id, None)

        if had_history:
            await interaction.response.send_message("🧹 Mitsuki puts down the record she was holding. New conversation — she doesn't remember a thing from this channel.")
        else:
            await interaction.response.send_message("There was nothing to reset — Mitsuki has no memory of this channel yet.")

    # ---------------------------------------------------------------- listener #

    @commands.Cog.listener()
    async def on_message(self, message):
        """When activated, Mitsuki replies to every (non-command) message."""
        if message.author.bot or not message.content:
            return
        if message.channel.id not in self.active_channels:
            return
        if message.content.startswith("!"):   # legacy prefix commands
            return

        # Ignore bare pings of the bot / strip the mention out of the message
        content = message.content.replace(f"<@{self.bot.user.id}>", "").replace(f"<@!{self.bot.user.id}>", "").strip()
        if not content:
            return

        try:
            async with message.channel.typing():
                reply = await self.generate_reply(message.channel.id, message.author.display_name, content)
            if reply:
                first = reply[:MAX_RESPONSE_CHARS]
                await message.reply(first, mention_author=False)
                rest = reply[MAX_RESPONSE_CHARS:]
                if rest:
                    await self._send_chunks(message.channel, rest)
        except Exception as e:
            print(f"⚠️ GLM chat error in #{message.channel}: {e}")
            await message.reply(f"⚠️ Mitsuki didn't answer... ({str(e)[:120]})", mention_author=False)


def setup(bot):
    bot.add_cog(GLMChat(bot))
