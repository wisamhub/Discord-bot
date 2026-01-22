import discord,os
from discord import app_commands, AllowedMentions
from discord.ext import commands
from dotenv import load_dotenv
from typing import Final
from datetime import datetime
import random
from yt_dlp import YoutubeDL
from dadjokes import Dadjoke
import asyncio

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

#----------------------------Fun / commands--------------------------------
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

@tree.command(name="8ball", description="ask the all magical 8ball for it's wisdom in your question")
async def ochoBall(interaction:discord.Interaction, message:str):
    random_color = random.randint(0, 0xFFFFFF)
    responses = ["Yes", "Yep", "Yup", "Absolutely", "Of course", "Sure thing", "No", "Nope", "Nah", "Never", "Not really", "Absolutely not", "lowkirkenuienly", "real", "idc", "sybau yn", "bro that question is so dumb im not giving you a proper answer 😭", "🙏🙏🙏", "💀💀💀", "...", "67", "your gyatt is so massive for saying that homeboy", f"you know who else {message}?"]
    embed = discord.Embed(
        title=f"🎱 {message}",
        description=f"{random.choice(responses)}",
        color=random_color
    )
    await interaction.response.send_message(embed=embed)

@tree.command(name="dadjoke", description="pretty self explanatory")
async def dadjoke(interaction:discord.Interaction):
    dadjoke = Dadjoke()
    await interaction.response.send_message(f"{dadjoke.joke}")

@tree.command(name="avatar", description="send an image of your avatar")
async def avatar(interaction:discord.Interaction, member:discord.Member = None):
    member = member or interaction.user
    random_color = random.randint(0, 0xFFFFFF)
    embed = discord.Embed(
        title= f"{member.name}'s avatar",
        color = random_color,
    )
    embed.set_image(url=member.avatar.with_size(1024).url if member.avatar else member.default_avatar.url)
    embed.set_footer(text=f"Requested by {interaction.user}", icon_url=interaction.user.avatar.url)
    await interaction.response.send_message(embed=embed)


#----------------------------VC / commands--------------------------------
#note: i am not adding anything beyond these 5 commands lol i just wanted to have them cause its a fun thing to do
#VC variables and helper functions
video_queue = []

def add_queue(info, requested_by, vc, url):
    video = {
        "info": info,
        "requested_by": requested_by,
        "vc": vc,
        "url": url
    }
    video_queue.append(video)

#VC / commands
@tree.command(name="play", description="Join the VC and play the given URL")
async def play(interaction: discord.Interaction, url:str):
    if not interaction.user.voice:
        await interaction.response.send_message("you need to join a voice chat first", ephemeral=True)
        return
    voice_channel = interaction.user.voice.channel
    await interaction.response.defer()
    if interaction.guild.voice_client:
        vc = interaction.guild.voice_client
        await vc.move_to(voice_channel)
    else:
        vc = await voice_channel.connect()
        while not vc.is_connected():
            await asyncio.sleep(0.1)
    ydl_opts = {
    "format": "bestaudio/best",
    "quiet": True,
    "noplaylist": True,
    "no_warnings": True
    }
    with YoutubeDL(ydl_opts) as ytl:
        info = ytl.extract_info(url, download=False)
    source = discord.FFmpegPCMAudio(info["url"],before_options="-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",options="-vn")

    #sub function to play the next video if i made it outside the play command the /skip will completely break since play_next is no longer async
    #took me a whole hour to figure why skipping wasnt working
    def play_next(error=None):
        if not video_queue:
            return
        next_video = video_queue.pop(0)
        info = next_video["info"]
        source = discord.FFmpegPCMAudio(
            info["url"],
            before_options="-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
            options="-vn"
        )
        vc.play(source, after=lambda e: play_next(e))   

    if vc.is_playing():
        add_queue(info, interaction.user, vc, url)
        await interaction.followup.send(f"video {info['title']} is now queued")
        return
    vc.play(source, after=lambda e: play_next(e))
    await interaction.followup.send(f"now playing {info['title']}")

# the vc.stop() here triggers the after in the vc.play() in the /play function 
@tree.command(name="skip", description="Skip the current song")
async def skip(interaction: discord.Interaction):
    vc = interaction.guild.voice_client
    if not vc or not vc.is_playing():
        await interaction.response.send_message("Nothing is playing!", ephemeral=True)
        return

    vc.stop()
    await interaction.response.send_message("⏭️ Skipped!")

#this wont show the currently playing video (you already have the link for the video why should i show you that too :/)
@tree.command(name="queue", description="Show all queued videos")
async def queue(interaction: discord.Interaction):
    if not video_queue:
        await interaction.response.send_message("The queue is empty!", ephemeral=True)
        return

    embed = discord.Embed(
        title="🎶 Video Queue",
        color=discord.Color.blurple()
    )

    for i, video in enumerate(video_queue, start=1):
        title = video["info"].get("title", "Unknown title")
        url = video["url"]
        requested_by = video["requested_by"].mention if hasattr(video["requested_by"], "mention") else str(video["requested_by"])
        embed.add_field(
            name=f"{i}. {title}",
            value=f"[Link]({url}) • Requested by: {requested_by}",
            inline=False
        )

    await interaction.response.send_message(embed=embed)

@tree.command(name="pause", description="Pause the currently playing video")
async def pause(interaction: discord.Interaction):
    vc = interaction.guild.voice_client
    if not vc or not vc.is_playing():
        await interaction.response.send_message("Nothing is playing right now!", ephemeral=True)
        return

    vc.pause()
    await interaction.response.send_message("⏸️ Paused the current video")

@tree.command(name="resume", description="Resume the currently paused video")
async def resume(interaction: discord.Interaction):
    vc = interaction.guild.voice_client
    if not vc or not vc.is_paused():
        await interaction.response.send_message("Nothing is paused right now!", ephemeral=True)
        return

    vc.resume()
    await interaction.response.send_message("▶️ Resumed the video")

#----------------------------Utility / commands --------------------------------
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
    embed = discord.Embed(
        title="These are the commands in this bot so far",
        description="""
        -Fun commands: dadjoke, coinflip, 8ball

        -VC commands: play, skip, pause, resume, queue

        -User commands: avatar
        
        -Utility commands: ping, uptime, help

        -Admin commands: talk
        """,
        color=0x21FF00
        )
    embed.set_footer(text="more to come soon!",icon_url=client.user.avatar.url)
    await interaction.response.send_message(embed=embed, ephemeral=True)

#App running
client.run(Token)

