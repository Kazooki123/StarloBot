# STARLOBOT

Starlobot is a fun, utility, multi-purpose **Discord** bot that is enjoyable for both users and admins of their discord servers.

Database used: PostgresSQL

Language: Python 3.12/3.13

Server: Rust-based

Chatbot: GLM (Z.ai) — roleplays as **Mitsuki Koga** 🎸

Huggingface models **used**: Stable Diffusion xl-1 & Mistral-7B-Instruct-2.0

## All commands are Slash Commands ⚡

The whole bot now runs on **slash commands only** — the old `!` exclamation-mark commands are gone. Type `/` in any channel the bot is in and pick a command from the popup.

- Commands are registered with `bot.sync_all_application_commands()` when the bot starts (`main.py`, `on_ready`), so nothing else needs to be configured.
- Slash commands **cannot** be added with `aliases` (that's a `!`-command feature) — every command has one clean `/name`.
- Options have proper descriptions, autocomplete-style choices and permission gating done through `nextcord.ext.application_checks`, so Discord only shows admin commands to admins.

**If `/commands` don't show up, check:**

1. **Invite scope** — the bot must be invited with both `bot` **and** `applications.commands` scopes (see invite link below). A bot invited with only `scope=bot` can never show slash commands, no matter how correct the code is.
2. **Propagation delay** — global commands can take up to ~1 hour to appear everywhere. Restart your Discord client (Ctrl+R) if you just restarted the bot.
3. **Right guild** — commands only appear in servers the bot is actually in.

## GLM Chatbot — Mitsuki Koga 🎸

The chatbot is powered by **GLM** on [Z.ai](https://z.ai/) and roleplays as **Mitsuki Koga**, one of the two protagonists of Sumiko Arai's *The Guy She Was Interested in Wasn't a Guy at All* — manga by Sumiko Arai, TV anime by CloverWorks premiering **January 8, 2027** (NTV's FuraAni block, streaming on Crunchyroll). She's a quiet music nerd who works at her uncle Joe's record shop, plays a Yamaha Pacifica and lives on Western rock (Nirvana, Radiohead, Pink Floyd).

**Setup:**

1. Get an API key at <https://z.ai/> and add it to your `.env`:
   ```
   ZAI_API_KEY=your_key
   GLM_MODEL=glm-5.3-flash   # optional — any GLM model works
   GLM_API_BASE=https://api.z.ai/api/paas/v4
   ```
2. Run `/activate` in a channel (needs the **Manage Server** permission) and Mitsuki starts replying to every message there.
3. `/deactivate` when she needs to go back to the shop.

**Commands:**

- `/activate` — Mitsuki replies to every message in the channel.
- `/deactivate` — deactivate the chatbot.
- `/mitsuki message` — one-shot chat in any channel.
- `/mitsukiinfo` — persona card: who Mitsuki is, her anime, and the model.
- `/resetchat` — wipe her memory of the channel.

She keeps ~12 exchanges of context per channel (auto-reset after 30 minutes of silence), and activated channels persist in Postgres across restarts.

## Commands

Run `/customhelp` in Discord for the full paginated list. Highlights:

**AI & chat**
- `/ai_img prompt` — Generates an A.I image (PREMIUM ONLY).
- `/faceswap first_image second_image` — attach two images and swap faces.
- `/activate` / `/deactivate` / `/mitsuki` / `/mitsukiinfo` / `/resetchat` — the Mitsuki Koga chatbot (GLM).

**Moderation (admin)**
- `/ban member reason` — Ban a member.
- `/kick member reason` — Kick a member.
- `/warn member reason` — Warn a member.
- `/mute member minutes` — Mute for a while.
- `/purge amount` — Bulk delete messages.
- `/channellock` / `/channelunlock` — Lock or unlock a channel.
- `/raidalert` — Lock every channel during a raid.
- `/restore` — Restore messages purged by accident.
- `/modsetchannel` — Set a private moderation log channel.
- `/setreactionrole role emoji` — Reaction roles.
- `/setfactchannel` — Daily fun facts channel.
- `/addemoji name url` — Add a custom emoji.

**Premium (admin subcommands)**
- `/premium` — Premium info & your status.
- `/premium addpremium user days` — Grant premium.
- `/premium removepremium user` — Revoke premium.
- `/premium listpremium` — List premium users.

**Music**
- `/play query` — Plays music (Broken, don't try).
- `/stop`, `/skip`, `/pause`, `/resume`, `/volume`, `/queue` — Player controls.

**Games & economy**
- `/playcards`, `/blackjack`, `/hangman`, `/8ball question`, `/emojiquiz`, `/flagquiz action` — Games.
- `/setempire name continent` + `/empirehelp` — Empires.
- `/apply`, `/work`, `/wallet`, `/request recipient amount` — Economy.
- `/choose_pokemon pokemon_name` / `/battle member` / `/release_pokemon` — Pokemon battles.

**Utility & fun**
- `/sticknote set message` (also `edit`, `remove`, `list`) — Sticky notes that stay at the bottom of the channel.
- `/userphone member anonymous` — Call a user across Discord servers, you can be anonymous also.
- `/answer`, `/decline`, `/hangup`, `/reportcall member reason` — Call management.
- `/swears member`, `/resetswears member`, `/topswearers` — Swear jar.
- `/level member` — XP levels.
- `/wikipedia query`, `/dictionary word`, `/translate text`, `/weather location`, `/timezone`, `/forecast` — Info.
- `/steam game`, `/epicgames`, `/movie`, `/anime` — Media search.
- `/searchimage query`, `/link_to_video url`, `/link_to_image url`, `/convert` — Media tools.
- `/meme input_text`, `/meme_list`, `/memes`, `/kanye`, `/quote`, `/jokes`, `/bored`, `/wouldyourather` — Fun.
- `/aesthetic`, `/ship user1 user2`, `/fakeban member` — Aesthetics.
- `/memberinfo member`, `/serverstat`, `/ping`, `/shardinfo` — Info.
- `/code language`, `/genqr text`, `/marsrover` — Tools.
- `/bibleverse`, `/appeal reason` — Misc.
- `/birthday`, `/afk status`, `/timezone` — Personal.
- `/customhelp` — A list of commands.

`Invite Link🔗:` <https://discord.com/oauth2/authorize?client_id=1102401509678927972&permissions=8&integration_type=0&scope=bot%20applications.commands>
