from discord.ext import commands, tasks
from datetime import time, datetime, timedelta
import discord, pytz, re, random, time

from database import *

class Reminders(commands.Cog):
    TZ = pytz.timezone('Europe/London')
    def __init__(self, bot):
        self.bot = bot
        self.database = bot.database
        self.check_reminders.start()

    def decode_time(self, time_str):
        times = {
            "day(s)": 86400,
            "d": 86400,
            "hour(s)": 3600,
            "h": 3600,
            "minute(s)": 60,
            "m": 60,
            "week(s)": 604800,
            "w": 604800,
            "second(s)": 1,
            "s": 1,
        }
        duration = 0

        #allow for multiple time units, e.g. "1 day 2 hours"
        for unit in times:
            pattern = r'(\d+)\s*' + unit + r'\b'
            match = re.search(pattern, time_str)
            if match:
                duration += int(match.group(1)) * times[unit]

        return duration


    @tasks.loop(seconds=30)
    async def check_reminders(self):
        # print("checking reminders")
        reminders_due = get_reminders_due(int(time.time()))
        for reminder in reminders_due:
            user = self.bot.get_user(reminder[1])
            channel = self.bot.get_channel(reminder[2])
            await channel.send(f"reminder for {user.mention}: {reminder[3]}")
            delete_reminder(reminder[0])

    @check_reminders.before_loop
    async def before_check_reminders(self):
        await self.bot.wait_until_ready()

    async def add_dib(self, ctx):
        next_midnight = datetime.now(self.TZ).replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
        print(f"next midnight timestamp: {next_midnight.timestamp()}")

        check = check_dib(ctx.channel.id)
        if len(check) > 0:
            await ctx.send(f"dib already made for <#{ctx.channel.id}> by <@{check[0][1]}>", allowed_mentions=discord.AllowedMentions.none())
        else:
            add_reminder(ctx.author.id, ctx.channel.id, "dib", int(next_midnight.timestamp()))
            await ctx.send("dibbed")

    @commands.command()
    async def dib(self, ctx):
        await self.add_dib(ctx)

    @commands.command()
    async def dibs(self, ctx):
        await self.add_dib(ctx)

    @commands.command()
    async def dibses(self, ctx):
        dibses = get_all_dibs()
        if len(dibses) == 0:
            await ctx.send("no dibs made")
        else:
            responseEmbed = discord.Embed(title=f"dibs", colour=0xfa6601)
            for dib in dibses:
                user = self.bot.get_user(dib[0])
                channel = self.bot.get_channel(dib[1])
                responseEmbed.add_field(name=f"<#{channel.id}>", value=f"dib by {user.mention}", inline=False)
            await ctx.send(embed=responseEmbed)

    # embed.add_field(name=tz_name, value=tz_users_string, inline=False)
    


    @commands.group()
    async def reminder(self, ctx):
        pass

    async def get_reminder(self, ctx, user: discord.User = None):
        if user is None:
            user = ctx.author
            # print("hi")
        user_reminders = get_user_reminders(user.id)
        responseEmbed = discord.Embed(title=f"{user.display_name}'s reminders", colour=0x5555ff)
        if len(user_reminders) == 0:
            await ctx.send(f"{user.display_name} has no reminders")
        else:
            for reminder in user_reminders:
                reminder_time = f"<t:{int(datetime.fromtimestamp(reminder[3]).timestamp())}:R>"
                channel = self.bot.get_channel(reminder[1])
                responseEmbed.add_field(name=f"{reminder[2]} in <#{channel.id}>", value=reminder_time)
            await ctx.send(embed=responseEmbed)

    @reminder.command()
    async def get(self, ctx, user: discord.User = None):
        await self.get_reminder(ctx, user)

    @reminder.command()
    async def list(self, ctx, user: discord.User = None):
        await self.get_reminder(ctx, user)

    @reminder.command()
    async def set(self, ctx, time_str: str, *, reminder_text: str):
        duration = self.decode_time(time_str)
        if duration == 0:
            await ctx.send("Error: invalid time format")
        else:
            reminder_time = int(time.time()) + duration
            add_reminder(ctx.author.id, ctx.channel.id, reminder_text, reminder_time)
            await ctx.send(f"Reminder set for <t:{reminder_time}:R>")

    @reminder.command()
    async def add(self, ctx, time_str: str, *, reminder_text: str):
        # print(f"time_str: {time_str}, reminder_text: {reminder_text}")
        duration = self.decode_time(time_str)
        if duration == 0:
            await ctx.send("Error: invalid time format")
        else:
            reminder_time = int(time.time()) + duration
            add_reminder(ctx.author.id, ctx.channel.id, reminder_text, reminder_time)
            await ctx.send(f"Reminder set for <t:{reminder_time}:R>")

    @commands.command()
    async def remindme(self, ctx, time_str: str, *, reminder_text: str):
        # print(f"time_str: {time_str}, reminder_text: {reminder_text}")
        duration = self.decode_time(time_str)
        if duration == 0:
            await ctx.send("Error: invalid time format")
        else:
            reminder_time = int(time.time()) + duration
            add_reminder(ctx.author.id, ctx.channel.id, reminder_text, reminder_time)
            await ctx.send(f"Reminder set for <t:{reminder_time}:R>")

    

def setup(bot):
    bot.add_cog(Reminders(bot))

# if __name__ == "__main__":
#     print(Reminders.decode_time("1 day 2 hours"))