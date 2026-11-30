import discord
from discord import app_commands
from discord.ext import commands
from bot.embeds import base_embed, error_embed
from bot.config import GOLD_COLOR, EMOJI_LEADERBOARD

CATEGORIES = {
    "money": "💰 Money",
    "kills": "⚔️ Kills",
    "deaths": "💀 Deaths",
    "playtime": "⏱️ Playtime",
    "shards": "💎 Shards",
    "brokenblocks": "🛠️ Blocks Broken",
    "placedblocks": "🧱 Blocks Placed",
    "mobskilled": "🧟 Mobs Killed",
    "shop": "🛒 Shop Spent",
    "sell": "💵 Sell Earnings",
}

class Leaderboards(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="leaderboard", description="View a leaderboard category")
    @app_commands.describe(category="Leaderboard category", page="Page number (default 1)")
    @app_commands.choices(category=[
        app_commands.Choice(name=v, value=k) for k, v in CATEGORIES.items()
    ])
    async def leaderboard(self, interaction: discord.Interaction, category: str, page: int = 1):
        await interaction.response.defer()
        data = await self.bot.api.get_leaderboard(category, page)
        if not data:
            await interaction.followup.send(embed=error_embed("Failed to fetch leaderboard or invalid category."))
            return
        title = CATEGORIES.get(category, category.title())
        embed = base_embed(title=f"{EMOJI_LEADERBOARD} {title} - Page {page}", color=GOLD_COLOR)
        lines = []
        start = (page - 1) * len(data) + 1 if data else 1
        for i, entry in enumerate(data[:15]):  # Limit display
            rank = start + i
            username = entry.get("username", "Unknown")
            value = entry.get("value", "N/A")
            lines.append(f"**#{rank}** {username} — `{value}`")
        embed.description = "\n".join(lines) if lines else "No data"
        embed.set_footer(text="Use buttons to navigate • Data cached up to 10 minutes")
        view = LeaderboardView(self.bot, category, page)
        await interaction.followup.send(embed=embed, view=view)

    @app_commands.command(name="baltop", description="Top money leaderboard")
    async def baltop(self, interaction: discord.Interaction):
        await self.leaderboard(interaction, "money", 1)

    @app_commands.command(name="topkills", description="Top kills leaderboard")
    async def topkills(self, interaction: discord.Interaction):
        await self.leaderboard(interaction, "kills", 1)

    @app_commands.command(name="topdeaths", description="Top deaths leaderboard")
    async def topdeaths(self, interaction: discord.Interaction):
        await self.leaderboard(interaction, "deaths", 1)

    @app_commands.command(name="topplaytime", description="Top playtime leaderboard")
    async def topplaytime(self, interaction: discord.Interaction):
        await self.leaderboard(interaction, "playtime", 1)

    @app_commands.command(name="myrank", description="Find your rank on a leaderboard (requires linked account)")
    @app_commands.describe(category="Category to check")
    @app_commands.choices(category=[
        app_commands.Choice(name=v, value=k) for k, v in CATEGORIES.items()
    ])
    async def myrank(self, interaction: discord.Interaction, category: str):
        db = self.bot.db
        async with db.execute(
            "SELECT minecraft_username FROM linked_accounts WHERE discord_id = ? AND guild_id = ?",
            (interaction.user.id, interaction.guild_id)
        ) as cursor:
            row = await cursor.fetchone()
        if not row:
            await interaction.response.send_message(embed=error_embed("Link your account first with /playerlink"))
            return
        username = row[0]
        await interaction.response.defer()
        # Search first few pages
        for page in range(1, 6):
            data = await self.bot.api.get_leaderboard(category, page)
            if not data:
                break
            for i, entry in enumerate(data):
                if entry.get("username", "").lower() == username.lower():
                    rank = (page - 1) * len(data) + i + 1
                    embed = base_embed(title=f"Your Rank: {username}")
                    embed.add_field(name="Category", value=CATEGORIES.get(category, category))
                    embed.add_field(name="Rank", value=f"#{rank}")
                    embed.add_field(name="Value", value=entry.get("value", "N/A"))
                    await interaction.followup.send(embed=embed)
                    return
        await interaction.followup.send(embed=error_embed(f"Could not find {username} in the top pages of {category}"))

class LeaderboardView(discord.ui.View):
    def __init__(self, bot, category: str, page: int):
        super().__init__(timeout=180)
        self.bot = bot
        self.category = category
        self.page = page

    @discord.ui.button(label="Previous", style=discord.ButtonStyle.secondary)
    async def previous(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.page > 1:
            self.page -= 1
            await self.update(interaction)

    @discord.ui.button(label="Next", style=discord.ButtonStyle.secondary)
    async def next(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.page += 1
        await self.update(interaction)

    @discord.ui.button(label="Refresh", style=discord.ButtonStyle.primary)
    async def refresh(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.update(interaction)

    async def update(self, interaction: discord.Interaction):
        data = await self.bot.api.get_leaderboard(self.category, self.page)
        if not data:
            await interaction.response.send_message("No more data.", ephemeral=True)
            return
        title = CATEGORIES.get(self.category, self.category.title())
        embed = base_embed(title=f"🏆 {title} - Page {self.page}", color=GOLD_COLOR)
        lines = []
        for i, entry in enumerate(data[:15]):
            rank = (self.page - 1) * len(data) + i + 1
            lines.append(f"**#{rank}** {entry.get('username', '?')} — `{entry.get('value', 'N/A')}`")
        embed.description = "\n".join(lines)
        await interaction.response.edit_message(embed=embed, view=self)

async def setup(bot):
    await bot.add_cog(Leaderboards(bot))
