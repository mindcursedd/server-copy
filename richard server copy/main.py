mytitle = "Richard Server Copy"
from os import system
system("title " + mytitle)

import psutil
from pypresence import Presence
import time
import sys
import discord
import asyncio
import colorama
from colorama import Fore, init, Style
import platform
from serverclone import Clone
from pyfiglet import Figlet  # <-- ASCII için

init(autoreset=True)
client = discord.Client()

# ---------- EKRANI TEMİZLE ----------
os = platform.system()
if os == "Windows":
    system("cls")
else:
    system("clear")
    print(chr(27) + "[2J")

# ---------- ASCII RICHARD ----------
f = Figlet(font="slant")
print(Fore.RED + f.renderText("RICHARD"))
print(Fore.RED + "              Richard Server Copy\n" + Style.RESET_ALL)

# ---------- GİRİŞLER ----------
token = input(f'Token:\n >')
guild_s = input('Aktarılan Sunucu ID:\n >')
guild = input('Aktarım Sağlanan Sunucu ID:\n >')
input_guild_id = guild_s
output_guild_id = guild
token = token

print("\n")

# ---------- BOT OLAYLARI ----------
@client.event
async def on_ready():
    print(f"Olarak giriş yaptı : {client.user}")
    print("Aktarım Başladı...")

    guild_from = client.get_guild(int(input_guild_id))
    guild_to = client.get_guild(int(output_guild_id))

    if not guild_from or not guild_to:
        print(f"{Fore.RED}[ERROR]{Style.RESET_ALL} Sunucular alınamadı, ID'leri kontrol et!")
        await asyncio.sleep(5)
        await client.close()
        return

    await Clone.guild_edit(guild_to, guild_from)
    await asyncio.sleep(1)

    await Clone.roles_delete(guild_to)
    await asyncio.sleep(1)

    await Clone.channels_delete(guild_to)
    await asyncio.sleep(1)

    await Clone.roles_create(guild_to, guild_from)
    await asyncio.sleep(1)

    await Clone.categories_create(guild_to, guild_from)
    await asyncio.sleep(1)

    await Clone.channels_create(guild_to, guild_from)
    await asyncio.sleep(1)

    print(f"""{Fore.GREEN}
          Aktarım Tamamlandı...
    {Style.RESET_ALL}""")

    await asyncio.sleep(5)
    await client.close()

client.run(token, bot=False)
