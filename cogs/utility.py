import discord
from discord import app_commands
from discord.ext import commands
from bot.embeds import base_embed

class Utility(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="ping", description="Check bot latency")
    async def ping(self, interaction: discord.Interaction):
        latency = round(self.bot.latency * 1000)
        await interaction.response.send_message(embed=base_embed(description=f"🏓 Pong! `{latency}ms`"))

    @app_commands.command(name="botinfo", description="Information about the bot")
    async def botinfo(self, interaction: discord.Interaction):
        embed = base_embed(title="Donut SMP Ultimate")
        embed.add_field(name="Servers", value=str(len(self.bot.guilds)))
        embed.add_field(name="Latency", value=f"{round(self.bot.latency * 1000)}ms")
        embed.add_field(name="API Keys", value=str(self.bot.api.key_manager.get_status()["valid_keys"]))
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="help", description="Show available commands")
    async def help(self, interaction: discord.Interaction):
        embed = base_embed(title="Donut SMP Ultimate Help")
        embed.description = (
            "**Player Commands**\n"
            "`/player` `/stats` `/balance` `/kills` `/deaths` `/playtime` `/playerlink` `/myprofile`\n\n"
            "**Leaderboards**\n"
            "`/leaderboard` `/baltop` `/topkills` `/topdeaths` `/topplaytime` `/myrank`\n\n"
            "**Auctions**\n"
            "`/auction` `/auctionsearch` `/auctiontransactions` `/marketwatch` `/marketlist`\n\n"
            "**Moderation**\n"
            "`/warn` `/warnings` `/kick` `/ban` `/purge`\n\n"
            "**Community**\n"
            "`/ticket` `/ticketclose` `/ping` `/botinfo`"
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="userinfo", description="Get info about a user")
    async def userinfo(self, interaction: discord.Interaction, member: discord.Member = None):
        member = member or interaction.user
        embed = base_embed(title=str(member))
        embed.set_thumbnail(url=member.display_avatar.url)
        embed.add_field(name="ID", value=str(member.id))
        embed.add_field(name="Joined", value=discord.utils.format_dt(member.joined_at, "R") if member.joined_at else "N/A")
        await interaction.response.send_message(embed=embed)

async def setup(bot):
    await bot.add_cog(Utility(bot))
