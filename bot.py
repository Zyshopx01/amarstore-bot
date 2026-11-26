import discord
from discord.ext import commands
import requests
import os

TOKEN = os.getenv("DISCORD_TOKEN")
GROQ_KEY = os.getenv("GROQ_KEY")
LOG_CHANNEL_ID = 1574916435610833028
HARGA_DF = 30

WORLDS = ["U47VA","ABCDE","FGHIJ"] # Isi world asli kamu disini

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

def tanya_ai(pertanyaan, nama_user):
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"}
    data = {
        "model": "llama-3.1-8b-instant",
        "messages": [
            {"role": "system", "content": "Kamu adalah AMAR AI, bot Discord toko Growtopia AMARSTORE milik Amar dari Cirebon. Ramah, gaul, bahasa Indonesia santai, singkat max 3 paragraf. Harga Dirt Farm 5 Letter = 30 WL. Cara beli: ketik /shop."},
            {"role": "user", "content": f"{nama_user} nanya: {pertanyaan}"}
        ],
        "temperature": 0.7,
        "max_tokens": 500
    }
    try:
        res = requests.post(url, headers=headers, json=data, timeout=20)
        return res.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Waduh error AI-nya, coba lagi ya! ({e})"

class BuyView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="🛒 BELI SEKARANG - 30 WL", style=discord.ButtonStyle.green, custom_id="buy_df_btn")
    async def buy_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if len(WORLDS) < 1:
            await interaction.response.send_message("❌ Stok habis! Hubungi Owner.", ephemeral=True)
            return
        world = WORLDS.pop(0)
        try:
            await interaction.user.send(f"**🎉 PEMBELIAN BERHASIL - AMARSTORE**\n\n📦 DIRT FARM 5 LETTER x1\n💰 Harga: {HARGA_DF} WL\n🌍 World kamu: `{world}`\n\n1. Ke world `{world}`\n2. Langsung PUT WORLD LOCK kamu!\nStok tersisa: {len(WORLDS)} world")
            await interaction.response.send_message(f"✅ Berhasil! Cek DM kamu!\nStok tersisa: `{len(WORLDS)}`", ephemeral=True)
            log_channel = bot.get_channel(LOG_CHANNEL_ID)
            if log_channel:
                embed_log = discord.Embed(title="💰 PEMBELIAN BARU - AMARSTORE", color=0xf1c40f)
                embed_log.add_field(name="👤 Pembeli", value=f"{interaction.user.mention}", inline=False)
                embed_log.add_field(name="🌍 World Dikasih", value=f"`{world}`", inline=True)
                embed_log.add_field(name="📦 Sisa Stok", value=f"{len(WORLDS)} world", inline=True)
                await log_channel.send(embed=embed_log)
        except:
            WORLDS.insert(0, world)
            await interaction.response.send_message("❌ DM kamu ketutup! Buka DM dulu, baru klik lagi.", ephemeral=True)

@bot.tree.command(name="shop", description="Buka Toko AMARSTORE")
async def shop(interaction: discord.Interaction):
    embed = discord.Embed(title="🌾 AMARSTORE - DIRT FARM 5 LETTER", description="World 5 Huruf, Udah Ada Dirt + Farm", color=0x2ecc71)
    embed.add_field(name="💰 Harga", value=f"**{HARGA_DF} WL** / world", inline=True)
    embed.add_field(name="📦 Stok", value=f"**{len(WORLDS)}** world", inline=True)
    embed.add_field(name="📝 Cara Beli", value=f"1. Transfer {HARGA_DF} WL ke Owner\n2. Klik tombol dibawah\n3. Cek DM", inline=False)
    await interaction.response.send_message(embed=embed, view=BuyView())

@bot.tree.command(name="stock", description="Cek stok Dirt Farm")
async def stock(interaction: discord.Interaction):
    await interaction.response.send_message(f"📦 Stok tersisa: **{len(WORLDS)}** world", ephemeral=True)

@bot.tree.command(name="depo", description="Owner: Log depo manual")
async def depo(interaction: discord.Interaction, pembeli: discord.Member, jumlah_wl: int, keterangan: str = "Depo WL"):
    log_channel = bot.get_channel(LOG_CHANNEL_ID)
    if log_channel:
        embed = discord.Embed(title="💰 DEPO MASUK", color=0x3498db)
        embed.add_field(name="👤 Dari", value=f"{pembeli.mention}", inline=False)
        embed.add_field(name="💰 Jumlah", value=f"{jumlah_wl} WL", inline=True)
        embed.add_field(name="📝 Keterangan", value=keterangan, inline=True)
        await log_channel.send(embed=embed)
    await interaction.response.send_message(f"✅ Depo {pembeli.mention} {jumlah_wl} WL udah di-log!", ephemeral=True)

@bot.tree.command(name="addstock", description="Owner: Tambah stok world")
async def addstock(interaction: discord.Interaction, world_baru: str):
    WORLDS.append(world_baru.upper())
    await interaction.response.send_message(f"✅ World `{world_baru.upper()}` ditambah! Stok: `{len(WORLDS)}`", ephemeral=True)

@bot.tree.command(name="ai", description="Nanya ke AMAR AI")
async def ai_cmd(interaction: discord.Interaction, pertanyaan: str):
    await interaction.response.defer()
    jawaban = tanya_ai(pertanyaan, interaction.user.display_name)
    await interaction.followup.send(jawaban)

@bot.event
async def on_message(message):
    if message.author.bot:
        return
    if bot.user in message.mentions:
        pertanyaan = message.content.replace(f"<@{bot.user.id}>", "").strip() or "halo"
        async with message.channel.typing():
            jawaban = tanya_ai(pertanyaan, message.author.display_name)
            await message.reply(jawaban)
    await bot.process_commands(message)

@bot.event
async def on_ready():
    print(f"Bot {bot.user} udah jalan!")
    bot.add_view(BuyView())
    try:
        synced = await bot.tree.sync()
        print(f"Sync {len(synced)} commands")
    except Exception as e:
        print(e)

bot.run(TOKEN)
