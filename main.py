import discord,os
from discord import app_commands, AllowedMentions
from dotenv import load_dotenv
from typing import Final
from datetime import datetime
import random
from yt_dlp import YoutubeDL
from dadjokes import Dadjoke

#Load token
load_dotenv()
Token: Final[str] = os.getenv('DISCORD_TOKEN')

#variables
intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)
start_time = None

#App startup
@client.event
async def on_ready():
    global start_time
    if start_time is None:
        start_time = datetime.now()
    await tree.sync()
    print(f'Logged on as {client.user}!')

# Fun commands
@tree.command(name="talk", description="Send a message to a channel of your choice")
@app_commands.default_permissions(administrator=True)
async def talk(interaction: discord.Interaction, channel:discord.TextChannel, message:str):
    await channel.send(message)
    await interaction.response.send_message(f"message sent in {channel.name}", ephemeral=True)

@tree.command(name="coinflip", description="guess heads or tails and see if you get it right :D")
@app_commands.choices(
    choice=[
        app_commands.Choice(name="Heads", value="heads"),
        app_commands.Choice(name="Tails", value="tails"),
    ]
)
async def coinflip(interaction:discord.Interaction, choice: app_commands.Choice[str]):
    coin_result = int(random.random()*2)
    if coin_result:
        coin_result = "heads"
    else:
        coin_result = "tails"

    if coin_result == choice.value:
        await interaction.response.send_message(f"you guessed {choice.value}, the coin flips and lands on {coin_result}, you got it right :)")
    else:
        await interaction.response.send_message(f"you guessed {choice.value}, the coin flips and lands on {coin_result}, loser.")

@tree.command(name="dadjoke", description="pretty self explanatory")
async def dadjoke(interaction:discord.Interaction):
    dadjoke = Dadjoke()
    await interaction.response.send_message(f"{dadjoke.joke}")

# Utility commands
@tree.command(name="ping", description="check bot latency")
async def ping(interaction: discord.Interaction):
    latency_ms = round(client.latency * 1000)
    await interaction.response.send_message(f"{latency_ms}ms", ephemeral=True)

@tree.command(name="uptime", description="check how long this bot has been online")
async def uptime(interaction: discord.Interaction):
    elapsed = datetime.now() - start_time
    await interaction.response.send_message(f"{str(elapsed).split('.')[0]}",ephemeral=True)

@tree.command(name="help", description="check bot commands")
async def help(interaction:discord.Interaction):
    await interaction.response.send_message("""
    These are the commands so far
    Fun commands include: dadjoke, coinflip.
    Utility commands include: ping, uptime, help.
    """)

#App running
client.run(Token)

