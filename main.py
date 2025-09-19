import os
import asyncio
import discord
import aiohttp
from bs4 import BeautifulSoup
import random

TOKEN = os.getenv("DISCORD_TOKEN")
CHANNEL_ID = int(os.getenv("CHANNEL_ID"))

intents = discord.Intents.default()
client = discord.Client(intents=intents)

URL = "https://www.very.co.uk/toys/pokemon/e/b/5132,5615.end"

async def fetch_page(session):
    async with session.get(URL) as response:
        return await response.text()

async def check_stock():
    await client.wait_until_ready()
    channel = client.get_channel(CHANNEL_ID)
    seen_products = {}

    async with aiohttp.ClientSession() as session:
        while not client.is_closed():
            try:
                html = await fetch_page(session)
                soup = BeautifulSoup(html, "html.parser")
                products = soup.select("li.productListProduct")

                for product in products:
                    name_tag = product.select_one("span.productTitleDescription")
                    link_tag = product.select_one("a")
                    add_to_basket = product.select_one("button.add-to-basket")

                    if name_tag and link_tag:
                        name = name_tag.text.strip()
                        link = link_tag["href"]
                        in_stock = bool(add_to_basket)

                        previous_state = seen_products.get(name)
                        seen_products[name] = in_stock

                        if previous_state is not None and previous_state != in_stock:
                            embed = discord.Embed(
                                title=name,
                                description="✅ **In Stock!**" if in_stock else "❌ **Out of Stock**",
                                color=discord.Color.green() if in_stock else discord.Color.red(),
                                url=f"https://www.very.co.uk{link}"
                            )
                            if in_stock:
                                embed.add_field(name="Add to Basket", value=f"[Click Here](https://www.very.co.uk{link})", inline=False)
                            await channel.send(embed=embed)

                await asyncio.sleep(random.uniform(5, 8))

            except Exception as e:
                print(f"Error: {e}")
                await asyncio.sleep(10)

@client.event
async def on_ready():
    print(f"Logged in as {client.user}")
    client.loop.create_task(check_stock())

client.run(TOKEN)
