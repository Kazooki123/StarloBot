import asyncio
import json
import os
import random
import time
from typing import Optional

import nextcord
from nextcord.ext import commands


# Simple per-user cooldown (nextcord has no built-in cooldown for slash commands).
QUIZ_COOLDOWN_SECONDS = 30


def load_quiz_data() -> dict:
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        parent_dir = os.path.dirname(script_dir)
        file_path = os.path.join(parent_dir, 'json', 'emoji-quiz.json')

        with open(file_path, 'r', encoding='utf-8') as file:
            return json.load(file)
    except FileNotFoundError:
        print(f"Error: Could not find emoji-quiz.json at {file_path}")
        return {"questions": []}
    except json.JSONDecodeError:
        print("Error: Invalid JSON format in emoji-quiz.json")
        return {"questions": []}
    except Exception as e:
        print(f"Error loading quiz data: {e}")
        return {"questions": []}


class EmojiQuiz(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.emoji_quiz_data = load_quiz_data()
        self.active_games = {}
        self._last_used = {}  # {user_id: monotonic_timestamp}

    def get_random_question(self) -> Optional[dict]:
        if not self.emoji_quiz_data.get("questions"):
            return None
        return random.choice(self.emoji_quiz_data["questions"])

    @nextcord.slash_command(name="emojiquiz", description="Start an emoji quiz!")
    async def emojiquiz(self, interaction: nextcord.Interaction):
        # Manual per-user cooldown (a slash command cannot use commands.cooldown)
        now = time.monotonic()
        last = self._last_used.get(interaction.user.id)
        if last is not None and now - last < QUIZ_COOLDOWN_SECONDS:
            remaining = QUIZ_COOLDOWN_SECONDS - (now - last)
            await interaction.response.send_message(
                f"Please wait **{remaining:.1f} seconds** before using this command again!",
                ephemeral=True,
            )
            return
        self._last_used[interaction.user.id] = now

        # Check if user is already in a game
        if interaction.user.id in self.active_games:
            await interaction.response.send_message("You already have an active quiz! Finish that one first.")
            return

        # Get a random question
        question = self.get_random_question()
        if not question:
            await interaction.response.send_message("Sorry, no quiz questions are available right now!")
            return

        self.active_games[interaction.user.id] = True

        try:
            # Create and send the quiz embed — this is the ONLY direct response
            embed = nextcord.Embed(
                title="🎮 Emoji Quiz",
                description=f"Guess the word represented by these emojis:\n\n{' '.join(question['emojis'])}",
                color=nextcord.Color.blue()
            )
            embed.add_field(name="Instructions", value="Type your answer in lowercase!", inline=False)
            embed.set_footer(text="You have 30 seconds to answer!")

            await interaction.response.send_message(embed=embed)

            def check(message):
                return (
                        message.author == interaction.user
                        and message.channel == interaction.channel
                        and len(message.content) > 0
                )

            try:
                # Wait for the user's answer
                guess = await interaction.bot.wait_for(
                    'message',
                    timeout=30.0,
                    check=check
                )

                # Check if the answer is correct — sent via followup, the
                # interaction was already answered above
                if guess.content.lower() == question['answer'].lower():
                    result_embed = nextcord.Embed(
                        title="🎉 Correct!",
                        description=f"Congratulations {interaction.user.mention}! You got it right!",
                        color=nextcord.Color.green()
                    )
                else:
                    result_embed = nextcord.Embed(
                        title="❌ Incorrect",
                        description=f"Sorry, the correct answer was: **{question['answer']}**",
                        color=nextcord.Color.red()
                    )

                await interaction.followup.send(embed=result_embed)

            except asyncio.TimeoutError:
                timeout_embed = nextcord.Embed(
                    title="⏰ Time's Up!",
                    description=f"The correct answer was: **{question['answer']}**",
                    color=nextcord.Color.orange()
                )
                await interaction.followup.send(embed=timeout_embed)

        except Exception as e:
            error_embed = nextcord.Embed(
                title="❌ Error",
                description="Sorry, something went wrong with the quiz.",
                color=nextcord.Color.red()
            )
            try:
                if interaction.response.is_done():
                    await interaction.followup.send(embed=error_embed)
                else:
                    await interaction.response.send_message(embed=error_embed)
            except Exception:
                pass
            print(f"Error in emoji quiz: {e}")

        finally:
            self.active_games.pop(interaction.user.id, None)


def setup(bot):
    bot.add_cog(EmojiQuiz(bot))
