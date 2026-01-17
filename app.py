# discord_bot_fixed.py
import discord
from discord import app_commands
import asyncio
import psutil, socket
from datetime import datetime

# ---------------- CONFIG ----------------
TOKEN = "MTQ2MjE1MTMwNDQyMzAxNDQxMw.GvXqn9.77nqTefgaDIg7TlWQoxP7XBnBIbDegVn_4eWHY"  # replace with your bot token
GUILD_ID = 1462150760560066612     # your server ID
CHANNEL_ID = 1462150885760307383   # your channel ID

# ---------------- STATE -----------------
logging_enabled = False
ping_every_log = False

# ---------------- INTENTS ----------------
intents = discord.Intents.default()  # no privileged intents
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)

# ---------------- LOG FUNCTION ------------
def get_device_log():
    host = socket.gethostname()
    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory().percent
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    msg = f"🖥️ **Device:** `{host}`\n🕒 **Time:** `{now}`\n⚙️ **CPU:** `{cpu}%`\n🧠 **RAM:** `{ram}%`"
    if ping_every_log:
        msg = "@everyone 🚨\n" + msg
    return msg

# ---------------- LOG LOOP ----------------
async def log_loop():
    await client.wait_until_ready()
    channel = client.get_channel(CHANNEL_ID)
    if channel is None:
        print("Channel not found!")
        return
    while True:
        if logging_enabled:
            await channel.send(get_device_log())
        await asyncio.sleep(60)  # send every 60 seconds

# ---------------- SLASH COMMANDS -----------
@tree.command(name="log", description="Control logging system", guild=discord.Object(id=GUILD_ID))
@app_commands.describe(action="on / off / ping / unping")
async def log_cmd(interaction: discord.Interaction, action: str):
    global logging_enabled, ping_every_log
    action = action.lower()
    channel = client.get_channel(CHANNEL_ID)
    if action == "on":
        logging_enabled = True
        await interaction.response.send_message("✅ Logging **ENABLED**", ephemeral=True)
        if channel: await channel.send("🟢 **Logging started**")
    elif action == "off":
        logging_enabled = False
        await interaction.response.send_message("⛔ Logging **DISABLED**", ephemeral=True)
        if channel: await channel.send("🔴 **Logging stopped**")
    elif action == "ping":
        ping_every_log = True
        await interaction.response.send_message("📣 All logs will now **ping @everyone**", ephemeral=True)
    elif action == "unping":
        ping_every_log = False
        await interaction.response.send_message("✅ Logs will no longer ping @everyone", ephemeral=True)
    else:
        await interaction.response.send_message("❌ Invalid option. Use: `on`, `off`, `ping`, `unping`", ephemeral=True)

# ---------------- BOT READY ----------------
@client.event
async def on_ready():
    await tree.sync(guild=discord.Object(id=GUILD_ID))
    print(f"[BOT ONLINE] {client.user}")
    client.loop.create_task(log_loop())

# ---------------- RUN BOT ------------------
client.run(TOKEN)
