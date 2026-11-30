import discord
from discord import app_commands
from discord.ext import commands
from bot.embeds import base_embed, error_embed
from bot.config import ACCENT_COLOR, EMOJI_AUCTION

class Auctions(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="auction", description="View current auction house listings")
    @app_commands.describe(page="Page number", search="Optional search term")
    async def auction(self, interaction: discord.Interaction, page: int = 1, search: str = None):
        await interaction.response.defer()
        data = await self.bot.api.get_auction_list(page, search=search)
        if not data:
            await interaction.followup.send(embed=error_embed("Failed to fetch auctions."))
            return
        embed = base_embed(title=f"{EMOJI_AUCTION} Auction House - Page {page}", color=ACCENT_COLOR)
        if search:
            embed.description = f"Search: `{search}`\n\n"
        lines = []
        for item in data[:10]:
            if not item:
                continue
            name = item.get("item", {}).get("display_name") or item.get("item", {}).get("id", "Unknown Item")
            price = item.get("price", "N/A")
            seller = item.get("seller", {}).get("name", "Unknown") if isinstance(item.get("seller"), dict) else str(item.get("seller", "Unknown"))
            count = item.get("item", {}).get("count", 1)
            lines.append(f"**{name}** x{count} — 💰 `{price}` by {seller}")
        embed.description = (embed.description or "") + ("\n".join(lines) if lines else "No listings found")
        embed.set_footer(text="Note: Data may be cached. Listings change frequently.")
        await interaction.followup.send(embed=embed)

    @app_commands.command(name="auctionsearch", description="Search auction listings")
    async def auctionsearch(self, interaction: discord.Interaction, query: str, page: int = 1):
        await self.auction(interaction, page, search=query)

    @app_commands.command(name="auctiontransactions", description="View recent auction transactions")
    @app_commands.describe(page="Page 1-10")
    async def auctiontransactions(self, interaction: discord.Interaction, page: int = 1):
        if not 1 <= page <= 10:
            await interaction.response.send_message(embed=error_embed("Page must be between 1 and 10."))
            return
        await interaction.response.defer()
        data = await self.bot.api.get_auction_transactions(page)
        if not data:
            await interaction.followup.send(embed=error_embed("Failed to fetch transactions."))
            return
        embed = base_embed(title=f"📜 Recent Transactions - Page {page}")
        lines = []
        for tx in data[:10]:
            if not tx:
                continue
            name = tx.get("item", {}).get("display_name") or tx.get("item", {}).get("id", "Item")
            price = tx.get("price", "N/A")
            seller = tx.get("seller", {}).get("name", "Unknown") if isinstance(tx.get("seller"), dict) else "Unknown"
            lines.append(f"**{name}** sold for 💰 `{price}` by {seller}")
        embed.description = "\n".join(lines) if lines else "No transactions"
        await interaction.followup.send(embed=embed)

    @app_commands.command(name="marketwatch", description="Watch an item for price changes")
    async def marketwatch(self, interaction: discord.Interaction, item_name: str):
        db = self.bot.db
        await db.execute(
            "INSERT OR IGNORE INTO item_watchlists (discord_id, guild_id, item_name) VALUES (?, ?, ?)",
            (interaction.user.id, interaction.guild_id, item_name.lower())
        )
        await db.commit()
        await interaction.response.send_message(embed=base_embed(description=f"Now watching **{item_name}** for updates."))

    @app_commands.command(name="marketlist", description="List your watched items")
    async def marketlist(self, interaction: discord.Interaction):
        db = self.bot.db
        async with db.execute(
            "SELECT item_name FROM item_watchlists WHERE discord_id = ? AND guild_id = ?",
            (interaction.user.id, interaction.guild_id)
        ) as cursor:
            rows = await cursor.fetchall()
        if not rows:
            await interaction.response.send_message(embed=error_embed("You have no watched items."))
            return
        items = "\n".join(f"• {r[0]}" for r in rows)
        await interaction.response.send_message(embed=base_embed(title="Your Watchlist", description=items))

async def setup(bot):
    await bot.add_cog(Auctions(bot))
