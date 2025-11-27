# -*- coding: utf-8 -*-
"""
Pro Bot Plus V5 Hyper Ultimate
All-in-one: LINE Bot + AI Chat + Voice + Mini Games + Dynamic API
"""

import time, traceback, pytz, random, io, os, requests
from datetime import datetime
from linepy import LINE, OEPoll
#import openai
from gtts import gTTS
from pydub import AudioSegment
import speech_recognition as sr

# ==============================
# CONFIGURASI BOT
# ==============================
EMAIL = "botline417@gmail.com"
PASSWORD = "Zulkifli123@"
CREATOR = ["uda27f9652f3c38dcf10df478d20499e6"]
ADMIN = CREATOR

OPENAI_API_KEY = "da0f06fe69ab9c63b6985df39793769a"
OPENWEATHER_API_KEY = "da0f06fe69ab9c63b6985df39793769a"

# ==============================
# INIT BOT
# ==============================
cl = LINE(EMAIL, PASSWORD, appName="DESKTOPWIN\t9.2.0\tWindows\t10.0")
oepoll = OEPoll(cl)
clProfile = cl.getProfile()
clMID = clProfile.mid

# ==============================
# GLOBALS
# ==============================
quotes = [
    "Jangan menyerah, sukses mungkin dekat!",
    "Kegagalan adalah guru terbaik.",
    "Kesabaran adalah kunci semua pintu.",
    "Hidup itu seperti coding, kadang error, kadang berhasil."
]

keywords = {"ganteng":"😎 Mantap bro!","cantik":"💖 Cantik banget!","hai":"👋 Halo!","bot":"Hehe, iya aku bot 😆"}
sad_keywords = ["sedih","nangis","galau","kecewa"]
sticker_keywords = {"lol":(1,113),"haha":(1,18),"cry":(1,17)}
meme_urls = [
    "https://i.imgur.com/1M7A3Fv.jpg",
    "https://i.imgur.com/xQ6zZr9.jpg",
    "https://i.imgur.com/7y8Hh5w.jpg"
]
jokes = [
    "Kenapa programmer suka kopi? Karena tanpa kopi error terus 😆",
    "Kenapa robot gak bisa main bola? Karena kakinya logam 🦾",
    "Apa kata bit sama byte? Kita pasangan sempurna 💾"
]

games = {}  # Mini games multiplayer per grup
memory = {}  # Memory percakapan multi-turn

# ==============================
# UTILITY FUNCTIONS
# ==============================
def sendText(to,text):
    if to and text:
        cl.sendMessage(to,text)

def sendSticker(to,pkg,stk):
    cl.sendMessage(to,None,contentMetadata={"STKPKGID":str(pkg),"STKID":str(stk),"STKVER":"100"},contentType=7)

def sendImage(to,url):
    cl.sendImage(to,url)

def getTime():
    tz = pytz.timezone("Asia/Jakarta")
    return datetime.now(tz).strftime("%H:%M:%S")

def broadcast(text):
    groups = cl.getGroupIdsJoined()
    for gid in groups:
        sendText(gid,f"[BROADCAST]\n{text}")

def fetchWeather(city="Jakarta"):
    try:
        r = requests.get(f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_API_KEY}&units=metric")
        data = r.json()
        desc = data['weather'][0]['description']
        temp = data['main']['temp']
        return f"Cuaca di {city}: {desc}, {temp}°C"
    except:
        return "Gagal mengambil data cuaca 😅"

# ==============================
# AI CHAT MULTI-TURN
# ==============================
openai.api_key = OPENAI_API_KEY

def aiChat(user_id,text):
    try:
        conversation = memory.get(user_id,[])
        conversation.append({"role":"user","content":text})
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=conversation,
            max_tokens=300
        )
        reply = response['choices'][0]['message']['content'].strip()
        conversation.append({"role":"assistant","content":reply})
        memory[user_id] = conversation[-30:]  # simpan 30 percakapan terakhir
        return reply
    except Exception as e:
        print("Error AI Chat:",e)
        return "Maaf, aku tidak bisa menjawab sekarang 😅"

# ==============================
# TEXT-TO-SPEECH
# ==============================
def textToSpeech(to,text,lang="id"):
    try:
        tts = gTTS(text=text, lang=lang)
        audio_fp = io.BytesIO()
        tts.write_to_fp(audio_fp)
        audio_fp.seek(0)
        audio_segment = AudioSegment.from_file(audio_fp, format="mp3")
        tmp_file = "/tmp/temp_voice.mp3"
        audio_segment.export(tmp_file, format="mp3")
        cl.sendAudio(to,tmp_file)
    except Exception as e:
        print("Error TTS:",e)
        sendText(to,"Maaf, TTS gagal 😅")

# ==============================
# SPEECH-TO-TEXT
# ==============================
def speechToText(file_path):
    r = sr.Recognizer()
    with sr.AudioFile(file_path) as source:
        audio = r.record(source)
    try:
        return r.recognize_google(audio, language="id-ID")
    except:
        return None

# ==============================
# MINI GAMES
# ==============================
def startGame(to,game_type):
    if to not in games:
        games[to] = {"type":game_type,"players":[],"state":{}}
    sendText(to,f"Mini game {game_type} dimulai! Siap-siap bermain 🎮")

# ==============================
# COMMAND HANDLER
# ==============================
def commandHandler(to,text,sender):
    cmd = text.lower()
    if cmd == "help":
        sendText(to,"Command help: help, info, time, say..., quote, hi, broadcast..., joke, meme, voice..., audio..., game..., cuaca..., semua bisa ditanyakan ke bot!")
    elif cmd == "info":
        sendText(to,f"Bot LINE Pro V5 Hyper Ultimate\nCreator:{CREATOR[0]}\nMID:{clMID}")
    elif cmd == "time":
        sendText(to,f"Waktu sekarang: {getTime()}")
    elif cmd.startswith("say "):
        sendText(to,text[4:])
    elif cmd == "quote":
        sendText(to,random.choice(quotes))
    elif cmd == "hi":
        sendText(to,"Halo! 👋")
        sendSticker(to,1,1)
    elif cmd.startswith("broadcast "):
        if sender in CREATOR or sender in ADMIN:
            broadcast(text[10:])
            sendText(to,"✅ Broadcast selesai.")
        else:
            sendText(to,"❌ Kamu tidak punya izin broadcast.")
    elif cmd == "joke":
        sendText(to,random.choice(jokes))
    elif "meme" in cmd:
        sendImage(to,random.choice(meme_urls))
    elif cmd.startswith("voice "):
        textToSpeech(to,text[6:])
    elif cmd.startswith("audio "):
        file_path = text[6:]
        speech_text = speechToText(file_path)
        if speech_text:
            reply = aiChat(sender,speech_text)
            sendText(to,reply)
        else:
            sendText(to,"Maaf, aku tidak bisa mengenali suara 😅")
    elif cmd.startswith("game "):
        startGame(to,text[5:])
    elif cmd.startswith("cuaca "):
        city = text[6:]
        sendText(to,fetchWeather(city))
    else:
        reply = aiChat(sender,text)
        sendText(to,reply)

# ==============================
# EVENT HANDLER
# ==============================
def eventHandler(op):
    try:
        if op.type == 26:
            msg = getattr(op,"message",None)
            if not msg: return
            sender = getattr(msg,"_from",None)
            to = getattr(msg,"to",None)
            text = getattr(msg,"text","")
            commandHandler(to,text,sender)

            # Keyword, sad keyword, sticker, meme auto response
            for key,resp in keywords.items():
                if key in text.lower():
                    sendText(to,resp)
                    break
            for sad in sad_keywords:
                if sad in text.lower():
                    sendText(to,random.choice(quotes))
                    break
            for key,(pkg,stk) in sticker_keywords.items():
                if key in text.lower():
                    sendSticker(to,pkg,stk)
                    break
            if "meme" in text.lower():
                sendImage(to,random.choice(meme_urls))

        elif op.type == 17:
            group = cl.getGroup(op.param1)
            sendText(op.param1,f"Halo semuanya! Aku Pro Bot Plus V5 Hyper Ultimate.\nJumlah member: {len(group.members)}")

    except Exception as e:
        print("Error di eventHandler:",e)
        traceback.print_exc()

# ==============================
# POLLING LOOP
# ==============================
print("_BOTS 🔰==> Pro Bot Plus V5 Hyper Ultimate berjalan...")
while True:
    try:
        ops = oepoll.singleTrace(count=50) or []
        for op in ops:
            eventHandler(op)
            if hasattr(op,"revision"):
                oepoll.setRevision(op.revision)
    except Exception as e:
        print("Error polling:",e)
        traceback.print_exc()
        time.sleep(1)