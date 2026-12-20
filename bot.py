import os
import re
from datetime import datetime, timezone, timedelta
import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True  # Required to read normal chat messages

bot = commands.Bot(command_prefix="!", intents=intents)

# Set your timezone offset (e.g., +3 for Moscow, +10 for Vladivostok, 0 for UTC)
TIMEZONE = timezone(timedelta(hours=10))

# Add your custom events here: "lowercase name": (month, day)
EVENTS = {
    "new year": (1, 1),
    "new years": (1, 1),
    "new year's": (1, 1),
    "valentine": (2, 14),
    "valentines": (2, 14),
    "valentine's": (2, 14),
    "summer": (6, 1),
    "autumn": (9, 1),
    "fall": (9, 1),
    "halloween": (10, 31),
    "winter": (12, 1),
    "christmas": (12, 25),
    "xmas": (12, 25),
    "hyper's bday": (6, 5),   # <-- Change to Hyper's real month & day!
    "hypers bday": (6, 5),
    "hyper's birthday": (6, 5),
    "something happens": (12, 30)
}

def get_easter_date(year: int) -> datetime:
    """Calculates Western Easter Sunday for a given year."""
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return datetime(year, month, day, tzinfo=TIMEZONE)

def get_target_date(event_name: str, now: datetime) -> datetime | None:
    event_name = event_name.strip().lower().rstrip("?!., ")

    if event_name == "easter":
        target = get_easter_date(now.year)
        if target <= now:
            target = get_easter_date(now.year + 1)
        return target

    if event_name in EVENTS:
        month, day = EVENTS[event_name]
        target = datetime(now.year, month, day, tzinfo=TIMEZONE)
        if target <= now:
            target = datetime(now.year + 1, month, day, tzinfo=TIMEZONE)
        return target

    return None

# Matches phrases like "how many days until christmas?" or "how many seconds till hyper's bday"
PATTERN = re.compile(
    r"how many\s+(seconds?|minutes?|hours?|days?|weeks?|months?)\s+(?:until|till|left until|before)\s+(.+)",
    re.IGNORECASE
)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}", flush=True)

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    match = PATTERN.search(message.content)
    if match:
        unit = match.group(1).lower()
        raw_event = match.group(2).strip().rstrip("?!., ")
        now = datetime.now(TIMEZONE)
        target = get_target_date(raw_event, now)

        if target:
            diff = target - now
            total_seconds = diff.total_seconds()

            if unit.startswith("second"):
                value = f"{int(total_seconds):,} seconds"
            elif unit.startswith("minute"):
                value = f"{int(total_seconds // 60):,} minutes"
            elif unit.startswith("hour"):
                value = f"{total_seconds / 3600:,.1f} hours"
            elif unit.startswith("day"):
                value = f"{diff.days:,} days"
            elif unit.startswith("week"):
                value = f"{diff.days / 7:,.1f} weeks"
            elif unit.startswith("month"):
                value = f"{diff.days / 30.44:,.1f} months"

            await message.reply(
                f"There are **{value}** left until **{raw_event.title()}** ({target.strftime('%B %d, %Y')})!"
            )

    await bot.process_commands(message)

TOKEN = os.getenv("DISCORD_TOKEN") or "YOUR_ACTUAL_TOKEN"
bot.run(TOKEN)
