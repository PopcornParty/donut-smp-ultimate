import discord
from discord import app_commands
from discord.ext import commands
from bot.embeds import base_embed, success_embed, error_embed

class Tickets(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="ticket", description="Open a support ticket")
    async def ticket(self, interaction: discord.Interaction, topic: str = "General Support"):
        guild = interaction.guild
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
            guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True, manage_channels=True)
        }
        channel = await guild.create_text_channel(
            name=f"ticket-{interaction.user.name}",
            overwrites=overwrites,
            reason=f"Ticket by {interaction.user}"
        )
        db = self.bot.db
        await db.execute(
            "INSERT INTO tickets (guild_id, channel_id, user_id, topic) VALUES (?, ?, ?, ?)",
            (guild.id, channel.id, interaction.user.id, topic)
        )
        await db.commit()
        embed = base_embed(title="Support Ticket", description=f"Topic: {topic}\nOpened by {interaction.user.mention}")
        await channel.send(embed=embed, content=interaction.user.mention)
        await interaction.response.send_message(embed=success_embed(f"Ticket created: {channel.mention}"), ephemeral=True)

    @app_commands.command(name="ticketclose", description="Close the current ticket")
    async def ticketclose(self, interaction: discord.Interaction):
        db = self.bot.db
        async with db.execute(
            "SELECT id FROM tickets WHERE channel_id = ? AND status = 'open'",
            (interaction.channel.id,)
        ) as cursor:
            row = await cursor.fetchone()
        if not row:
            await interaction.response.send_message(embed=error_embed("This is not an open ticket channel."))
            return
        await db.execute("UPDATE tickets SET status = 'closed', closed_at = CURRENT_TIMESTAMP WHERE channel_id = ?", (interaction.channel.id,))
        await db.commit()
        await interaction.response.send_message(embed=success_embed("Ticket closed. Channel will be deleted in 10 seconds."))
        await interaction.channel.delete(delay=10)

async def setup(bot):
    await bot.add_cog(Tickets(bot))
