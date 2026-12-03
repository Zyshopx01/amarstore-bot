import discord
from discord import app_commands
import os

TOKEN = os.getenv("DISCORD_TOKEN")

# STOK & HARGA - LU BISA UBAH DISINI
STOCK = {
    "DL": {"harga": 3000, "stok": 100},
    "BGL": {"harga": 300000, "stok": 5},
}

intents = discord.Intents.default()
intents.guilds = True
intents.members = True

class MyClient(discord.Client):
    def __init__(self):
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()
        print("Sync 2 command")

client = MyClient()

@client.event
async def on_ready():
    print(f"Bot {client.user} ONLINE 24 JAM!")
    await client.change_presence(activity=discord.Game(name="AMARSTORE | /shop"))

@client.tree.command(name="shop", description="Lihat katalog AMARSTORE")
async def shop(interaction: discord.Interaction):
    embed = discord.Embed(title="🛒 AMARSTORE - ONLINE 24 JAM", color=0x00ff00, description="Toko Growtopia Terpercaya!\nKetik /buy buat beli")
    for item, data in STOCK.items():
        embed.add_field(name=f"📦 {item}", value=f"Harga: Rp {data['harga']:,}\nStok: {data['stok']}", inline=False)
    embed.set_footer(text="AMARSTORE | Fast Respon")
    await interaction.response.send_message(embed=embed)

@client.tree.command(name="buy", description="Beli item AMARSTORE")
@app_commands.describe(item="Pilih item", jumlah="Jumlah beli")
async def buy(interaction: discord.Interaction, item: str, jumlah: int):
    item = item.upper()
    guild = interaction.guild
    buyer = interaction.user

    if item not in STOCK:
        await interaction.response.send_message("❌ Item ga ada! Ketik /shop dulu.", ephemeral=True)
        return
    if jumlah <= 0:
        await interaction.response.send_message("❌ Jumlah harus lebih dari 0!", ephemeral=True)
        return
    if STOCK[item]["stok"] < jumlah:
        await interaction.response.send_message(f"❌ Stok {item} kurang! Sisa: {STOCK[item]['stok']}", ephemeral=True)
        return

    total = STOCK[item]["harga"] * jumlah

    # --- OVERWRITES BARU: OWNER + ADMIN BISA LIAT ---
    overwrites = {
        guild.default_role: discord.PermissionOverwrite(read_messages=False),
        buyer: discord.PermissionOverwrite(read_messages=True, send_messages=True),
        guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True),
        guild.owner: discord.PermissionOverwrite(read_messages=True, send_messages=True),
    }
    # Semua role yang ada izin Administrator juga bisa liat
    for role in guild.roles:
        if role.permissions.administrator:
            overwrites[role] = discord.PermissionOverwrite(read_messages=True, send_messages=True)

    channel = await guild.create_text_channel(f"ticket-{buyer.name}", overwrites=overwrites, reason=f"Order {item} x{jumlah} by {buyer}")

    STOCK[item]["stok"] -= jumlah

    embed = discord.Embed(title="🎫 TICKET ORDER BARU", color=0x00ff00)
    embed.add_field(name="Pembeli", value=buyer.mention, inline=False)
    embed.add_field(name="Item", value=f"{item} x{jumlah}", inline=False)
    embed.add_field(name="Total", value=f"Rp {total:,}", inline=False)
    embed.add_field(name="Pembayaran", value="Silahkan kirim bukti transfer / DANA / QRIS disini.\nAdmin akan segera merespon!", inline=False)
    await channel.send(f"{buyer.mention} {guild.owner.mention} Order baru masuk!", embed=embed)

    await interaction.response.send_message(f"✅ Ticket dibuat! Silahkan ke {channel.mention}", ephemeral=True)

client.run(TOKEN)
