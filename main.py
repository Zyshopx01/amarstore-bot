import discord
from discord.ext import commands
from flask import Flask
import threading, os

POSTER_URL = "https://i.imgur.com/JcmI3ij.png"
WA_LINK = "https://wa.me/62895365850900"
DISCORD_INVITE = "https://discord.gg/XTuN8mYzz"
TOKEN = os.environ.get("DISCORD_TOKEN")

app = Flask(__name__)

WEBSITE_HTML = f"""
<!DOCTYPE html>
<html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>AMARSTORE - Jual Dirt Farm</title>
<style>
body{{background:#0f0f0f;color:white;font-family:Arial;text-align:center;padding:20px}}
h1{{color:#00ff00}} .poster{{max-width:350px;width:100%;border-radius:15px;border:2px solid #00ff00}}
.card{{background:#1a1a1a;border:1px solid #00ff00;border-radius:15px;padding:20px;margin:15px auto;max-width:350px}}
.price{{color:#00ff00;font-size:24px;font-weight:bold}}
button{{background:#00ff00;color:black;border:none;padding:15px;border-radius:10px;font-size:18px;font-weight:bold;width:100%;margin-top:10px}}
</style></head><body>
<h1>🛒 AMARSTORE</h1><p>ONLINE 24 JAM | Fast Respon | Aman 100%</p>
<img class="poster" src="{POSTER_URL}">
<div class="card"><h2>🌱 DIRT FARM</h2><p class="price">25 WL / Dirt Farm</p><p>Stok: 50 Farm | ✅ Full Dirt | ✅ Siap Farm</p>
<button onclick="window.open('{WA_LINK}')">BELI DIRT FARM</button></div>
<div class="card"><h2>🌱 PAKET 5</h2><p class="price">120 WL / 5 Farm</p><button onclick="window.open('{WA_LINK}')">BELI PAKET 5</button></div>
<div class="card"><h2>🌱 PAKET 10</h2><p class="price">230 WL / 10 Farm + Bonus 1</p><button onclick="window.open('{WA_LINK}')">BELI PAKET 10</button></div>
<p>© 2026 AMARSTORE - By Amar</p></body></html>
"""

@app.route('/')
def home(): return WEBSITE_HTML
def run_web(): app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 10000)))

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready(): print(f"✅ BOT ONLINE: {bot.user}")

@bot.command()
async def store(ctx):
    embed = discord.Embed(title="🛒 AMARSTORE - DIRT FARM", description="🌱 **DIRT FARM - CUMA 25 WL!**\n✅ Full Dirt\n✅ Siap Farm\n✅ Stok 50 Farm Ready", color=0x00ff00)
    embed.set_image(url=POSTER_URL)
    embed.add_field(name="💰 PAKET HEMAT", value="5 Farm = 120 WL\n10 Farm = 230 WL + Bonus 1 Farm", inline=False)
    view = discord.ui.View()
    view.add_item(discord.ui.Button(label="🛒 BELI DIRT FARM", style=discord.ButtonStyle.green, custom_id="beli_dirt"))
    view.add_item(discord.ui.Button(label="💬 CHAT WA", style=discord.ButtonStyle.link, url=WA_LINK))
    await ctx.send(embed=embed, view=view)

@bot.command()
async def panel(ctx): await store(ctx)

if __name__ == "__main__":
    threading.Thread(target=run_web).start()
    bot.run(TOKEN)
