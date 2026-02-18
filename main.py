import uuid
import discord
import os
from pathlib import Path
from dotenv import load_dotenv
from discord.ext import commands

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content= True
bot = commands.Bot(intents=intents)

BASE_DIR = Path.cwd() / "downloads"

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})') # type: ignore

@bot.slash_command(description="Download attachments from a channel")
async def download(ctx: discord.ApplicationContext):
    if not ctx.guild or not isinstance(ctx.channel, (discord.TextChannel, discord.Thread, discord.VoiceChannel)):
        await ctx.respond("This command can only be used in server text channels or threads.", ephemeral=True)
        return

    await ctx.defer()

    category = None
    if isinstance(ctx.channel, discord.Thread):
        if ctx.channel.parent is not None:
            category = ctx.channel.parent.category
    elif hasattr(ctx.channel, "category") and ctx.channel.category:
        category = ctx.channel.category

    category_name = str(category.name) if category else "No Category"
    # print(f"Category name: {category_name}\nCategory Type: {type(category)}")
    channel_name = str(ctx.channel.name)
    # print(f"Channel name: {channel_name}")

    target_dir = BASE_DIR / sanitize_filename(category_name) / sanitize_filename(channel_name)

    count=0
    async for message in ctx.channel.history(limit=None):
        if not message.attachments:
            continue

        msg_date = message.created_at.strftime("%Y-%m-%d")
        msg_datetime = message.created_at.strftime("%Y-%m-%d_%H-%M-%S")

        message_dir = target_dir / msg_date
        message_dir.mkdir(parents=True, exist_ok=True)

        for attachment in message.attachments:
            short_rand = str(uuid.uuid4())[:8]

            clean_filename = sanitize_filename(attachment.filename)
            filename = f"{msg_datetime} - {short_rand} - {clean_filename}"
            
            file_path = message_dir / filename
            print(f"Msg{count} Path: {file_path}")
            await attachment.save(file_path)
            count += 1

    await ctx.followup.send(f"Done. Downloaded {count} files to: `downloads/{category_name}/{channel_name}/`")

def sanitize_filename(name: str) -> str:
    return "".join(c for c in name if c not in '<>:"/\\|?*' )

def main():
    if TOKEN:
        bot.run(TOKEN)
    else:
        print("Error: DISCORD_TOKEN not found in .env file\nplease create a .env file and add the line:\n\nDISCORD_TOKEN=Your_Discord_Bot_Token")


if __name__ == "__main__":
    main()
