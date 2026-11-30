import discord
from discord import app_commands
from discord.ext import commands
from bot.embeds import base_embed, error_embed, success_embed

class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def is_staff(self, member: discord.Member) -> bool:
        if member.guild_permissions.administrator:
            return True
        return False

    @app_commands.command(name="warn", description="Warn a member")
    @app_commands.default_permissions(moderate_members=True)
    async def warn(self, interaction: discord.Interaction, member: discord.Member, reason: str = "No reason provided"):
        if not self.is_staff(interaction.user):
            await interaction.response.send_message(embed=error_embed("You do not have permission."), ephemeral=True)
            return
        db = self.bot.db
        await db.execute(
            "INSERT INTO warnings (guild_id, user_id, moderator_id, reason) VALUES (?, ?, ?, ?)",
            (interaction.guild_id, member.id, interaction.user.id, reason)
        )
        await db.execute(
            "INSERT INTO moderation_records (guild_id, user_id, moderator_id, action, reason) VALUES (?, ?, ?, ?, ?)",
            (interaction.guild_id, member.id, interaction.user.id, "warn", reason)
        )
        await db.commit()
        await interaction.response.send_message(embed=success_embed(f"Warned {member.mention} for: {reason}"))

    @app_commands.command(name="warnings", description="View warnings for a member")
    @app_commands.default_permissions(moderate_members=True)
    async def warnings(self, interaction: discord.Interaction, member: discord.Member):
        db = self.bot.db
        async with db.execute(
            "SELECT reason, created_at FROM warnings WHERE guild_id = ? AND user_id = ? ORDER BY created_at DESC LIMIT 10",
            (interaction.guild_id, member.id)
        ) as cursor:
            rows = await cursor.fetchall()
        if not rows:
            await interaction.response.send_message(embed=base_embed(description=f"{member} has no warnings."))
            return
        desc = "\n".join(f"• {r[0]} ({r[1]})" for r in rows)
        await interaction.response.send_message(embed=base_embed(title=f"Warnings for {member}", description=desc))

    @app_commands.command(name="kick", description="Kick a member")
    @app_commands.default_permissions(kick_members=True)
    async def kick(self, interaction: discord.Interaction, member: discord.Member, reason: str = "No reason"):
        try:
            await member.kick(reason=reason)
            await interaction.response.send_message(embed=success_embed(f"Kicked {member}."))
        except discord.Forbidden:
            await interaction.response.send_message(embed=error_embed("Missing permissions to kick."))

    @app_commands.command(name="ban", description="Ban a member")
    @app_commands.default_permissions(ban_members=True)
    async def ban(self, interaction: discord.Interaction, member: discord.Member, reason: str = "No reason"):
        try:
            await member.ban(reason=reason)
            await interaction.response.send_message(embed=success_embed(f"Banned {member}."))
        except discord.Forbidden:
            await interaction.response.send_message(embed=error_embed("Missing permissions to ban."))

    @app_commands.command(name="purge", description="Delete messages in channel")
    @app_commands.default_permissions(manage_messages=True)
    async def purge(self, interaction: discord.Interaction, amount: int = 10):
        if amount > 100:
            amount = 100
        deleted = await interaction.channel.purge(limit=amount)
        await interaction.response.send_message(embed=success_embed(f"Deleted {len(deleted)} messages."), ephemeral=True)

async def setup(bot):
    await bot.add_cog(Moderation(bot))
