import discord
from colorama import Fore, init, Style

def print_add(message):
    print(f'{Fore.GREEN}[+]{Style.RESET_ALL} {message}')

def print_delete(message):
    print(f'{Fore.RED}[-]{Style.RESET_ALL} {message}')

def print_warning(message):
    print(f'{Fore.RED}[WARNING]{Style.RESET_ALL} {message}')

def print_error(message):
    print(f'{Fore.RED}[ERROR]{Style.RESET_ALL} {message}')


# ---------- Güvenli overwrite map'leme ----------
def build_overwrites_safely(guild_to: discord.Guild, source_overwrites: dict) -> dict:
    mapped = {}
    for target, overwrite in source_overwrites.items():
        if target is None:
            continue

        if isinstance(target, discord.Role):
            if target.is_default():
                mapped[guild_to.default_role] = overwrite
            else:
                to_role = discord.utils.get(guild_to.roles, name=target.name)
                if to_role:
                    mapped[to_role] = overwrite

        elif isinstance(target, discord.Member):
            to_member = guild_to.get_member(target.id)
            if to_member:
                mapped[to_member] = overwrite

    return mapped
# ------------------------------------------------


class Clone:
    @staticmethod
    async def roles_delete(guild_to: discord.Guild):
        me = guild_to.me
        for role in guild_to.roles:
            try:
                if role.is_default():
                    continue
                if role.managed:
                    print_error(f"Rol Silinemiyor (managed): {role.name}")
                    continue
                if role >= me.top_role:
                    print_error(f"Rol Silinemiyor (hiyerarşi): {role.name}")
                    continue

                await role.delete(reason="Clone temizliği")
                print_delete(f"Silinen Rol: {role.name}")

            except discord.Forbidden:
                print_error(f"Rol Silinirken Hata: {role.name}")
            except discord.HTTPException:
                print_error(f"Rol Silinemiyor: {role.name}")

    @staticmethod
    async def roles_create(guild_to: discord.Guild, guild_from: discord.Guild):
        roles = [r for r in guild_from.roles if not r.is_default()][::-1]
        for role in roles:
            try:
                # Geçersiz isimleri filtrele
                invalid_chars = ["@", "#", "/", "`"]
                if any(c in role.name for c in invalid_chars) or len(role.name.strip()) == 0:
                    print_error(f"Rol atlandı (geçersiz isim): {role.name}")
                    continue

                await guild_to.create_role(
                    name=role.name,
                    permissions=role.permissions,
                    colour=role.colour,
                    hoist=role.hoist,
                    mentionable=role.mentionable,
                    reason="Clone rol oluşturma"
                )
                print_add(f"Oluşturulan Rol {role.name}")

            except discord.Forbidden:
                print_error(f"Rol Oluştururken İzin Hatası: {role.name}")
            except discord.HTTPException as e:
                print_error(f"Rol Oluşturulamadı: {role.name} ({e})")

    @staticmethod
    async def channels_delete(guild_to: discord.Guild):
        for channel in guild_to.channels:
            try:
                await channel.delete(reason="Clone temizliği")
                print_delete(f"Silinen Kanal: {channel.name}")
            except discord.Forbidden:
                print_error(f"Kanal Silinirken Hata: {channel.name}")
            except discord.HTTPException:
                print_error(f"Kanal Silinemiyor: {channel.name}")

    @staticmethod
    async def categories_create(guild_to: discord.Guild, guild_from: discord.Guild):
        for src_cat in guild_from.categories:
            try:
                overwrites_to = build_overwrites_safely(guild_to, src_cat.overwrites)
                new_cat = await guild_to.create_category(
                    name=src_cat.name,
                    overwrites=overwrites_to,
                    reason="Clone kategori"
                )
                await new_cat.edit(position=src_cat.position)
                print_add(f"Oluşturulan Kategori: {src_cat.name}")
            except discord.Forbidden:
                print_error(f"Kategori oluştururken izin hatası: {src_cat.name}")
            except discord.HTTPException:
                print_error(f"Kategori oluşturulamadı: {src_cat.name}")

    @staticmethod
    async def channels_create(guild_to: discord.Guild, guild_from: discord.Guild):
        # --- METİN KANALLARI ---
        for src_ch in guild_from.text_channels:
            try:
                target_category = None
                if src_ch.category:
                    target_category = discord.utils.get(guild_to.categories, name=src_ch.category.name)

                overwrites_to = build_overwrites_safely(guild_to, src_ch.overwrites)

                try:
                    new_ch = await guild_to.create_text_channel(
                        name=src_ch.name,
                        overwrites=overwrites_to,
                        position=src_ch.position,
                        topic=src_ch.topic,
                        slowmode_delay=src_ch.slowmode_delay,
                        nsfw=src_ch.nsfw,
                        reason="Clone text"
                    )
                except Exception:
                    new_ch = await guild_to.create_text_channel(
                        name=src_ch.name,
                        overwrites=overwrites_to,
                        position=src_ch.position,
                        reason="Clone text (fallback)"
                    )

                if target_category is not None:
                    await new_ch.edit(category=target_category)

                print_add(f"Oluşturulan Metin Kanalı: {src_ch.name}")

            except discord.Forbidden:
                print_error(f"Metin Kanalı Oluşturulurken Hata: {src_ch.name}")
            except discord.HTTPException:
                print_error(f"Metin Kanalı Oluşturulamıyor: {src_ch.name}")
            except Exception:
                print_error(f"Metin Kanalı Oluşturulurken Hata (genel): {src_ch.name}")

        # --- SES KANALLARI ---
        for src_vc in guild_from.voice_channels:
            try:
                target_category = None
                if src_vc.category:
                    target_category = discord.utils.get(guild_to.categories, name=src_vc.category.name)

                overwrites_to = build_overwrites_safely(guild_to, src_vc.overwrites)

                try:
                    new_vc = await guild_to.create_voice_channel(
                        name=src_vc.name,
                        overwrites=overwrites_to,
                        position=src_vc.position,
                        bitrate=src_vc.bitrate,
                        user_limit=src_vc.user_limit,
                        reason="Clone voice"
                    )
                except Exception:
                    new_vc = await guild_to.create_voice_channel(
                        name=src_vc.name,
                        overwrites=overwrites_to,
                        position=src_vc.position,
                        reason="Clone voice (fallback)"
                    )

                if target_category is not None:
                    await new_vc.edit(category=target_category)

                print_add(f"Oluşturulan Ses Kanalı: {src_vc.name}")

            except discord.Forbidden:
                print_error(f"Ses Kanalı Oluşturulurken Hata: {src_vc.name}")
            except discord.HTTPException:
                print_error(f"Ses Kanalı Oluşturulamıyor: {src_vc.name}")
            except Exception:
                print_error(f"Ses Kanalı Oluşturulurken Hata (genel): {src_vc.name}")

    @staticmethod
    async def emojis_delete(guild_to: discord.Guild):
        for emoji in guild_to.emojis:
            try:
                await emoji.delete(reason="Clone temizliği")
                print_delete(f"Silinen Emoji: {emoji.name}")
            except discord.Forbidden:
                print_error(f"Emoji Silinirken Hata {emoji.name}")
            except discord.HTTPException:
                print_error(f"Emoji Silinemiyor {emoji.name}")

    @staticmethod
    async def emojis_create(guild_to: discord.Guild, guild_from: discord.Guild):
        for emoji in guild_from.emojis:
            try:
                emoji_image = await emoji.url.read()
                await guild_to.create_custom_emoji(
                    name=emoji.name,
                    image=emoji_image,
                    reason="Clone emoji"
                )
                print_add(f"Oluşturulan Emoji {emoji.name}")
            except discord.Forbidden:
                print_error(f"Emoji Oluştururken Hata {emoji.name}")
            except discord.HTTPException:
                print_error(f"Emoji Oluşturulamadı {emoji.name}")

    @staticmethod
    async def guild_edit(guild_to: discord.Guild, guild_from: discord.Guild):
        try:
            if guild_from is None:
                print_error("Kaynak sunucu bulunamadı! ID yanlış olabilir veya bot o sunucuda değil.")
                return

            icon_image = None
            if guild_from.icon:
                try:
                    icon_image = await guild_from.icon.read()
                except Exception:
                    print_error(f"Simge okunamıyor: {guild_from.name}")

            await guild_to.edit(
                name=guild_from.name,
                description=guild_from.description,
                icon=icon_image
            )
            print_add(f"Sunucu bilgileri kopyalandı: {guild_from.name}")

        except discord.Forbidden:
            print_error(f"Sunucu düzenleme izni yok: {guild_to.name}")
        except discord.HTTPException as e:
            print_error(f"Sunucu düzenlenemedi ({guild_to.name}): {e}")
