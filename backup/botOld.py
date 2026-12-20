import discord
from datetime import datetime
import pytz
from bottoken import token

UTC = pytz.utc
EUROPE_WEST = pytz.timezone('Europe/London')
EUROPE_CENTRAL = pytz.timezone('Europe/Warsaw')
US_EASTERN = pytz.timezone('America/New_York')


class MyClient(discord.Client):
    async def on_ready(self):
        print(f'Logged on as {self.user}!')

    async def on_message(self, message):

        if message.content == "!time":
            # await message.channel.send("test")
            utc_string = datetime.now(UTC).strftime('%X')
            eu_west_string = datetime.now(EUROPE_WEST).strftime('%X')
            eu_central_string = datetime.now(EUROPE_CENTRAL).strftime('%X')
            us_eastern_string = datetime.now(US_EASTERN).strftime('%X')

            embed = discord.Embed(title="Palace Times", colour=0x5555ff)
            embed.add_field(name="🌐 UTC", value=utc_string, inline=False)
            embed.add_field(name="🇪🇺 Western Europe (🇬🇧, 🇵🇹)", value=eu_west_string, inline=False)
            embed.add_field(name="🇪🇺 Central Europe (🇫🇷, 🇵🇱, 🇷🇸, 🇸🇪, 🇮🇹, <:Breizh:1352003838483365951>)", value=eu_central_string, inline=False)
            embed.add_field(name="🇺🇸 USA Eastern (<:newyork:1561391158628843654>, <:ohio:1561391372395618436>)", value=us_eastern_string, inline=False)

            embed.set_thumbnail(url="https://upload.wikimedia.org/wikipedia/commons/3/37/Clock.gif")

            await message.channel.send(embed=embed)


intents = discord.Intents.default()
intents.message_content = True

client = MyClient(intents=intents)
client.run(token)
