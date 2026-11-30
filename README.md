# Donut SMP Ultimate

A feature-rich, multi-server Discord bot for the Donut SMP Minecraft server.

## Features

- **Player Information**: Lookup, stats, balance, kills, deaths, playtime, account linking
- **Leaderboards**: Interactive paginated leaderboards for all available categories (money, kills, deaths, playtime, shards, blocks, etc.)
- **Auction House**: Current listings, search, recent transactions, item watchlists
- **Moderation**: Warn, kick, ban, purge, warning history
- **Tickets**: Support ticket system with private channels
- **Community**: Welcome, utility commands, bot info
- **Multi-key API support**: Automatic rotation, rate limit awareness, caching
- **SQLite Database**: Persistent storage for links, watchlists, tickets, moderation records
- **Professional Embeds**: Dark charcoal + donut orange branding

## API Integration

Uses the official Donut SMP Public API:
- Base URL: `https://api.donutsmp.net`
- Authentication: `Authorization: Bearer {API_KEY}`
- Rate limit: 250 requests/minute per key

**Implemented Endpoints:**
- `GET /v1/lookup/{user}`
- `GET /v1/stats/{user}`
- `GET /v1/leaderboards/{category}/{page}` (all categories)
- `GET /v1/auction/list/{page}`
- `GET /v1/auction/transactions/{page}`

## Setup

1. Clone the repository
2. Copy `.env.example` to `.env` and fill in your values:
   - `DISCORD_TOKEN` - Your Discord bot token
   - `DONUT_API_KEY` - Primary API key (from in-game `/api`)
   - Additional keys as `DONUT_API_KEY_2`, etc.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the bot:
   ```bash
   python main.py
   ```

## Bot-Hosting Deployment

- Startup file: `main.py`
- Startup command: `python main.py`
- Environment variables: Set via the hosting dashboard
- Database: SQLite file persists if the host supports persistent storage
- Recommended: Python 3.12

## Commands

### Player
- `/player <username>` - Basic player info
- `/stats <username>` - Full statistics
- `/balance <username>` - Money balance
- `/kills <username>` - Kill count
- `/deaths <username>` - Death count
- `/playtime <username>` - Playtime
- `/playerlink <username>` - Link Discord to Minecraft
- `/unlink` - Unlink account
- `/myprofile` - View your linked profile

### Leaderboards
- `/leaderboard <category> [page]` - Interactive leaderboard
- `/baltop` - Top money
- `/topkills` - Top kills
- `/topdeaths` - Top deaths
- `/topplaytime` - Top playtime
- `/myrank <category>` - Your rank (requires link)

### Auctions
- `/auction [page] [search]` - View listings
- `/auctionsearch <query>` - Search listings
- `/auctiontransactions [page]` - Recent sales
- `/marketwatch <item>` - Watch an item
- `/marketlist` - Your watchlist

### Moderation (Staff)
- `/warn <member> [reason]`
- `/warnings <member>`
- `/kick <member> [reason]`
- `/ban <member> [reason]`
- `/purge [amount]`

### Tickets
- `/ticket [topic]` - Open a ticket
- `/ticketclose` - Close current ticket

### Utility
- `/ping`
- `/botinfo`
- `/help`
- `/userinfo [member]`

### Admin
- `/setup` - Initialize server config
- `/apistatus` - API key health
- `/databaseinfo`

## Required Discord Permissions

- Send Messages
- Embed Links
- Manage Messages (for purge)
- Kick Members / Ban Members
- Manage Channels (for tickets)
- Read Message History

## Environment Variables

See `.env.example` for the full list.

## Testing

```bash
pytest tests/
```

## License

MIT - Free to use and modify.

---

Built for the Donut SMP community.
