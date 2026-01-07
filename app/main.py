import os
import discord
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN", "").strip()
GUILD_ID = int(os.getenv("GUILD_ID", "0"))
ALERT_CHANNEL_ID = int(os.getenv("ALERT_CHANNEL_ID", "0"))

raw_ids = os.getenv("WATCHED_USER_IDS", "").strip()
WATCHED_USER_IDS = {int(x.strip()) for x in raw_ids.split(",") if x.strip().isdigit()}

if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN não definido")
if not GUILD_ID:
    raise RuntimeError("GUILD_ID não definido")
if not ALERT_CHANNEL_ID:
    raise RuntimeError("ALERT_CHANNEL_ID não definido")
if not WATCHED_USER_IDS:
    raise RuntimeError("WATCHED_USER_IDS vazio")

intents = discord.Intents.default()
intents.guilds = True
intents.members = True
intents.presences = True  # precisa estar ON no portal
client = discord.Client(intents=intents)

last_status: dict[int, discord.Status] = {}

def status_emoji(status: discord.Status) -> str:
    return {
        discord.Status.online: "🟢",
        discord.Status.idle: "🟡",
        discord.Status.dnd: "🔴",
        discord.Status.offline: "⚫",
    }.get(status, "❔")

async def get_alert_channel():
    ch = client.get_channel(ALERT_CHANNEL_ID)
    if isinstance(ch, (discord.TextChannel, discord.Thread)):
        return ch
    try:
        fetched = await client.fetch_channel(ALERT_CHANNEL_ID)
        if isinstance(fetched, (discord.TextChannel, discord.Thread)):
            return fetched
    except Exception as e:
        print(f"❌ Não consegui fetch_channel({ALERT_CHANNEL_ID}): {e}")
    return None

async def send_alert(text: str):
    ch = await get_alert_channel()
    if not ch:
        print("❌ Canal de alerta não encontrado/sem permissão.")
        return
    try:
        await ch.send(text)
    except Exception as e:
        print(f"❌ Falha ao enviar alerta: {e}")

@client.event
async def on_ready():
    print(f"✅ Bot online como {client.user}")
    print(f"🔎 Guild alvo: {GUILD_ID} | Canal alertas: {ALERT_CHANNEL_ID}")
    print(f"👥 Monitorando IDs: {sorted(WATCHED_USER_IDS)}")

    guild = client.get_guild(GUILD_ID)
    if not guild:
        # Se não aparecer aqui, o bot NÃO está nesse servidor (ou GUILD_ID está errado)
        print("❌ Não encontrei a guild no cache. Verifique se o bot está no servidor e se o GUILD_ID está correto.")
        await send_alert("❌ Não encontrei a guild. Verifique GUILD_ID e se o bot está no servidor.")
        return

    # Tenta puxar membros pra cache (importante em guild grande)
    try:
        await guild.chunk(cache=True)
        print("✅ guild.chunk() OK")
    except Exception as e:
        print(f"⚠️ guild.chunk() falhou: {e}")

    # Resync inicial: anuncia status atual (isso prova se o bot está vendo presences)
    lines = ["🛰️ **Presence Watcher iniciado**", f"Monitorando `{len(WATCHED_USER_IDS)}` usuários:", ""]
    for uid in WATCHED_USER_IDS:
        member = guild.get_member(uid)
        if not member:
            lines.append(f"❔ <@{uid}> (`{uid}`) — **não encontrado na guild**")
            continue

        st = member.status
        last_status[uid] = st
        lines.append(f"{status_emoji(st)} <@{uid}> — `{st}`")

    await send_alert("\n".join(lines))

@client.event
async def on_presence_update(before: discord.Member, after: discord.Member):
    # debug: prova que o evento está chegando
    if after.id in WATCHED_USER_IDS:
        prev = last_status.get(after.id, before.status)
        curr = after.status

        # sempre loga no console
        print(f"📡 presence_update {after} | {prev} -> {curr}")

        if prev == curr:
            return

        last_status[after.id] = curr
        await send_alert(
            f"{status_emoji(curr)} **Status mudou**: <@{after.id}>\n"
            f"`{prev}` → `{curr}`"
        )

client.run(TOKEN)
