# STARLOBOT

Starlobot is a fun, utility, multi-purpose **Discord** bot that is enjoyable for both users and admins of their discord servers.

Database used: PostgresSQL

Language: Python 3.12/3.13
Server: Rust-based

Chatbot: GLM (Z.ai) — roleplays as **Mitsuki Koga** 🎸

Huggingface models **used**: Stable Diffusion xl-1 & Mistral-7B-Instruct-2.0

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

- !askwiki - Pulls a wiki page, summarizes it and sends it as an embed.
- !ai_img - Generates an A.I image (PREMIUM ONLY).
- !blackjack - Plays a game of blackjack.
- !bibleverse - Sends a bible verse.
- !playcards - Plays a game of cards!
- !jokes - Gets the most funny, random and goofy jokes.
- !bored - Get a random activity to fight boredom.
- !setempire 'name' 'continent' - Set and create your empire! Expand and loot your opponents!
- !statempire - Shows the stats of your empire.
- !event - Trigger a **random** event in your empire.
- !attack @user - Attack someone's empire!
- !quote - Cool Quotes.
- !activate - Activates the **Mitsuki Koga chatbot** powered by GLM in a channel (Manage Server required).
- !deactivate - Deactivates the chatbot.
- !mitsuki - Chat with Mitsuki Koga (GLM chatbot persona).
- !mitsukiinfo - About the chatbot persona, the anime and the model.
- !resetchat - Resets Mitsuki's memory of a channel.
- !apply - Game economy where you apply for a job.
- !work - Work to get paid.
- !wallet - Checks wallet and how much coins you have.
- !play - Plays music (Broken, don't try).
- !stop - Stops the music.
- !call - Call a user a cross discord servers, you can be anonymous also.
- !answer - Answer a call from a stranger.
- !hangup - Hangup a call from a stranger.
- !reportcall - Report a user for abusing the calling system. Even in anonymous we'll still kick its ass.
- !serverstats - Shows statistics of your server.
- !memberinfo - Shows info about the member/user.
- !disconnects - Disconnects from the voice channel.
- !customhelp - A list of commands.
- !searchimage - Search any images from Google.
- !link_to_video - Converts YouTube link to actual video and sends it.
- !link_to_image - Converts image link into an actual image and sends it (Might not be useful).
- !faceswap - Attack 2 images with this command and it'll do a faceswap.
- !browse - Browse to the internet using a TUI like terminal.
- !simulate - Simulate a 3D objects (Cube, Square, etc).
- !sticknote - Stick a message in a channel, can be deactivated of couse.

`Invite Link🔗:` <https://discord.com/oauth2/authorize?client_id=1102401509678927972&permissions=8&integration_type=0&scope=bot>
