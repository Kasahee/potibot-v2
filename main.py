import discord
import os
import json
import asyncio
from webserver import keep_alive
from discord.ext import commands, tasks # <-- `tasks` debe estar aquí
from discord import app_commands
from dotenv import load_dotenv

load_dotenv()

# --- Configuración del bot y variables de entorno ---
DISCORD_BOT_TOKEN = os.environ.get("DISCORD_BOT_TOKEN")

# Aquí cargaremos el estado del bot (nodos y registros)
# De esta manera, los cogs pueden acceder a ellos
class CustomBot(commands.Bot):
    def __init__(self, intents):
        super().__init__(command_prefix='!', intents=intents)
        self.nodes_registered = self.load_nodes()
        self.registrations = self.load_registrations()
        self.discord_guild_id = os.environ.get("GUILD_ID")
        self.albion_guild_id = os.environ.get("ALBION_GUILD_ID")
        self.member_role_id = os.environ.get("ID_DEL_ROL_MIEMBRO")
        self.ally_id = os.environ.get("ALLY_ID")
        self.ally_role_id = os.environ.get("ID_DEL_ROL_ALIADO")
        self.admin_role_id = os.environ.get("ADMIN_ROLE_ID")
        nodo_roles_env = os.environ.get("NODO_ROLES_ID")
        self.node_roles_id = [int(role_id) for role_id in nodo_roles_env.split(',')] if nodo_roles_env else []

    def load_nodes(self):
        try:
            with open('nodes.json', 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def load_registrations(self):
        try:
            with open('registrations.json', 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def save_data(self):
        with open('nodes.json', 'w') as f:
            json.dump(self.nodes_registered, f, indent=4)
        with open('registrations.json', 'w') as f:
            json.dump(self.registrations, f, indent=4)

    async def on_ready(self):
        print(f'✅ Bot conectado como {self.user}')
        await self.load_cogs()
        self.save_data_loop.start()
        await self.tree.sync()
        print("✅ Comandos sincronizados con éxito.")

    async def load_cogs(self):
        for filename in os.listdir('./cogs'):
            if filename.endswith('.py') and not filename.startswith('__'):
                cog_name = f'cogs.{filename[:-3]}'
                try:
                    await self.load_extension(cog_name)
                    print(f"✅ Cog '{cog_name}' cargado.")
                except Exception as e:
                    print(f"❌ Fallo al cargar el cog '{cog_name}': {e}")
    
    @tasks.loop(minutes=5) # <-- Línea corregida, `tasks` en lugar de `commands.tasks`
    async def save_data_loop(self):
        """Guarda los datos cada 5 minutos."""
        self.save_data()
        print("💾 Datos guardados.")
    
    @app_commands.command(name="sync", description="Sincroniza los comandos del bot manualmente.")
    async def sync(self, interaction: discord.Interaction):
        # Asegúrate de que solo los administradores puedan usar este comando
        admin_role_env = os.environ.get("ADMIN_ROLE_ID")
        if not admin_role_env:
            await interaction.response.send_message("❌ Error de configuración: ADMIN_ROLE_ID no está configurado.", ephemeral=True)
            return
        admin_role_id = int(admin_role_env)
        if admin_role_id not in [role.id for role in interaction.user.roles]:
            await interaction.response.send_message("❌ No tienes permisos para usar este comando.", ephemeral=True)
            return

        # Sincroniza los comandos con el servidor de Discord
        await self.tree.sync()
        await interaction.response.send_message("✅ Comandos sincronizados.", ephemeral=True)

intents = discord.Intents.default()
intents.members = True
intents.guilds = True
intents.message_content = True

bot = CustomBot(intents=intents)

keep_alive()
bot.run(DISCORD_BOT_TOKEN)