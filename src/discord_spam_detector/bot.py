import discord
import joblib
import os
import csv
import ipaddress
import re
import time
from collections import defaultdict, deque
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv
from discord import app_commands

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
FEEDBACK_PATH = DATA_DIR / "feedback.csv"
MODEL_PATH = PROJECT_ROOT / "models" / "spam_model.pkl"

# Load environment variables
load_dotenv(PROJECT_ROOT / ".env")

TOKEN = os.getenv("DISCORD_TOKEN")

# Load trained ML model
model = joblib.load(MODEL_PATH)

# Configure Discord intents
intents = discord.Intents.default()
intents.message_content = True

bot = discord.Client(intents=intents)

# Spam confidence threshold
SPAM_THRESHOLD = 0.70

# Message flood settings
FLOOD_WINDOW_SECONDS = 8
FLOOD_MESSAGE_LIMIT = 5
recent_messages = defaultdict(deque)

# Suspicious link settings
URL_PATTERN = re.compile(
    r"(?:https?://|www\.)[^\s<>\"]+",
    re.IGNORECASE
)

SHORT_URL_DOMAINS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "is.gd",
    "buff.ly",
    "ow.ly",
    "cutt.ly"
}

TRUSTED_DOMAINS = {
    "discord.com",
    "discordapp.com",
    "steamcommunity.com",
    "youtube.com",
    "youtu.be",
    "google.com",
    "github.com"
}

SUSPICIOUS_URL_TERMS = (
    "free-nitro",
    "nitro-gift",
    "discord-gift",
    "gift-card",
    "verify-account",
    "account-security",
    "login-now",
    "wallet",
    "prize",
    "giveaway"
)


def is_trusted_domain(host):
    host = host.lower().rstrip(".")
    return any(
        host == domain or host.endswith("." + domain)
        for domain in TRUSTED_DOMAINS
    )


def find_suspicious_link(text):
    for match in URL_PATTERN.findall(text):
        url = match.rstrip(".,!?;:)]}")

        if not url.lower().startswith(("http://", "https://")):
            url = "https://" + url

        try:
            parsed = urlparse(url)
            host = (parsed.hostname or "").lower().rstrip(".")
        except ValueError:
            return url

        if not host:
            continue

        if is_trusted_domain(host):
            continue

        if host in SHORT_URL_DOMAINS:
            return url

        try:
            if ipaddress.ip_address(host).is_private:
                return url
        except ValueError:
            pass

        if "@" in parsed.netloc:
            return url

        if "xn--" in host:
            return url

        combined = (host + parsed.path).lower()
        if any(term in combined for term in SUSPICIOUS_URL_TERMS):
            return url

    return None


def is_message_flood(message, now=None):
    now = time.monotonic() if now is None else now
    key = (message.guild.id, message.channel.id, message.author.id)
    timestamps = recent_messages[key]

    while timestamps and now - timestamps[0] > FLOOD_WINDOW_SECONDS:
        timestamps.popleft()

    timestamps.append(now)
    return len(timestamps) >= FLOOD_MESSAGE_LIMIT


async def delete_and_warn(message, reason):
    try:
        await message.delete()
        await message.channel.send(
            f"{message.author.mention}, your message was removed: {reason}",
            delete_after=5
        )
        print(f"{reason} detected from {message.author}")

    except discord.Forbidden:
        print("Missing permission to delete messages.")

    except discord.HTTPException as error:
        print(f"Discord API error: {error}")


#feedback
def save_feedback(message, label):

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    file_exists = FEEDBACK_PATH.exists()

    with open(
        FEEDBACK_PATH,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        if not file_exists:
            writer.writerow(["message", "label"])

        writer.writerow([message, label])

    print(f"Saved feedback: {label}")



#events
@bot.event
async def on_ready():

    await tree.sync()
    print(f"Bot is online: {bot.user}")


@bot.event
async def on_message(message):

    # Ignore bots and DMs
    if message.author.bot or message.guild is None:
        return

    text = message.content.strip()

    if not text:
        return

    flood_detected = is_message_flood(message)
    suspicious_url = find_suspicious_link(text)

    if suspicious_url:
        await delete_and_warn(
            message,
            f"suspicious link ({suspicious_url})"
        )
        return

    if flood_detected:
        await delete_and_warn(
            message,
            "message flooding"
        )
        return

    # Get spam probability
    probabilities = model.predict_proba([text])[0]

    classes = model.named_steps["classifier"].classes_

    spam_index = list(classes).index("spam")
    spam_probability = probabilities[spam_index]

    print(
        f"Message: {text} | "
        f"Spam probability: {spam_probability:.2%}"
    )

    # Flag high-confidence spam
    if spam_probability >= SPAM_THRESHOLD:
        await delete_and_warn(
            message,
            "possible spam"
        )

#slash commands

tree = app_commands.CommandTree(bot)

@tree.command(
    name="reportspam",
    description="Submit a message as spam to help the spam detection."
)
@app_commands.checks.has_permissions(manage_messages=True)
async def reportspam(
    interaction: discord.Interaction,
    message: str
):

    save_feedback("\n" + '"' + message + '"', "spam")

    await interaction.response.send_message(
        "Message saved as spam feedback!",
        ephemeral=True
    )


@tree.command(
    name="reportnormal",
    description="Submit a legitimate message to help the spam detection."
)
@app_commands.checks.has_permissions(manage_messages=True)
async def reportnormal(
    interaction: discord.Interaction,
    message: str
):

    save_feedback("\n" + '"' + message + '"', "normal")

    await interaction.response.send_message(
        "Message saved as normal feedback!",
        ephemeral=True
    )


bot.run(TOKEN)
