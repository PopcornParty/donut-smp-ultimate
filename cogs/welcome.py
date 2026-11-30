import discord
from discord import app_commands
from discord.ext import commands
from bot.embeds import base_embed, success_embed

class Welcome(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        pass

    @app_commands.command(name="welcometest", description="Test the welcome message")
    @app_commands.default_permissions(manage_guild=True)
    async def welcometest(self, interaction: discord.Interaction):
        embed = base_embed(title="Welcome!", description=f"Welcome to the server, {interaction.user.mention}!")
        await interaction.response.send_message(embed=embed)

async def setup(bot):
    await bot.add_cog(Welcome(bot))
