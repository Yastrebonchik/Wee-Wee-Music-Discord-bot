#import yt_dlp
import os
import asyncio
import pafy
import vlc

async def download_audio(youtubeAudioURL, trackDir):
    print(youtubeAudioURL)
    prevDir = os.getcwd()
    os.chdir(trackDir)
    process = await asyncio.create_subprocess_exec("yt-dlp", "-x", youtubeAudioURL)
    await process.wait()

    arr = os.listdir()
    track_name = arr[0]
    os.chdir(prevDir)

    return(trackDir + "/" + track_name)