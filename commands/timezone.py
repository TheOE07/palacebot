from discord.ext import commands, tasks
from datetime import time, datetime
import discord, pytz, re, random, time

from userbase import User, Userbase

UTC = pytz.utc
EUROPE_WEST = pytz.timezone('Europe/London')
EUROPE_CENTRAL = pytz.timezone('Europe/Warsaw')
US_EASTERN = pytz.timezone('America/New_York')


class Time(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.userbase = bot.userbase

    
    @commands.group(invoke_without_command=True)
    async def time(self, ctx):
        utc_string = datetime.now(UTC).strftime('%X')
        eu_west_string = datetime.now(EUROPE_WEST).strftime('%X')
        eu_central_string = datetime.now(EUROPE_CENTRAL).strftime('%X')
        us_eastern_string = datetime.now(US_EASTERN).strftime('%X')

        # create and send time embed 
        embed = discord.Embed(title="Palace Times", colour=0x5555ff)
        embed.add_field(name="🌐 UTC", value=utc_string, inline=False)
        embed.add_field(name="🇪🇺 Western Europe (🇬🇧, 🏴󠁧󠁢󠁳󠁣󠁴󠁿, <:essex:1580630216173293719>, <:lancashire:1580630247978700990>, 🇵🇹)", value=eu_west_string, inline=False)
        embed.add_field(name="🇪🇺 Central Europe (🇫🇷, 🇵🇱, 🇷🇸, 🇸🇪, 🇮🇹, <:Breizh:1352003838483365951>)", value=eu_central_string, inline=False)
        embed.add_field(name="🇺🇸 USA Eastern (<:newyork:1561391158628843654>, <:ohio:1561391372395618436>)", value=us_eastern_string, inline=False)

        embed.set_thumbnail(url="https://upload.wikimedia.org/wikipedia/commons/3/37/Clock.gif")

        await ctx.send(embed=embed)

    @time.command()
    async def set(self, ctx, member: discord.Member, tz:str):
        try:
            #if valid timezone, add to database
            user_time_zone = pytz.timezone(tz)
            user = self.userbase.get_user(member.id)

            if user == -1:
                new_user = User(id=member.id, timezone=tz)
                self.userbase.add_user(new_user)
            else:
                user.set_timezone(tz)
                self.userbase.save_users()

            #create and send response embed
            embed = discord.Embed(title="Updated time zone", colour=0x55ff55)
            embed.add_field(name="Updated user", value=member.display_name)
            embed.add_field(name="New time zone", value=tz)
            embed.add_field(name="Current time for user", value=datetime.now(user_time_zone).strftime('%X'))
            embed.set_thumbnail(url=member.display_avatar.url)
            
            await ctx.send(embed=embed)

        except pytz.exceptions.UnknownTimeZoneError: # syntax error check 3
            await ctx.send("Error: invalid timezone, see [here](https://en.wikipedia.org/wiki/List_of_tz_database_time_zones) for the full list")

    @set.error
    async def bday_set_error(self, ctx, error):
        if isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("Error: not enough arguments (expects `!time set @user [time zone]`)")

        elif isinstance(error, commands.MemberNotFound):
            await ctx.send("Error: couldn't find that user.")

        elif isinstance(error, commands.TooManyArguments):
            await ctx.send("Error: too many arguments.")

        else:
            raise error

    @time.command()
    async def get(self, ctx, member:discord.Member):
        print(member.id)
        user = self.userbase.get_user(member.id)
        if user != -1: # error handling 1
            #create timezone string 
            user_time_zone = user.get_timezone()
            if user_time_zone == -1:
                await ctx.send("Error: no time zone saved for user. Set one with `!time set @user [time zone]`.")
            else:
                tz_string = datetime.now(user_time_zone).strftime('%X')

                #create and send embed
                embed = discord.Embed(title="Current time for " + member.display_name)
                embed.add_field(name="Time", value=tz_string)
                embed.add_field(name="Time zone", value=str(user_time_zone))
                embed.set_thumbnail(url=member.display_avatar.url)

                await ctx.send(embed=embed)
        else:
            await ctx.send("Error: no time zone saved for user. Set one with `!time set @user [time zone]`.")

    @time.command()
    async def list(self, ctx):

        timezones = self.userbase.get_all_timezones()

        #create embed
        embed = discord.Embed(title="Saved time zones")

        for tz in timezones:
            tz_users = self.userbase.get_users_by_timezone(tz)
            tz_name = f"{str(tz)} ({len(tz_users)}) - {datetime.now(tz).strftime('%X')}"  
            tz_users_string = ""
            for u in tz_users:
                tz_users_string += f"<@{u.get_id()}>, "
            tz_users_string = tz_users_string[:-2]

            embed.add_field(name=tz_name, value=tz_users_string, inline=False)

        await ctx.send(embed=embed, allowed_mentions=None)


def setup(bot):
    bot.add_cog(Time(bot))