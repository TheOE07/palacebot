from discord.ext import commands, tasks
from datetime import time, datetime
import discord, pytz, re, random, time

from userbase import User, Userbase

class Birthday(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.userbase = bot.userbase

        
    @commands.group()
    async def birthday(self, ctx):
        pass
        #add a help type thing here

    @birthday.command()
    async def set(self, ctx, member: discord.Member, date:str):
        try:
            #if valid date, add to database

            test_date=datetime.strptime(date, '%d/%m/%Y')

            user = self.userbase.get_user(member.id)
            if user == -1:
                new_user = User(member.id)
                self.userbase.add_user(new_user)
            user.set_birthday(date)

            self.userbase.save_users()

            #create and send confirmation

            embed = discord.Embed(title="Updated birthday", colour=0x55ff55)
            embed.add_field(name="Updated user", value=member.display_name)
            embed.add_field(name="Birthday", value=date)
            embed.add_field(name="Days until birthday", value=user.time_until_birthday())
            embed.set_thumbnail(url=member.display_avatar.url)

            await ctx.send(embed=embed)

        except ValueError:
            await ctx.send("Error: invalid date format, expected `dd/mm/yyyy`")

    @set.error
    async def bday_set_error(self, ctx, error):
        if isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("Error: not enough arguments (expects `!birthday set @user dd/mm/yyyy`)")

        elif isinstance(error, commands.MemberNotFound):
            await ctx.send("Error: couldn't find that user.")

        elif isinstance(error, commands.TooManyArguments):
            await ctx.send("Error: too many arguments.")

        else:
            raise error

    @birthday.command()
    async def get(self, ctx, member:discord.Member):
        print(member.id)
        user = self.userbase.get_user(member.id)
        if user != -1: # error handling 1
            #create birthday string 
            user_birthday = user.get_birthday()
            if user_birthday == -1:
                await ctx.send("Error: no birthday saved for user. Set one with `!birthday set @user dd/mm/yyyy`.")
            else:
                #create and send embed
                embed = discord.Embed(title="Birthday - " + member.display_name, colour=0xff55ff)
                embed.add_field(name="Date", value=user_birthday)
                embed.add_field(name="Days until birthday", value=str(user.time_until_birthday()))
                embed.set_thumbnail(url=member.display_avatar.url)

                await ctx.send(embed=embed)

        else:
            await ctx.send("Error: no birthday saved for user. Set one with `!birthday set @user dd/mm/yyyy`.")

    @birthday.command()
    async def list(self, ctx):
        #sort users by time until birthday
        users = self.userbase.get_all_users()
        users_sorted = sorted(users, key=lambda x: x.time_until_birthday())

        embed = discord.Embed(title="Upcoming Birthdays", colour=0xff77ff)
        
        for user in users_sorted:
            if user.get_birthday() != -1:  
                embed.add_field(name=f"{user.get_birthday_fancy()} (days until: {user.time_until_birthday()})", value=f"<@{user.get_id()}>", inline=False)
        
        #make next birthday person the picture
        found = False
        x=0
        while not found:
            current_user = users_sorted[x]
            if current_user.get_birthday() == -1:
                x += 1
            else:
                found = True

        try:
            embed.set_thumbnail(url=self.bot.get_user(users_sorted[x].get_id()).display_avatar.url)
        except AttributeError:
            print("user profile pic not found")
        await ctx.send(embed=embed, allowed_mentions=None)


def setup(bot):
    bot.add_cog(Birthday(bot))