import discord
from discord.ext import commands
import json
from discord import app_commands

client = commands.Bot(command_prefix='!' , intents=discord.Intents.all())

tree = client.tree 

async def get_data() -> dict:
    with open('./data.json', 'r') as f:
        data = json.load(f)
    return data


async def get_data_and_init(guild: discord.Guild , specific=True) -> dict:
    data = await get_data()
    guild_id_str = str(guild.id)
    if guild_id_str not in data:
        data[guild_id_str] = []
        with open('./data.json', 'w') as f:
            json.dump(data, f, indent=4)
    return data.get(guild_id_str, 0) if specific else data






@client.event
async def on_ready():
    synced = await tree.sync() 
    print(f"Bot Logged in As {client.user}\nAnd Loadded {len(synced)} command(s)")


@tree.command(name='list_roles' , description='show roles that can access generate_webhook command')
async def _list_roles(interaction : discord.Interaction):
    data = await get_data_and_init(interaction.guild , True)
    if len(data) != 0:
        msg = ", ".join([f'<@&{x}>' for x in data])    
        await interaction.response.send_message(msg , ephemeral=True)
    else:
        await interaction.response.send_message("no roles Found." , ephemeral=True)




@tree.command(name = 'add_role' , description='add role to access generate webhook command')
async def _add_role(interaction : discord.Interaction , role : discord.Role):
    if interaction.guild :
        if interaction.user.guild_permissions.administrator:
            data = await get_data_and_init(interaction.guild , False)
            if role.id in data.get(str(interaction.guild.id)):
                return await interaction.response.send_message("the role is already added" , ephemeral=True)
            else:
                data.get(str(interaction.guild.id)).append(role.id)
                with open('./data.json' , 'w') as f:
                    json.dump(data , f , indent=4)
                await interaction.response.send_message("the role is added successfully" , ephemeral=True)
        else:
            await interaction.response.send_message("Sorry, you don't have permission to use this command it's only for adminstrator permission" , ephemeral=True)
    else:
        await interaction.response.send_message('webhook bot can only used in server' , ephemeral=True)


@tree.command(name = 'remove_role' , description='remove role to prevent access generate webhook command')
async def _remove_role(interaction : discord.Interaction , role : discord.Role):
    if interaction.guild :
        if interaction.user.guild_permissions.administrator :
            data = await get_data_and_init(interaction.guild , False)
            if role.id in data.get(str(interaction.guild.id)):
                data.get(str(interaction.guild.id)).remove(role.id)
                with open('./data.json' , 'w') as f:
                    json.dump(data , f , indent=4)
                return await interaction.response.send_message("the role remove successfully" , ephemeral=True)
            else:
                await interaction.response.send_message("the role is not exists in guild access roles." , ephemeral=True)
        else:
            await interaction.response.send_message("Sorry, you don't have permission to use this command it's only for adminstrator permission" , ephemeral=True)
    else:
        await interaction.response.send_message('webhook bot can only used in server' , ephemeral=True)


@tree.command(name='generate_webhook', description="Generate a webhook and return its URL")
@app_commands.describe(name="Name of the webhook")
async def _generate_webhook(interaction: discord.Interaction, name: str):
    if not interaction.guild:
        return await interaction.response.send_message('Webhook bot can only be used in a server', ephemeral=True)
    data = await get_data_and_init(interaction.guild)
    is_admin = interaction.user.guild_permissions.administrator
    has_allowed_role = any(role.id in data for role in interaction.user.roles)
    if (not is_admin and not has_allowed_role) :
        await interaction.response.send_message("You don't have permission to use this command", ephemeral=True)
    else:
        for webhook in await interaction.guild.webhooks():
            if webhook.name == name:
                return await interaction.response.send_message(f"The webhook already exists:\n{webhook.url}", ephemeral=True)
        webhook = await interaction.channel.create_webhook(name=name)
        await interaction.response.send_message(f"Webhook created:\n{webhook.url}", ephemeral=True)         

client.run("TOKEN")
