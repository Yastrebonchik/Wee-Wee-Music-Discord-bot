import asyncio
import discord
import random
import ffmpeg
from discord.ext import commands
from config import botSettings
import logging

handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')

audioFolder = 'audio/'
intents = discord.Intents.all()
#intents = discord.Intents.default()
# intents.members = True

bot = commands.Bot(command_prefix = botSettings['prefix'], intents=intents)

@bot.command()
# Создаём функцию и передаём аргумент ctx (контекст вызова).
async def hello(ctx):
    # Объявляем переменную author и записываем туда информацию об авторе.
    author = ctx.message.author
    # Выводим сообщение с упоминанием автора, обращаясь к переменной author.
    await ctx.send(f'Привет, дружок пирожок, {author.mention}!') 

    
@bot.command()
async def roll(ctx, dice: str):
    """Rolls a dice in NdN format."""
    try:
        rolls, limit = map(int, dice.split('d'))
    except Exception:
        await ctx.send('Format has to be in NdN!')
        return

    if (rolls * (len(str(limit)) + 2) > 2000):
        await ctx.send('Дискорд не сможет сожрать столько символов!')
    else:
        result = ', '.join(str(random.randint(1, limit)) for r in range(rolls))
        await ctx.send(result)



@bot.command()
async def абоба(ctx):
    author = ctx.message.author
    voice = author.voice
    if (voice == None):
        await ctx.send('Тебя нет в голосовых каналах боба')
    else:
        vc = await voice.channel.connect()
        print("Перед проигрыванием")
        vc.play(discord.FFmpegPCMAudio(audioFolder + "aboba.mp3"), after=lambda e: print('done', e))
        #input = ffmpeg.input("aboba.mp3")
        # На самом деле костыль, надо сделать так, чтобы после любого аудио он отключался
        await asyncio.sleep(float(ffmpeg.probe(audioFolder + 'aboba.mp3')['format']['duration']) + 1)
        print("После проигрывания")
        await vc.disconnect()


@bot.command()
async def bd(ctx):
    author = ctx.message.author
    voice = author.voice
    if (voice == None):
        await ctx.send('Тебя нет в голосовых каналах боба')
    else:
        vc = await voice.channel.connect()
        print("Перед проигрыванием")
        vc.play(discord.FFmpegPCMAudio(audioFolder + "birthday.mp3"), after=lambda e: print('done', e))
        await asyncio.sleep(float(ffmpeg.probe(audioFolder + 'birthday.mp3')['format']['duration']) + 1)
        await vc.disconnect()
        print("После проигрывания")


@bot.command()
async def димон(ctx):
    author = ctx.message.author
    voice = author.voice
    if (voice == None):
        await ctx.send('Тебя нет в голосовых каналах боба')
    else:
        vc = await voice.channel.connect()
        print("Перед проигрыванием")
        vc.play(discord.FFmpegPCMAudio(audioFolder + "dimon.mp3"), after=lambda e: print('done', e))
        await asyncio.sleep(float(ffmpeg.probe(audioFolder + 'dimon.mp3')['format']['duration']) + 1)
        await vc.disconnect()
        print("После проигрывания")

@bot.command()
async def здарова(ctx):
    author = ctx.message.author
    voice = author.voice
    if (voice == None):
        await ctx.send('Тебя нет в голосовых каналах боба')
    else:
        vc = await voice.channel.connect()
        print("Перед проигрыванием")
        vc.play(discord.FFmpegPCMAudio(audioFolder + "zdarova-bandity.mp3"), after=lambda e: print('done', e))
        await asyncio.sleep(float(ffmpeg.probe(audioFolder + 'zdarova-bandity.mp3')['format']['duration']) + 1)
        await vc.disconnect()
        print("После проигрывания")


@bot.command()
async def испанцы(ctx):
    author = ctx.message.author
    voice = author.voice
    if (voice == None):
        await ctx.send('Тебя нет в голосовых каналах боба')
    else:
        vc = await voice.channel.connect()
        print("Перед проигрыванием")
        vc.play(discord.FFmpegPCMAudio(audioFolder + "ispancy.mp3"), after=lambda e: print('done', e))
        await asyncio.sleep(float(ffmpeg.probe(audioFolder + 'ispancy.mp3')['format']['duration']) + 1)
        await vc.disconnect()
        print("После проигрывания")


@bot.command()
async def помощь(ctx):
    await ctx.send('Список комманд:\nhello - приветстует пирожков\n \
                    fuck - посылает тебя нахуй\nfuckanother - посылает другого пользователя нахуй\n \
                    roll - крутит N раз кубики с лимитом в N, пример: \
                    5d10 выдаст 5 случайных значений с максимальным значением 10\n \
                    пиво - говорит идти ли за пивом\nабоба - сочиняет симфонию')

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user.name}')

# Функция для обработки нажатия кнопки
async def button_callback_a(interaction):
    await interaction.response.send_message('Вы выбрали опцию "blue"', ephemeral=True)
    # print(interaction.message.id)
    # if interaction.message.id == "blue": # Проверяем, что сообщение соответствует нашему интерактивному меню
    # elif interaction.message.id == "yellow":
async def button_callback_b(interaction):
    await interaction.response.send_message('Вы выбрали опцию "yellow"', ephemeral=True)

# Регистрируем обработчики событий для каждой кнопки
button_a = discord.ui.Button(label="Option A", style=discord.ButtonStyle.primary, emoji="🔵", custom_id = "blue")
button_b = discord.ui.Button(label="Option B", style=discord.ButtonStyle.secondary, emoji="🟡", custom_id = "yellow")

button_a.callback = button_callback_a
button_b.callback = button_callback_b

# Сохраняем идентификатор сообщения, чтобы проверить его позже
message_id = None

@bot.command()
async def open_menu(ctx):

    # Создаем компонент меню, содержащий обе кнопки
    menu = discord.ui.View(timeout=None)
    menu.add_item(button_a)
    menu.add_item(button_b)

    global message_id
    view = menu
    message = await ctx.send('Интерактивное меню', view=view)
    print("Here")
    message_id = message.id


async def main():
    discord.utils.setup_logging(handler=handler, level=logging.INFO, root=False)
    async with bot:
        await bot.load_extension("cogs.MusicCommandsCog")
        await bot.start(botSettings['token']) # Обращаемся к словарю botSettings с ключом token, для получения токена

asyncio.run(main())