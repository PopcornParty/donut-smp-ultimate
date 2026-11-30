import os
import logging
from discord.ext import commands
import discord

from api.client import DonutAPIClient
from database.connection import get_db

logger = logging.getLogger("donut.bot")

class DonutBot(commands.Bot):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.api = DonutAPIClient()
        self.db = None
        self.start_time = None

    async def setup_hook(self):
        self.db = await get_db()
        # Load all cogs
        cogs = [
            "cogs.players",
            "cogs.leaderboards",
            "cogs.auctions",
            "cogs.economy",
            "cogs.tracking",
            "cogs.server",
            "cogs.notifications",
            "cogs.welcome",
            "cogs.verification",
            "cogs.tickets",
            "cogs.suggestions",
            "cogs.moderation",
            "cogs.automod",
            "cogs.utility",
            "cogs.admin",
            "cogs.dashboards",
        ]
        for cog in cogs:
            try:
                await self.load_extension(cog)
                logger.info(f"Loaded cog: {cog}")
            except Exception as e:
                logger.error(f"Failed to load {cog}: {e}")

        # Sync commands
        try:
            synced = await self.tree.sync()
            logger.info(f"Synced {len(synced)} slash commands")
        except Exception as e:
            logger.error(f"Failed to sync commands: {e}")

    async def on_ready(self):
        self.start_time = discord.utils.utcnow()
        logger.info(f"Logged in as {self.user} (ID: {self.user.id})")
        logger.info(f"Connected to {len(self.guilds)} guilds")
        await self.change_presence(
            activity=discord.Activity(type=discord.ActivityType.watching, name="Donut SMP | /help")
        )

    async def close(self):
        await self.api.close()
        if self.db:
            await self.db.close()
        await super().close()
