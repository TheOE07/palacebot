
import discord, re, random, git

from discord.ext import commands, tasks

from userbase import User, Userbase
from database import init_db

from bottoken import token, servers



intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)



@bot.event
async def on_ready():
    print(f'logged in as {bot.user}')

@bot.event
async def on_message(message):
    hiPattern = r'(^| )ha*i+($| |\?|\!)'

    if re.search(hiPattern, message.content.lower(), re.MULTILINE):
        await message.add_reaction(bot.get_emoji(1570556986473455616))
    await bot.process_commands(message)

@bot.command()
async def hi(ctx):
    await ctx.reply("Hi")

@bot.command()
async def bye(ctx):
    await ctx.reply("Bye")

@bot.command()
async def choose(ctx, role : discord.Role):
    member = random.choice(role.members)
    await ctx.send(member.display_name)

@bot.command()
async def restart(ctx):
    isowner = await bot.is_owner(ctx.author)
    if isowner:
        await bot.close()
        print(bot.is_closed())
    else:
        print("not author")

@bot.command()
async def update(ctx):
    isowner = await bot.is_owner(ctx.author)

    if isowner:
        repo = git.Repo(search_parent_directories=True)
        repo.remotes.origin.pull()
        await ctx.send("git pulled")
    else:
        await ctx.send("hell nah")
    

# # SLASH COMMANDS

@bot.slash_command(name="choose", description="choose a random person", guild_ids=servers)
async def choose(ctx: discord.ApplicationContext, role: discord.Role, noping: discord.Option(bool, description="ping the person chosen?") = False):
    member = random.choice(role.members)
    if noping:
        await ctx.respond(f"{member.mention}", allowed_mentions=discord.AllowedMentions.none())
    else:
        await ctx.respond(f"{member.mention}")

userbase = Userbase("data/database.csv")
bot.userbase = userbase

bot.database = init_db()

bot.load_extension("commands.birthday")
bot.load_extension("commands.timezone")
bot.load_extension("commands.reminders")

print("Cogs:", bot.cogs.keys())
print("Commands:", [command.name for command in bot.commands])

bot.run(token)