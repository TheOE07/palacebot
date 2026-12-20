# This example requires the 'message_content' intent.

#imports
import discord
from datetime import datetime
import pytz
from bottoken import token
import csv

#initialise timezones for basic !time command
UTC = pytz.utc
EUROPE_WEST = pytz.timezone('Europe/London')
EUROPE_CENTRAL = pytz.timezone('Europe/Warsaw')
US_EASTERN = pytz.timezone('America/New_York')

#link to timezone database
timezone_database = "timezones.csv"

#read timezone database
def import_timezones(file):
    timezones={}
    with open(file, "r") as f:
        data=csv.reader(f)
        for row in data:
            timezones[row[0]] = row[1]

    return timezones

def set_time_zone(user, timezone):
    timezonesDict[str(user)] = timezone

#rewtire timezone database, run after modifying
def save_timezone_dict(file):
    with open(file, "w", newline='') as f:
        writer = csv.writer(f, delimiter=",")
        for user in timezonesDict:
            writer.writerow([user, timezonesDict[user]])

class MyClient(discord.Client):
    async def on_ready(self):
        print(f'Logged on as {self.user}!')


    async def on_message(self, message):

        if message.content[:5] == "!time":

            command = message.content.split()
            print(command) # for testing

            if len(command) == 1: # if command is just !time

                # create time strings
                utc_string = datetime.now(UTC).strftime('%X')
                eu_west_string = datetime.now(EUROPE_WEST).strftime('%X')
                eu_central_string = datetime.now(EUROPE_CENTRAL).strftime('%X')
                us_eastern_string = datetime.now(US_EASTERN).strftime('%X')

                # create and send time embed 
                embed = discord.Embed(title="Palace Times", colour=0x5555ff)
                embed.add_field(name="🌐 UTC", value=utc_string, inline=False)
                embed.add_field(name="🇪🇺 Western Europe (🇬🇧, 🇵🇹)", value=eu_west_string, inline=False)
                embed.add_field(name="🇪🇺 Central Europe (🇫🇷, 🇵🇱, 🇷🇸, 🇸🇪, 🇮🇹, <:Breizh:1352003838483365951>)", value=eu_central_string, inline=False)
                embed.add_field(name="🇺🇸 USA Eastern (<:newyork:1561391158628843654>, <:ohio:1561391372395618436>)", value=us_eastern_string, inline=False)

                embed.set_thumbnail(url="https://upload.wikimedia.org/wikipedia/commons/3/37/Clock.gif")

                await message.channel.send(embed=embed)

            # set command
            elif command[1] == "set":
                if len(command) < 4: # syntax error check 1
                    await message.channel.send("Error: not enough arguments (expects `!time set @user [time zone]`)")
                else:
                    if command[2][:2] == "<@" and len(message.mentions) == 1: #syntax error check 2
                        try:
                            #if valid timezone, add to database
                            user_time_zone = pytz.timezone(command[3])
                            set_time_zone(message.mentions[0].id, command[3])
                            save_timezone_dict(timezone_database)

                            #create and send response embed
                            embed = discord.Embed(title="Updated time zone", colour=0x55ff55)
                            embed.add_field(name="Updated user", value=message.mentions[0].display_name)
                            embed.add_field(name="New time zone", value=command[3])
                            embed.add_field(name="Current time for user", value=datetime.now(user_time_zone).strftime('%X'))
                            embed.set_thumbnail(url=message.mentions[0].display_avatar.url)
                            
                            await message.channel.send(embed=embed)

                        except pytz.exceptions.UnknownTimeZoneError: # syntax error check 3
                            await message.channel.send("Error: invalid timezone, see [here](https://en.wikipedia.org/wiki/List_of_tz_database_time_zones) for the full list")
                        
                    else:
                        await message.channel.send("Error: valid user not detected")

            # get specific user's time
            elif command[1][:2] == "<@" and len(message.mentions) == 1:
                print(message.mentions[0].id)
                if str(message.mentions[0].id) in timezonesDict: # error handling 1
                    #create timezone string 
                    user_time_zone = pytz.timezone(timezonesDict[str(message.mentions[0].id)])
                    tz_string = datetime.now(user_time_zone).strftime('%X')

                    #create and send embed
                    embed = discord.Embed(title="Current time for " + message.mentions[0].display_name)
                    embed.add_field(name="Time", value=tz_string)
                    embed.add_field(name="Time zone", value=timezonesDict[str(message.mentions[0].id)])
                    embed.set_thumbnail(url=message.mentions[0].display_avatar.url)

                    await message.channel.send(embed=embed)

                    
                else:
                    await message.channel.send("Error: no time zone saved for user. Set one with `!time set @user [time zone]`.")

            #list command
            elif command[1] == "list":
                #{"allowed_mentions": {"parse": []}}
                
                description = ""
                for user in timezonesDict:
                    description += f"<@{user}> - {timezonesDict[user]} - {datetime.now(pytz.timezone(timezonesDict[user])).strftime('%X')}\n"

                #create embed
                embed = discord.Embed(title="Saved time zones", description=description)
                await message.channel.send(embed=embed, allowed_mentions=None)



timezonesDict = import_timezones(timezone_database)

print(timezonesDict)


#run bot
intents = discord.Intents.default()
intents.message_content = True

client = MyClient(intents=intents)
client.run(token)
