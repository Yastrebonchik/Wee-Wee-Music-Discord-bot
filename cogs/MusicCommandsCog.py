import asyncio
import discord
import ffmpeg
from discord.ext import commands
from config import yandexClientSettings
from yandex_music import ClientAsync
import os
import asyncio
import shutil
import validators
import eyed3
import yt_dlp

class TrackClass():
    def __init__(self, name, artist = '', album = '', size = 0, length = 0.0, path = '', trackObject = '', trackSource = '', pid = 0):
        self.name = name
        self.artist = artist
        self.album = album
        self.size = size
        self.length = length
        self.path = path
        self.trackObject = trackObject
        self.trackSource = trackSource
        self.PID = pid


class TrackDownloander():
    def __init__(self):
        pass


    async def downloadTrack(self, track, path):
        trackFilename = None
        if (track.trackSource == 'Yandex'):
            trackObject = track.trackObject
            trackFilename = path + '/' + trackObject.title + '.mp3'

            # Эта хуета не грузит треки со слешами / в названии. Пофикси
            # А еще нельзя два раза один и тот же трек добавить в очередь. Нужно подумать а стоит ли...
            await trackObject.download_async(trackFilename)
        return (trackFilename)
    # if (validators.url(request)):
    #     pass


class TrackSearcher():
    async def searchResultList(self, source: str, searchQuery):
        tracksList = []
        if (source == 'Yandex'):
            yandexClient = await ClientAsync(yandexClientSettings['token']).init()
            searchResult = await yandexClient.search(searchQuery, type_= 'track')
            yandexTracksList = searchResult.tracks.results
            for yandexTrack in yandexTracksList:
                title = yandexTrack.title
                artist = ''
                for art in yandexTrack.artists:
                    artist += art.name + '; '
                artist = artist[:-2]
                tracksList.append(TrackClass(title, artist, trackObject = yandexTrack, trackSource=source))
        
        return tracksList


class MusicQueueClass():
    def __init__(self, serverId, serverName = None, textChannel = None, guild = None):
        self.serverId = serverId
        self.serverName = serverName
        self.tmpDirFolder = "download-audio-tmp/" + str(self.serverId)
        self.trackQueue = []
        self.trackRepeat = False
        self.playlistRepeat = False
        self.currentTrackPosition = 0
        self.djMode = False
        self.isNext = False
        self.isPrev = False
        self.textChannel = textChannel
        self.guild = guild
        self.controlMessage = None

        # vc = VoiceClient - объект бота для работы с аудио
        self.vc = None

        # voice - объект, определяющий сам голосовой канал
        self.voice = None

    def __del__(self):
        shutil.rmtree(self.tmpDirFolder)

    async def checkNonActive(self):
        if not (self.isPlaying):
            await asyncio.sleep(1)
        return (self.isPlaying)


    async def play(self):
        vc = self.vc
        if (vc == None):
            vc = await self.voice.channel.connect()
            track = self.trackQueue[0]
            self.currentTrackPosition = 0
            self.vc = vc

        print('Название трека:', track.name, 'Название файла:', track.path)
        vc.play(discord.FFmpegPCMAudio(track.path))
        self.isNext = True
        while True:
            # print("Inside cycle", vc.is_playing(), self.isNext)
            if not (vc.is_playing()):
                # Проверяем закончили ли мы играть, или же просто поставили трек на паузу
                if (vc.is_paused()):
                    await asyncio.sleep(1)
                    continue
                elif (self.isNext):
                    self.currentTrackPosition += 1
                    self.isNext = False
                elif (self.isPrev):
                    if (self.currentTrackPosition > 0):
                        self.currentTrackPosition -= 1
                    self.Prev = False
                else:
                    break
                # else:
                    # self.currentTrackPosition
                    #     for i in range():
                    #     await asyncio.sleep(1)
                    # continue

                if (self.currentTrackPosition >= len(self.trackQueue)):
                    break
                else:
                    track = self.trackQueue[self.currentTrackPosition]
                    self.isNext = True
                    print('Название трека:', track.name, 'Название файла:', track.path)
                    vc.play(discord.FFmpegPCMAudio(track.path))
            else:
                await asyncio.sleep(0.5)
        # Заканчиваем воспроизведение и ливаем с сервера
        await self.vc.disconnect() # Leave the channel
        await self.textChannel.send('Тикаю')
        musicQueueServers.pop(self.serverId)


    async def pause(self):
        vc = self.vc
        vc.pause()
        await self.textChannel.send("Поставил трек на паузу")


    async def resume(self):
        vc = self.vc
        vc.resume()
        await self.textChannel.send("Продолжил исполнение трека")


    async def next(self):
        self.isNext = True
        vc = self.vc
        vc.stop()
        await self.textChannel.send("Включил следующий трек")
    

    async def prev(self):
        self.isPrev = True
        self.isNext = False
        vc = self.vc
        vc.stop()
        await self.textChannel.send("Включил предыдущий трек")
    
    async def stop(self):
        vc = self.vc
        vc.stop()
    

    async def addTrack(self, track):
        # Здесь происходит загрузка трека с помощьб объекта загрузчика, который реализует загрузку
        # из различных источников треков
        trackFilename = await TrackDownloander().downloadTrack(track, self.tmpDirFolder)

        track.path = trackFilename
        self.trackQueue.append(track)

        if (self.vc == None):
            await self.play()


class MusicSourceSelect(discord.ui.Select):
    def __init__(self, searchQuery, defaultTracksCount = 15):
        self.searchQuery = searchQuery
        self.defaultTracksCount = defaultTracksCount
        options=[
            discord.SelectOption(label='Yandex', value='Yandex')
        ]
        super().__init__(placeholder='Выберите источник', min_values=1, max_values=1, custom_id='Music_Source_Select', options=options)

    # Функция для обработки выбора пользователя из выпадающего списка
    async def callback(self, interaction):
        options = []
        trackSearcher = TrackSearcher()
        searchResultList = await trackSearcher.searchResultList(self.values[0], self.searchQuery)
        tracksCount = self.defaultTracksCount if self.defaultTracksCount < len(searchResultList) else len(searchResultList)
        for i in range(tracksCount):
            title = searchResultList[i].name
            artist = searchResultList[i].artist
            options.append(discord.SelectOption(label = title + '. ' + artist + '.', value = i))

        if (len(self.view.children) > 1):
            self.view.remove_item(self.view.children[1])
        self.view.add_item(OpenTrackSelect(options, searchResultList))

        await interaction.response.edit_message(view=self.view)


class OpenTrackSelect(discord.ui.Select):
    def __init__(self, options, searchResultList):
        super().__init__(placeholder='Выберите трек', min_values=1, max_values=1, custom_id='Track_select', options=options)
        self.tracksList = searchResultList

    async def callback(self, interaction):
        self.view.clear_items()
        self.view.newTrack = self.tracksList[int(self.values[0])]
        await interaction.response.edit_message(view=self.view)
        self.view.handled = True

class MusicDropDownMenu(discord.ui.View):
    def __init__(self, searchQuery: str):
        super().__init__(timeout=None)
        self.newTrack = TrackClass('none')
        self.handled = False
        self.add_item(MusicSourceSelect(searchQuery))


# Создаем словарь, содержащий в себе все музыкальные очереди для разных серверов.
# ID сервера : музыкальная очередь сервера
musicQueueServers = {}

class MusicCommandsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def play(self, ctx, *, searchQuery):
        author = ctx.message.author
        voice = author.voice
        guild = ctx.guild
        serverId = ctx.guild.id
        serverName = ctx.guild.name
        textChannel = ctx.channel

        # Проверяем что автор находится в языковом канале, чтобы не делать лишнюю работу.
        if (voice == None):
            await ctx.send('Тебя нет в голосовых каналах боба')
        else:
            # Проверяем, что музыкальная очередь существует, создаем ее и директорию с треками если их нет.
            if serverId not in musicQueueServers:
                musicQueue = MusicQueueClass(serverId, serverName = serverName, textChannel=textChannel, guild=guild)
                musicQueue.voice = voice
                if (os.path.isdir(musicQueue.tmpDirFolder)):
                    shutil.rmtree(musicQueue.tmpDirFolder)
                os.mkdir(musicQueue.tmpDirFolder)
                musicQueueServers[serverId] = musicQueue
            else:
                musicQueue = musicQueueServers[serverId]

            view = MusicDropDownMenu(searchQuery)
            await ctx.send('Выберите источник и трек', view=view)
            
            while (view.handled == False):
                await asyncio.sleep(0.5)
            await musicQueue.addTrack(view.newTrack)


    @commands.command()
    async def pause(self, ctx):
        serverId = ctx.guild.id

        print("Server id: ", serverId)
        if serverId not in musicQueueServers:
            await ctx.send("На данном сервере ничего не воспроизводится, боба")
        else:
            await musicQueueServers[serverId].pause()

    @commands.command()
    async def resume(self, ctx):
        serverId = ctx.guild.id

        print("Server id: ", serverId)
        if serverId not in musicQueueServers:
            await ctx.send("На данном сервере ничего не воспроизводится, боба")
        else:
            await musicQueueServers[serverId].resume()

    @commands.command()
    async def next(self, ctx):
        serverId = ctx.guild.id

        print("Server id: ", serverId)
        if serverId not in musicQueueServers:
            await ctx.send("На данном сервере ничего не воспроизводится, боба")
        else:
            await musicQueueServers[serverId].next()

    @commands.command()
    async def prev(self, ctx):
        serverId = ctx.guild.id

        print("Server id: ", serverId)
        if serverId not in musicQueueServers:
            await ctx.send("На данном сервере ничего не воспроизводится, боба")
        else:
            await musicQueueServers[serverId].prev()


    @commands.command()
    async def leave(self, ctx):
        serverId = ctx.guild.id

        if (ctx.voice_client): # If the bot is in a voice channel
            await musicQueueServers[serverId].stop()
        else: # But if it isn't
            await ctx.send("Я не в голосовом канале боба")

async def setup(bot):
    await bot.add_cog(MusicCommandsCog(bot))