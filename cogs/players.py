import discord
from discord import app_commands
from discord.ext import commands
from bot.embeds import base_embed, error_embed, player_embed
from bot.config import ACCENT_COLOR, EMOJI_PLAYER, EMOJI_STATS

class Players(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="player", description="Lookup a player's basic information")
    @app_commands.describe(username="Minecraft username")
    async def player(self, interaction: discord.Interaction, username: str):
        await interaction.response.defer()
        data = await self.bot.api.get_player_lookup(username)
        if not data:
            await interaction.followup.send(embed=error_embed(f"Could not find player `{username}` or API unavailable."))
            return
        embed = player_embed(username, data)
        embed.set_author(name="Player Lookup", icon_url=interaction.guild.icon.url if interaction.guild else None)
        await interaction.followup.send(embed=embed)

    @app_commands.command(name="stats", description="Get detailed player statistics")
    @app_commands.describe(username="Minecraft username")
    async def stats(self, interaction: discord.Interaction, username: str):
        await interaction.response.defer()
        data = await self.bot.api.get_player_stats(username)
        if not data:
            await interaction.followup.send(embed=error_embed(f"No stats found for `{username}`."))
            return
        embed = base_embed(title=f"{EMOJI_STATS} Stats: {username}", color=ACCENT_COLOR)
        fields = [
            ("💰 Money", data.get("money", "N/A")),
            ("⚔️ Kills", data.get("kills", "N/A")),
            ("💀 Deaths", data.get("deaths", "N/A")),
            ("⏱️ Playtime", data.get("playtime", "N/A")),
            ("💎 Shards", data.get("shards", "N/A")),
            ("🛠️ Blocks Broken", data.get("broken_blocks", "N/A")),
            ("🧱 Blocks Placed", data.get("placed_blocks", "N/A")),
            ("🧟 Mobs Killed", data.get("mobs_killed", "N/A")),
            ("🛒 Shop Spent", data.get("money_spent_on_shop", "N/A")),
            ("💵 Sell Earnings", data.get("money_made_from_sell", "N/A")),
        ]
        for name, value in fields:
            embed.add_field(name=name, value=str(value), inline=True)
        embed.set_footer(text="Data from Donut SMP API • Cached up to 5 minutes")
        await interaction.followup.send(embed=embed)

    @app_commands.command(name="balance", description="Get a player's money balance")
    async def balance(self, interaction: discord.Interaction, username: str):
        await interaction.response.defer()
        data = await self.bot.api.get_player_stats(username)
        if not data:
            await interaction.followup.send(embed=error_embed("Player not found."))
            return
        embed = base_embed(title=f"Balance: {username}", description=f"💰 **{data.get('money', 'N/A')}**")
        await interaction.followup.send(embed=embed)

    @app_commands.command(name="kills", description="Get a player's kill count")
    async def kills(self, interaction: discord.Interaction, username: str):
        await interaction.response.defer()
        data = await self.bot.api.get_player_stats(username)
        if not data:
            await interaction.followup.send(embed=error_embed("Player not found."))
            return
        embed = base_embed(title=f"Kills: {username}", description=f"⚔️ **{data.get('kills', 'N/A')}**")
        await interaction.followup.send(embed=embed)

    @app_commands.command(name="deaths", description="Get a player's death count")
    async def deaths(self, interaction: discord.Interaction, username: str):
        await interaction.response.defer()
        data = await self.bot.api.get_player_stats(username)
        if not data:
            await interaction.followup.send(embed=error_embed("Player not found."))
            return
        embed = base_embed(title=f"Deaths: {username}", description=f"💀 **{data.get('deaths', 'N/A')}**")
        await interaction.followup.send(embed=embed)

    @app_commands.command(name="playtime", description="Get a player's playtime")
    async def playtime(self, interaction: discord.Interaction, username: str):
        await interaction.response.defer()
        data = await self.bot.api.get_player_stats(username)
        if not data:
            await interaction.followup.send(embed=error_embed("Player not found."))
            return
        embed = base_embed(title=f"Playtime: {username}", description=f"⏱️ **{data.get('playtime', 'N/A')}**")
        await interaction.followup.send(embed=embed)

    @app_commands.command(name="playerlink", description="Link your Discord account to a Minecraft username")
    async def playerlink(self, interaction: discord.Interaction, username: str):
        db = self.bot.db
        await db.execute(
            "INSERT OR REPLACE INTO linked_accounts (discord_id, guild_id, minecraft_username) VALUES (?, ?, ?)",
            (interaction.user.id, interaction.guild_id, username)
        )
        await db.commit()
        await interaction.response.send_message(embed=base_embed(description=f"Linked your account to **{username}**"))

    @app_commands.command(name="unlink", description="Unlink your Minecraft account")
    async def unlink(self, interaction: discord.Interaction):
        db = self.bot.db
        await db.execute(
            "DELETE FROM linked_accounts WHERE discord_id = ? AND guild_id = ?",
            (interaction.user.id, interaction.guild_id)
        )
        await db.commit()
        await interaction.response.send_message(embed=base_embed(description="Account unlinked."))

    @app_commands.command(name="myprofile", description="View your linked Minecraft profile")
    async def myprofile(self, interaction: discord.Interaction):
        db = self.bot.db
        async with db.execute(
            "SELECT minecraft_username FROM linked_accounts WHERE discord_id = ? AND guild_id = ?",
            (interaction.user.id, interaction.guild_id)
        ) as cursor:
            row = await cursor.fetchone()
        if not row:
            await interaction.response.send_message(embed=error_embed("You have not linked a Minecraft account. Use /playerlink"))
            return
        username = row[0]
        await interaction.response.defer()
        lookup = await self.bot.api.get_player_lookup(username)
        stats = await self.bot.api.get_player_stats(username)
        embed = player_embed(username, lookup or {})
        if stats:
            embed.add_field(name="💰 Money", value=stats.get("money", "N/A"), inline=True)
            embed.add_field(name="⚔️ Kills", value=stats.get("kills", "N/A"), inline=True)
            embed.add_field(name="💀 Deaths", value=stats.get("deaths", "N/A"), inline=True)
        await interaction.followup.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Players(bot))
