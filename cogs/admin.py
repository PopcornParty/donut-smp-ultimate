import discord
from discord import app_commands
from discord.ext import commands
from bot.embeds import base_embed, success_embed, error_embed

class Admin(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="apistatus", description="Check API key status")
    @app_commands.default_permissions(administrator=True)
    async def apistatus(self, interaction: discord.Interaction):
        status = self.bot.api.key_manager.get_status()
        embed = base_embed(title="API Status")
        embed.add_field(name="Total Keys", value=str(status["total_keys"]))
        embed.add_field(name="Valid Keys", value=str(status["valid_keys"]))
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="databaseinfo", description="Database information")
    @app_commands.default_permissions(administrator=True)
    async def databaseinfo(self, interaction: discord.Interaction):
        embed = base_embed(title="Database")
        embed.description = "SQLite database is active and initialized on startup."
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="setup", description="Initial bot setup for this server")
    @app_commands.default_permissions(administrator=True)
    async def setup(self, interaction: discord.Interaction):
        db = self.bot.db
        await db.execute(
            "INSERT OR IGNORE INTO guild_configurations (guild_id) VALUES (?)",
            (interaction.guild_id,)
        )
        await db.commit()
        await interaction.response.send_message(embed=success_embed("Server configuration initialized. Use admin commands to set channels and roles."))

async def setup(bot):
    await bot.add_cog(Admin(bot))
