import os
import aiosqlite
import logging
from pathlib import Path

logger = logging.getLogger("donut.db")

DB_PATH = os.getenv("DATABASE_PATH", "donut_smp.db")
_db = None

async def get_db():
    global _db
    if _db is None:
        _db = await aiosqlite.connect(DB_PATH)
        _db.row_factory = aiosqlite.Row
        await _db.execute("PRAGMA foreign_keys = ON")
        await _db.execute("PRAGMA journal_mode = WAL")
    return _db

async def init_db():
    db = await get_db()
    await db.executescript("""
    CREATE TABLE IF NOT EXISTS guild_configurations (
        guild_id INTEGER PRIMARY KEY,
        prefix TEXT DEFAULT '!',
        welcome_channel INTEGER,
        goodbye_channel INTEGER,
        log_channel INTEGER,
        leaderboard_channel INTEGER,
        notification_channel INTEGER,
        staff_role INTEGER,
        admin_role INTEGER,
        verified_role INTEGER,
        ticket_category INTEGER,
        welcome_message TEXT,
        verification_enabled INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS linked_accounts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        discord_id INTEGER NOT NULL,
        guild_id INTEGER NOT NULL,
        minecraft_username TEXT NOT NULL,
        minecraft_uuid TEXT,
        linked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(discord_id, guild_id)
    );

    CREATE TABLE IF NOT EXISTS player_snapshots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        uuid TEXT,
        money TEXT,
        kills TEXT,
        deaths TEXT,
        playtime TEXT,
        shards TEXT,
        broken_blocks TEXT,
        placed_blocks TEXT,
        mobs_killed TEXT,
        money_spent_on_shop TEXT,
        money_made_from_sell TEXT,
        snapshot_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS player_watchlists (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        discord_id INTEGER NOT NULL,
        guild_id INTEGER NOT NULL,
        username TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(discord_id, guild_id, username)
    );

    CREATE TABLE IF NOT EXISTS item_watchlists (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        discord_id INTEGER NOT NULL,
        guild_id INTEGER NOT NULL,
        item_name TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(discord_id, guild_id, item_name)
    );

    CREATE TABLE IF NOT EXISTS leaderboard_snapshots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category TEXT NOT NULL,
        page INTEGER NOT NULL,
        data TEXT NOT NULL,
        snapshot_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS auction_snapshots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        page INTEGER NOT NULL,
        data TEXT NOT NULL,
        snapshot_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        discord_id INTEGER NOT NULL,
        guild_id INTEGER NOT NULL,
        type TEXT NOT NULL,
        message TEXT NOT NULL,
        sent INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS notification_preferences (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        discord_id INTEGER NOT NULL,
        guild_id INTEGER NOT NULL,
        player_updates INTEGER DEFAULT 1,
        leaderboard_updates INTEGER DEFAULT 1,
        auction_updates INTEGER DEFAULT 1,
        UNIQUE(discord_id, guild_id)
    );

    CREATE TABLE IF NOT EXISTS tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        guild_id INTEGER NOT NULL,
        channel_id INTEGER UNIQUE,
        user_id INTEGER NOT NULL,
        topic TEXT,
        status TEXT DEFAULT 'open',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        closed_at TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS suggestions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        guild_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        content TEXT NOT NULL,
        status TEXT DEFAULT 'pending',
        votes_yes INTEGER DEFAULT 0,
        votes_no INTEGER DEFAULT 0,
        message_id INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS moderation_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        guild_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        moderator_id INTEGER NOT NULL,
        action TEXT NOT NULL,
        reason TEXT,
        duration INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS warnings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        guild_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        moderator_id INTEGER NOT NULL,
        reason TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS command_usage (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        guild_id INTEGER,
        user_id INTEGER,
        command TEXT NOT NULL,
        used_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE INDEX IF NOT EXISTS idx_linked_discord ON linked_accounts(discord_id);
    CREATE INDEX IF NOT EXISTS idx_watch_discord ON player_watchlists(discord_id);
    CREATE INDEX IF NOT EXISTS idx_snapshots_user ON player_snapshots(username);
    CREATE INDEX IF NOT EXISTS idx_mod_user ON moderation_records(user_id);
    """)
    await db.commit()
    logger.info("Database initialized")

async def close_db():
    global _db
    if _db:
        await _db.close()
        _db = None
