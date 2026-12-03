import discord
from discord.ext import commands
import os

TOKEN = os.getenv("TOKEN")

STOCK = {
    "DL": {"harga": 3000, "stok": 100},
    "BGL": {"harga": 300000, "stok": 5},
}

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"Bot {bot.user} ONLINE 24 JAM!")
    try:
        synced = await bot.tree.sync()
        print(f"Sync {len(synced)} command")
    except Exception as e:
        print(e)

@bot.tree.command(name="shop", description="Liat toko Amarstore")
async def shop(interaction: discord.Interaction):
    msg = "**🏪 AMARSTORE - ONLINE 24 JAM**\n\n"
    for nama, data in STOCK.items():
        msg += f"📦 **{nama}**\nHarga: Rp {data['harga']:,}\nStok: {data['stok']}\n\n"
    msg += "Ketik /buy buat beli"
    await interaction.response.send_message(msg)

@bot.tree.command(name="buy", description="Beli DL / BGL")
async def buy(interaction: discord.Interaction, barang: str, jumlah: int = 1):
    barang = barang.upper()
    found = None
    for nama in STOCK:
        if barang in nama:
            found = nama
            break
    if not found:
        await interaction.response.send_message("Barang ga ada! Cek /shop")
        return
    data = STOCK[found]
    total = data['harga'] * jumlah
    guild = interaction.guild
    overwrites = {
        guild.default_role: discord.PermissionOverwrite(read_messages=False),
        interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
    }
    channel = await guild.create_text_channel(f"ticket-{interaction.user.name}", overwrites=overwrites)
    await interaction.response.send_message(f"Ticket dibuat! Cek {channel.mention}")
    await channel.send(f"{interaction.user.mention} Mau beli **{found} x{jumlah}**\nTotal: **Rp {total:,}**\n\n1. Transfer ke Dana: GANTI-NOMOR-LU\n2. Kirim bukti SS di sini\n3. Admin kirim barang di game")

bot.run(TOKEN)
