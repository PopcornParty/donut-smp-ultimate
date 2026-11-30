import discord
from bot.config import EMBED_COLOR, ACCENT_COLOR, GOLD_COLOR, ERROR_COLOR, SUCCESS_COLOR

def base_embed(title: str = None, description: str = None, color: int = EMBED_COLOR) -> discord.Embed:
    embed = discord.Embed(title=title, description=description, color=color)
    embed.set_footer(text="Donut SMP Ultimate", icon_url=None)
    embed.timestamp = discord.utils.utcnow()
    return embed

def error_embed(message: str) -> discord.Embed:
    return base_embed(title="Error", description=message, color=ERROR_COLOR)

def success_embed(message: str) -> discord.Embed:
    return base_embed(title="Success", description=message, color=SUCCESS_COLOR)

def player_embed(username: str, data: dict) -> discord.Embed:
    embed = base_embed(title=f"Player: {username}", color=ACCENT_COLOR)
    if "uuid" in data:
        embed.add_field(name="UUID", value=data["uuid"], inline=False)
    if "rank" in data:
        embed.add_field(name="Rank", value=data.get("rank", "N/A"), inline=True)
    if "location" in data:
        embed.add_field(name="Location", value=data.get("location", "N/A"), inline=True)
    return embed
