import datetime
import os

import discord
from discord import app_commands
from discord.ext import tasks
from dotenv import load_dotenv

load_dotenv()

QUESTION_CHANNEL_ID = int(os.getenv("QUESTION_CHANNEL_ID"))
SERVER_ID = int(os.getenv("SERVER_ID"))
TOKEN = os.getenv("TOKEN")

intents = discord.Intents.default()
intents.message_content = True

utc = datetime.timezone.utc
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)


# If no tzinfo is given then UTC is assumed.
time = datetime.time(hour=19, minute=8, tzinfo=utc)

async def send_question():
    channel = client.get_channel(QUESTION_CHANNEL_ID)
    with open("questions.txt", "r+") as f:
        question = f.readline()
        data = f.read()
        f.seek(0)
        f.write(data)
        f.truncate()
    with open("old_questions.txt", "a+") as f:
        f.write(f"{question}\n")

    print(f"Asking {question}")
    await channel.send(question)


@tasks.loop(time=time)
async def questions():
    await send_question()

@tree.command(
    name="qotd_add",
    description="Adds a question to the daily questions",
    guild=discord.Object(id=SERVER_ID)
)
async def add_question(interaction, question: str):
    with open("new_questions.txt", "a+") as file:
        file.write( f"{interaction.user.display_name}: {question}\n")
        print(f"question added: {question}")
    await interaction.response.send_message("Question added to be reviewed by mods.", ephemeral=True)

@client.event
async def on_ready():
    print(f'We have logged in as {client.user}')
    await tree.sync(guild=discord.Object(id=SERVER_ID))
    questions.start()
    print("Ready!")

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    if message.content.startswith('$hello'):
        await message.channel.send('Hello!')

client.run(TOKEN)