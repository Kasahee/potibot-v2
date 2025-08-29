import discord
from discord.ext import commands
from discord import app_commands
import aiohttp
import re
import asyncio
import os

admin_role_env = os.environ.get("ADMIN_ROLE_ID")
ADMIN_ROLE_ID = int(admin_role_env) if admin_role_env else 0

def is_admin_role(interaction: discord.Interaction) -> bool:
    if interaction.guild is None:
        return False
    return any(role.id == ADMIN_ROLE_ID for role in interaction.user.roles)

async def remove_role_after_delay(member: discord.Member, role: discord.Role, delay_seconds: int):
    await asyncio.sleep(delay_seconds)
    if member and role:
        try:
            await member.remove_roles(role)
            print(f"Rol '{role.name}' removido de {member.display_name} después de {delay_seconds} segundos.")
        except discord.Forbidden:
            print(f"No se pudo remover el rol '{role.name}' de {member.display_name}.")
        except Exception as e:
            print(f"Error al remover el rol: {e}")

class GuildManagement(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.albion_guild_id = self.bot.albion_guild_id
        self.ally_id = self.bot.ally_id
    
    async def fetch_player_data(self, session, url, player_name, discord_id):
        try:
            async with session.get(url) as response:
                data = await response.json()
                return (player_name, discord_id, data)
        except Exception:
            return (player_name, discord_id, None)

    @app_commands.command(name="check_guild_members", description="Verifica si los miembros registrados siguen en el gremio.")
    @app_commands.check(is_admin_role)
    async def check_guild_members_slash(self, interaction: discord.Interaction):
        await interaction.response.defer(thinking=True)
        guild_members_embed = discord.Embed(
            title="✅ Miembros de gremio verificados",
            description="Estos miembros registrados están actualmente en tu gremio.",
            color=discord.Color.green()
        )
        leaving_members_embed = discord.Embed(
            title="❌ Miembros que ya no están en el gremio",
            description="Estos usuarios están registrados pero ya no pertenecen a tu gremio.",
            color=discord.Color.red()
        )
        found_in_guild = []
        leaving_guild = []

        async with aiohttp.ClientSession() as session:
            tasks = []
            for player_name, player_info in self.bot.registrations.items():
                if player_info.get("guild_id") == self.bot.albion_guild_id:
                    url = f"https://gameinfo.albiononline.com/api/gameinfo/players/{player_info['albion_id']}"
                    tasks.append(self.fetch_player_data(session, url, player_name, player_info['discord_id']))

            if not tasks:
                await interaction.followup.send("No hay miembros de gremio registrados para verificar.", ephemeral=True)
                return

            player_data_results = await asyncio.gather(*tasks)

        for player_name, discord_id, data in player_data_results:
            if data and data.get("GuildId") == self.bot.albion_guild_id:
                found_in_guild.append((player_name, discord_id))
            else:
                leaving_guild.append((player_name, discord_id))

        if found_in_guild:
            found_list = "\n".join([f"**{name}** (<@{discord_id}>)" for name, discord_id in found_in_guild])
            guild_members_embed.add_field(name="Jugadores encontrados", value=found_list, inline=False)
            await interaction.followup.send(embed=guild_members_embed)
        
        if leaving_guild:
            leaving_list = "\n".join([f"**{name}** (<@{discord_id}>)" for name, discord_id in leaving_guild])
            leaving_members_embed.add_field(name="Jugadores que abandonaron el gremio", value=leaving_list, inline=False)
            await interaction.followup.send(embed=leaving_members_embed)

        if not found_in_guild and not leaving_guild:
            await interaction.followup.send("No se encontraron jugadores registrados en la base de datos del gremio.")

    @app_commands.command(name="check_ally_members", description="Verifica si los miembros registrados siguen en la alianza.")
    @app_commands.check(is_admin_role)
    async def check_ally_members_slash(self, interaction: discord.Interaction):
        await interaction.response.defer(thinking=True)
        ally_members_embed = discord.Embed(
            title="✅ Miembros de alianza verificados",
            description="Estos miembros registrados están actualmente en tu alianza.",
            color=discord.Color.blue()
        )
        leaving_members_embed = discord.Embed(
            title="❌ Miembros que ya no están en la alianza",
            description="Estos usuarios están registrados pero ya no pertenecen a tu alianza.",
            color=discord.Color.red()
        )
        found_in_ally = []
        leaving_ally = []

        async with aiohttp.ClientSession() as session:
            tasks = []
            for player_name, player_info in self.bot.registrations.items():
                if player_info.get("ally_id") == self.bot.ally_id:
                    url = f"https://gameinfo.albiononline.com/api/gameinfo/players/{player_info['albion_id']}"
                    tasks.append(self.fetch_player_data(session, url, player_name, player_info['discord_id']))

            if not tasks:
                await interaction.followup.send("No hay miembros de la alianza registrados para verificar.", ephemeral=True)
                return

            player_data_results = await asyncio.gather(*tasks)

        for player_name, discord_id, data in player_data_results:
            if data and data.get("AllianceId") == self.bot.ally_id:
                found_in_ally.append((player_name, discord_id))
            else:
                leaving_ally.append((player_name, discord_id))
                
        if found_in_ally:
            found_list = "\n".join([f"**{name}** (<@{discord_id}>)" for name, discord_id in found_in_ally])
            ally_members_embed.add_field(name="Jugadores encontrados", value=found_list, inline=False)
            await interaction.followup.send(embed=ally_members_embed)
        
        if leaving_ally:
            leaving_list = "\n".join([f"**{name}** (<@{discord_id}>)" for name, discord_id in leaving_ally])
            leaving_members_embed.add_field(name="Jugadores que abandonaron la alianza", value=leaving_list, inline=False)
            await interaction.followup.send(embed=leaving_members_embed)

        if not found_in_ally and not leaving_ally:
            await interaction.followup.send("No se encontraron jugadores registrados en la base de datos de la alianza.")

    @app_commands.command(name="kick_guild_members", description="Expulsa a múltiples miembros del gremio de un solo comando.")
    @app_commands.check(is_admin_role)
    async def kick_guild_members_slash(self, interaction: discord.Interaction, jugadores: str, razon: str = "Expulsión masiva"):
        await interaction.response.defer(thinking=True)
        player_names = re.split(r'[,;\s]+', jugadores)
        kicked_count = 0
        failed_kicks = []
        
        async with aiohttp.ClientSession() as session:
            tasks = [self.get_player_id(session, player_name) for player_name in player_names]
            player_ids = await asyncio.gather(*tasks)

        for name, player_id in zip(player_names, player_ids):
            if not player_id:
                failed_kicks.append(f"**{name}** (Jugador no encontrado en la API)")
                continue

            discord_id = self.find_discord_id_by_albion_id(player_id)
            if not discord_id:
                failed_kicks.append(f"**{name}** (No se encontró ID de Discord)")
                continue
                
            member = interaction.guild.get_member(int(discord_id))
            if not member:
                failed_kicks.append(f"**{name}** (No se encontró el miembro en Discord)")
                continue

            try:
                await member.kick(reason=razon)
                kicked_count += 1
            except discord.Forbidden:
                failed_kicks.append(f"**{name}** (Sin permisos de expulsión)")
            except Exception as e:
                failed_kicks.append(f"**{name}** (Error inesperado: {e})")
        
        embed = discord.Embed(
            title="👥 Resumen de expulsiones masivas",
            color=discord.Color.orange()
        )
        
        if kicked_count > 0:
            embed.add_field(name="✅ Expulsados con éxito", value=f"Se expulsó a {kicked_count} miembro(s).", inline=False)
        
        if failed_kicks:
            failed_list = "\n".join(failed_kicks)
            embed.add_field(name="❌ No se pudo expulsar", value=f"No se pudo expulsar a los siguientes miembros:\n{failed_list}", inline=False)
        
        if not kicked_count and not failed_kicks:
            await interaction.followup.send("❌ No se pudo realizar ninguna expulsión.", ephemeral=True)
        else:
            await interaction.followup.send(embed=embed)
    
    def find_discord_id_by_albion_id(self, albion_id):
        for data in self.bot.registrations.values():
            if data.get("albion_id") == albion_id:
                return data.get("discord_id")
        return None
    
    async def get_player_id(self, session, player_name):
        try:
            url = f"https://gameinfo.albiononline.com/api/gameinfo/search?q={player_name}"
            async with session.get(url) as response:
                data = await response.json()
                players = data.get("players", [])
                if players:
                    return players[0].get("Id")
                return None
        except Exception:
            return None

async def setup(bot: commands.Bot):
    await bot.add_cog(GuildManagement(bot))