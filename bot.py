"""
Simple Telegram VC Music Bot (single file)
Libraries pehli run par khud install hoti hain.
Run:      python bot.py
"""

# ===================== CONFIG: sirf ye 4 bharo =====================
API_ID = 32185221           # Apna API ID dalein
API_HASH = "da15b7e593c026a62ef52746e24fa76f"
PHONE = "+18302505892"    # assistant account, country code ke saath
BOT_TOKEN = "9141868308:AAFzqIyYE94n7L9bIgBrngQlVVe-BSflTms"             # @BotFather se
# /admin kaun chala sakta hai: apni Telegram user ID. 0 = sirf assistant account.
OWNER_ID = 7692008537
BRAND = "𝗫ɪʀᴜꜱ | 𝗠𝗿 𝗦ʜᴀꜱʜɪ"
POSTER_BRAND = "Xirus | Mr Shashi"   # poster image ke liye simple text   # poster image ke liye simple text
# ===================================================================

# Premium emoji IDs (premium_emojis.json se chune hue)
IDS = {
    "🎵": 6091127317881428561,
    "🎶": 4958562566688211974,
    "🎧": 5411371652921435502,
    "🎤": 4956441587283395517,
    "📀": 5462956611033117422,
    "💿": 4981177188704323426,
    "🔊": 6283080899672156443,
    "⏸": 4956442665320186933,
    "▶️": 4956583802240500602,
    "⏩": 6136514547990666308,
    "🚀": 6129639980387015660,
    "⏹": 6273801171857580534,
    "🛑": 6120597291817506586,
    "⛔": 6053385309947695467,
    "🔄": 4956371914323920049,
    "♻️": 4979099747382986307,
    "🎲": 6149697357400250661,
    "🪄": 5787400390488105934,
    "📋": 5926764846518376076,
    "👇": 6075586403922613321,
    "✨": 4956436416142771580,
    "🌟": 4956745198521549627,
    "⭐": 6129421254882500490,
    "💫": 4956259055468282692,
    "💎": 4956269706987177066,
    "⏱": 6332151145842086690,
    "⏰": 6334676084100960782,
    "⌛": 5386367538735104399,
    "👤": 5902335789798265487,
    "👑": 4958725487682650920,
    "😎": 6131893910504480009,
    "⚡": 6129695952400820630,
    "🔥": 4956701046257746974,
    "🔎": 5893382531037794941,
    "🔍": 4958587679361991667,
    "✅": 4958610528588008305,
    "✔️": 4956721670690702265,
    "☑️": 6332192128420025521,
    "❌": 4956612582816351459,
    "🚫": 4956337889593000947,
    "⚠️": 4956611513369494230,
    "➕": 4956507094124594921,
    "⚙️": 6122716050724230012,
    "🛠": 5462921117423384478,
    "🤖": 6129873536413605540,
}
SLOTS = {"music": ["🎵", "🎶", "🎧", "🎤", "📀", "💿", "🔊"],
         "pause": ["⏸"],
         "resume": ["▶️"],
         "skip": ["⏩", "🚀"],
         "stop": ["⏹", "🛑", "⛔"],
         "loop": ["🔄", "♻️"],
         "shuffle": ["🎲", "🪄"],
         "queue": ["📋", "👇"],
         "star": ["✨", "🌟", "⭐", "💫", "💎"],
         "time": ["⏱", "⏰", "⌛"],
         "user": ["👤", "👑", "😎"],
         "brand": ["⚡", "🔥", "💎", "👑", "🚀"],
         "search": ["🔎", "🔍"],
         "ok": ["✅", "✔️", "☑️"],
         "bad": ["❌", "🚫", "⚠️"],
         "add": ["➕"],
         "admin": ["⚙️", "🛠", "🤖"]}

import asyncio
import io
import json
import random
import urllib.request
import importlib.util
import os
import queue as queue_lib
import re
import shutil
import signal
import site
import subprocess
import sys
import threading
from pathlib import Path

# ---------- Pehli baar libraries khud install (chhote /tmp wali hosting ke liye) ----------
missing = [pkg for mod, pkg in [
    ("telethon", "telethon"), ("pytgcalls", "py-tgcalls"),
    ("yt_dlp", "yt-dlp[default]"), ("deno", "deno"),
    ("static_ffmpeg", "static-ffmpeg"), ("PIL", "pillow"), ("flask", "flask"),
] if not importlib.util.find_spec(mod)]
if missing:
    if os.environ.get("BOT_INSTALLED"):
        raise SystemExit(f"Install nahi hua: {missing}")
    tmp = Path(__file__).resolve().parent / "tmp"
    tmp.mkdir(exist_ok=True)
    user_flag = [] if sys.prefix != sys.base_prefix else ["--user"]
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", "--no-cache-dir", *user_flag, *missing],
        env={**os.environ, "TMPDIR": str(tmp)})
    shutil.rmtree(tmp, ignore_errors=True)
    os.environ["BOT_INSTALLED"] = "1"
    os.execv(sys.executable, [sys.executable, *sys.argv])
os.environ["PATH"] += os.pathsep + os.path.join(site.USER_BASE, "bin")   # deno

from telethon import Button, TelegramClient, errors, events
from telethon.errors import UserAlreadyParticipantError, UserNotParticipantError
from telethon.tl.functions.messages import (ExportChatInviteRequest,
                                            ImportChatInviteRequest)
from telethon.tl.functions.bots import SetBotCommandsRequest
from telethon.tl.types import BotCommand, BotCommandScopeDefault
from telethon.tl.types import DocumentAttributeAudio, DocumentAttributeVideo
from pytgcalls import PyTgCalls, exceptions
from pytgcalls import filters as call_filters
from pytgcalls.types import (AudioQuality, ChatUpdate, GroupCallConfig,
                             MediaStream, StreamEnded, VideoQuality)
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from telethon.tl.types import MessageEntityBold, MessageEntityCustomEmoji
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"               # login session yahin save hota hai
DOWNLOADS = BASE / "downloads"
COOKIES = BASE / "cookies.txt"     # YouTube cookies yahan rakho
MAX_DURATION = 60 * 60             # seconds
MAX_QUEUE = 20

bot = user = calls = None
BOT_USERNAME = ""
queues: dict[int, list] = {}       # chat_id -> [track, ...], [0] = abhi chal raha
locks: dict[int, asyncio.Lock] = {}
download_slots = asyncio.Semaphore(2)     # chhoti VPS: ek saath 2 se zyada fetch nahi
joined_chats: set[int] = set()
loops: set[int] = set()
stops: dict[int, int] = {}      # /stop ke baad purani loading cancel
updaters: dict[int, asyncio.Task] = {}
paused: set[int] = set()


background: set[asyncio.Task] = set()


def spawn(coro):
    task = asyncio.create_task(coro)
    background.add(task)

    def done(t):
        background.discard(t)
        if not t.cancelled() and t.exception():
            print("Background error:", repr(t.exception()))

    task.add_done_callback(done)
    return task


def lock(chat_id):
    return locks.setdefault(chat_id, asyncio.Lock())


DRM_MARKERS = ("drm", "widevine", "protected content")


def _is_drm(err: Exception) -> bool:
    return any(m in str(err).lower() for m in DRM_MARKERS)


def fetch(query: str, video: bool, stream: bool = False) -> dict:
    """YouTube se search + download. Low-RAM/CPU hosting (jaise 400MB waali
    chhoti VPS) ke liye bilkul HALKA: ek time pe sirf EK attempt chalti hai
    (parallel threads nahi — wo RAM/CPU spike karke crash karwate the).
    Format string wide rakhi hai taaki 'Requested format is not available'
    na aaye; agar phir bhi aaye to agla client try hota hai."""
    opts = {
        "quiet": True, "no_warnings": True, "noplaylist": True,
        "format": ("bv*[height<=480]+ba/b[height<=480]/b" if video
                   else "ba[abr<=130]/ba/bestaudio/b"),  # wide fallback chain
        "outtmpl": str(DOWNLOADS / ("%(id)s_v.%(ext)s" if video else "%(id)s_a.%(ext)s")),
        "concurrent_fragment_downloads": 2,      # RAM/CPU kam use ho
        "http_chunk_size": 4 * 1024 * 1024,      # chhota buffer = kam memory
        "continuedl": False, "cachedir": False, "retries": 2, "socket_timeout": 12,
    }
    if not query.startswith(("http://", "https://")):
        query = f"ytsearch1:{query}"

    # Sirf 2-3 attempts, ek-ek karke (parallel nahi), taaki VPS crash na ho.
    clients = lambda *c: {"extractor_args": {"youtube": {"player_client": list(c)}}}
    attempts = [{"cookiefile": str(COOKIES)}] if COOKIES.exists() else []
    attempts += [{}, clients("android_vr"), clients("web_safari"), clients("tv")]

    last_error = None
    drm_hits = 0
    for n, extra in enumerate(attempts, 1):
        try:
            return extract(query, video, {**opts, **extra}, stream and not video)
        except Exception as e:
            if _is_drm(e):
                drm_hits += 1
            else:
                print(f"Fetch attempt {n}/{len(attempts)} fail:", e)
            last_error = e

    if drm_hits == len(attempts):
        raise ValueError("Ye content DRM-protected hai, isse play nahi kiya ja sakta. Koi aur gaana try karo.")
    raise last_error or DownloadError("Kisi bhi tareeke se stream nahi mil paya.")


def extract(query: str, video: bool, opts: dict, stream: bool = False) -> dict:
    with YoutubeDL(opts) as ydl:
        info = ydl.extract_info(query, download=False)
        if "entries" in info:
            if not info["entries"]:
                raise ValueError("Kuch nahi mila.")
            info = info["entries"][0]
        if info.get("is_live") or (info.get("duration") or 0) > MAX_DURATION:
            raise ValueError("Live ya 60 minute se lamba gaana allowed nahi.")
        info = ydl.process_ie_result(info, download=not stream)
        # stream=True: download nahi, seedha link se turant play
        path = info.get("url") if stream else info["requested_downloads"][0]["filepath"]
        if not path:
            raise DownloadError("Stream link nahi mila")
    return {"title": info.get("title", "Unknown"), "path": path, "video": video,
            "id": info["id"], "remote": stream, "headers": info.get("http_headers"),
            "duration": int(info.get("duration") or 0),
            "thumb": f"https://i.ytimg.com/vi/{info['id']}/hqdefault.jpg"}


async def start_stream(chat_id, track):
    """Pehle direct link se (fast). Link fail ho to download karke bajao."""
    def media():
        return MediaStream(
            track["path"],
            audio_parameters=AudioQuality.HIGH,
            video_parameters=VideoQuality.SD_480p,
            video_flags=(MediaStream.Flags.AUTO_DETECT if track["video"]
                         else MediaStream.Flags.IGNORE),
            headers=track.get("headers") if track.get("remote") else None,
        )

    intentional_leaves.discard(chat_id)
    config = GroupCallConfig(auto_start=False)
    try:
        await calls.play(chat_id, media(), config=config)
    except exceptions.NoActiveGroupCall:
        raise
    except Exception as ex:
        if not track.get("remote"):
            raise
        print("Direct stream fail, download kar raha hoon:", ex)
        fresh = await asyncio.to_thread(
            fetch, f"https://www.youtube.com/watch?v={track['id']}", track["video"])
        track.update(fresh)
        await calls.play(chat_id, media(), config=config)


def cleanup(tracks):
    """Jo file kisi queue mein nahi, use delete karo (disk bachane ke liye)."""
    used = {t["path"] for q in queues.values() for t in q}
    for t in tracks:
        if not t.get("remote") and t["path"] not in used:
            Path(t["path"]).unlink(missing_ok=True)


theme = {slot: options[0] for slot, options in SLOTS.items()}
premium_on = True


def em(slot):
    return theme[slot]


# ---------- "𝗫ɪʀᴜꜱ" style font: A-Z -> bold sans capital, a-z -> small caps ----------
_BOLD_UPPER = {chr(65 + i): chr(0x1D5D4 + i) for i in range(26)}          # A-Z -> 𝗔-𝗭
_SMALL_CAPS = dict(zip("abcdefghijklmnopqrstuvwxyz",
                       "ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀꜱᴛᴜᴠᴡxʏᴢ"))                      # a-z -> small caps
_BOLD_DIGIT = {str(i): chr(0x1D7EC + i) for i in range(10)}               # 0-9 -> 𝟬-𝟵


def stylize(text: str) -> str:
    """Plain text ko BRAND jaisi font mein convert karta hai: capitals bold
    sans-serif, lowercase small-caps, digits bold. Emoji/symbols/spaces/
    non-latin (Hindi, etc.) jyoon ke tyoon rehte hain."""
    return "".join(_BOLD_UPPER.get(c) or _SMALL_CAPS.get(c) or _BOLD_DIGIT.get(c) or c
                   for c in text)


def premium_entities(text):
    """Text ke har chune hue emoji ko premium emoji banata hai."""
    if not premium_on:
        return []
    pattern = "|".join(map(re.escape, sorted(IDS, key=len, reverse=True)))
    units = lambda part: len(part.encode("utf-16-le")) // 2
    return [MessageEntityCustomEmoji(units(text[:m.start()]), units(m[0]), IDS[m[0]])
            for m in re.finditer(pattern, text)]


class Premium:
    """Bot ka har message/caption/edit isse guzarta hai."""
    @staticmethod
    def parse(text):
        first = len(text.split("\n")[0].encode("utf-16-le")) // 2
        return text, [MessageEntityBold(0, first)] + premium_entities(text)

    @staticmethod
    def unparse(text, entities):
        return text


def save_theme():
    (DATA / "theme.json").write_text(json.dumps({"theme": theme, "premium": premium_on}))


def load_theme():
    global premium_on
    try:
        saved = json.loads((DATA / "theme.json").read_text())
        theme.update({k: v for k, v in saved["theme"].items() if v in SLOTS.get(k, [])})
        premium_on = saved["premium"]
    except (OSError, ValueError, KeyError):
        pass


def button(slot, label, data, style):
    emoji = em(slot)
    icon = IDS[emoji] if premium_on else None
    label = stylize(label)
    text = label if icon else f"{emoji} {label}"
    return Button.inline(text, data.encode(), style=style, icon=icon)


def buttons():
    return [
        [button("pause", "Pause", "c:pause", "primary"),
         button("resume", "Resume", "c:resume", "success")],
        [button("skip", "Skip", "c:skip", "primary"),
         button("stop", "Stop", "c:stop", "danger")],
        [button("loop", "Loop", "c:loop", "success"),
         button("shuffle", "Shuffle", "c:shuffle", "primary")],
        [button("star", "Replay to Queue", "c:replay", "success")],
    ]


def admin_panel():
    preview = " ".join(theme.values())
    text = (f"{em('admin')} {stylize('Admin Panel')}\n\n{preview}\n\n"
            f"{stylize('Premium')}: {em('ok') if premium_on else em('bad')}\n{em('brand')} {BRAND}")
    return text, [
        [button("shuffle", "Shuffle Emojis", "a:shuffle", "success")],
        [button("add", "Test Premium", "a:test", "primary")],
        [button("star", "Premium On/Off", "a:premium", "primary"),
         button("bad", "Reset", "a:reset", "danger")],
    ]


async def on_admin_button(event):
    global premium_on
    if not is_bot_admin(event.sender_id):
        return await event.answer(stylize("Sirf owner."), alert=True)
    action = event.data.decode()[2:]
    if action == "test":
        sent = await event.respond(f"{em('brand')} {stylize('Premium test')} {em('music')}")
        ok = any(isinstance(x, MessageEntityCustomEmoji) for x in sent.entities or [])
        return await event.answer(stylize(
            "Premium emoji chal rahe hain." if ok else
            "Telegram ne premium emoji hata diye. Jis account se BotFather mein bot "
            "banaya, us par Premium hona chahiye."), alert=True)
    if action == "premium":
        premium_on = not premium_on
    else:
        theme.update({k: random.choice(v) if action == "shuffle" else v[0]
                      for k, v in SLOTS.items()})
    save_theme()
    await event.answer(stylize("Done"))
    text, keys = admin_panel()
    await event.edit(text, buttons=keys)


def clock(seconds):
    return f"{int(seconds) // 60}:{int(seconds) % 60:02d}"


def card_text(track, heading, chat_id=None):
    heading = stylize(heading)
    if chat_id in loops:
        heading = f"{heading} {em('loop')}{stylize('(Loop)')}"
    return (f"{em('music')} {heading}\n\n{track['title'][:80]}\n\n"
            f"{em('time')} {stylize('Duration:')} {clock(track['duration'])}\n"
            f"{em('user')} {stylize('Requested by:')} {track.get('by') or '-'}\n\n"
            f"{em('brand')} {BRAND}")


PINK = (255, 20, 147)
PINK_LIGHT = (255, 155, 220)
CYAN = (80, 220, 255)

# Poster canvas: thumbnail-only layout, with a soft cinematic background.
CARD_W, CARD_H, POSTER_H = 640, 320, 520


def make_base(track):
    """Clean thumbnail-only poster with cinematic ambient background."""
    raw = urllib.request.urlopen(track["thumb"], timeout=8).read()
    source = Image.open(io.BytesIO(raw)).convert("RGB")

    # Crop to 16:9 without stretching the original thumbnail.
    sw, sh = source.size
    ratio = 16 / 9
    if sw / max(sh, 1) > ratio:
        nw = int(sh * ratio)
        left = (sw - nw) // 2
        art = source.crop((left, 0, left + nw, sh))
    else:
        nh = int(sw / ratio)
        top = max(0, (sh - nh) // 2)
        art = source.crop((0, top, sw, top + nh))

    # Blurred artwork background + dark cinematic overlay.
    bg = art.resize((CARD_W, POSTER_H), Image.Resampling.LANCZOS)
    bg = bg.filter(ImageFilter.GaussianBlur(34))
    bg = Image.blend(bg, Image.new("RGB", bg.size, (5, 5, 12)), 0.70)

    # Subtle pink/cyan ambient light.
    light = Image.new("RGBA", (CARD_W, POSTER_H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(light)
    ld.ellipse((-180, 70, 260, 500), fill=(255, 20, 147, 48))
    ld.ellipse((390, -120, 820, 300), fill=(55, 160, 255, 35))
    light = light.filter(ImageFilter.GaussianBlur(70))
    img = Image.alpha_composite(bg.convert("RGBA"), light)

    # Glass panel behind the thumbnail and its two text lines.
    panel = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle(
        (24, 28, CARD_W - 24, 474), radius=28,
        fill=(4, 4, 10, 135), outline=(255, 255, 255, 22), width=1
    )
    img = Image.alpha_composite(img, panel)

    cover_w, cover_h = 560, 315
    cover = art.resize((cover_w, cover_h), Image.Resampling.LANCZOS)
    cover = cover.filter(ImageFilter.UnsharpMask(radius=1.2, percent=115, threshold=3))
    mask = Image.new("L", (cover_w, cover_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, cover_w - 1, cover_h - 1), radius=18, fill=255
    )
    x0, y0 = (CARD_W - cover_w) // 2, 42

    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        (x0 - 5, y0 + 7, x0 + cover_w + 5, y0 + cover_h + 13),
        radius=23, fill=(0, 0, 0, 190)
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    img = Image.alpha_composite(img, shadow)
    img.paste(cover.convert("RGBA"), (x0, y0), mask)
    ImageDraw.Draw(img).rounded_rectangle(
        (x0, y0, x0 + cover_w, y0 + cover_h), radius=18,
        outline=(255, 255, 255, 70), width=2
    )

    # Reference-style title and creator line under the thumbnail.
    draw = ImageDraw.Draw(img)
    title_font = ImageFont.load_default(25)
    brand_font = ImageFont.load_default(17)
    title = str(track.get("title", "Now Playing"))
    if len(title) > 48:
        title = title[:45].rstrip() + "..."
    draw.text((CARD_W // 2, 395), title, font=title_font,
              fill=(250, 247, 252), anchor="mm", stroke_width=0)
    draw.text((CARD_W // 2, 435), POSTER_BRAND, font=brand_font,
              fill=(220, 195, 220), anchor="mm")

    # Neon pink outer frame.
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle(
        (7, 7, CARD_W - 8, POSTER_H - 8), radius=27,
        outline=PINK + (255,), width=5
    )
    glow = glow.filter(ImageFilter.GaussianBlur(10))
    img = Image.alpha_composite(img, glow)
    ImageDraw.Draw(img).rounded_rectangle(
        (7, 7, CARD_W - 8, POSTER_H - 8), radius=27,
        outline=PINK_LIGHT + (245,), width=2
    )
    return img.convert("RGB")


def make_thumb(track, elapsed=0):
    """Reference-style thumbnail poster with title, creator and progress."""
    if "base" not in track:
        track["base"] = make_base(track)
    img = track["base"].copy()
    draw = ImageDraw.Draw(img)
    total = max(track.get("duration", 0), 1)
    ratio = min(max(elapsed / total, 0), 1)
    left, right, y = 105, 535, 486
    draw.rounded_rectangle((left, y, right, y + 3), radius=2,
                           fill=(210, 190, 210))
    if ratio > 0:
        draw.rounded_rectangle(
            (left, y, left + max(2, int((right - left) * ratio)), y + 3),
            radius=2, fill=PINK
        )
    out = io.BytesIO()
    img.save(out, "JPEG", quality=88, optimize=True)
    out.seek(0)
    out.name = "card.jpg"
    return out


PROGRESS_INTERVAL = 30   # chhoti VPS: kam baar image banao/edit karo (CPU/RAM bachta hai)


async def progress(chat_id, track, message):
    """Har PROGRESS_INTERVAL sec thumbnail update."""
    elapsed = 0
    while queues.get(chat_id) and queues[chat_id][0] is track and elapsed < track["duration"]:
        await asyncio.sleep(PROGRESS_INTERVAL)
        if chat_id in paused:
            continue
        elapsed += PROGRESS_INTERVAL
        if not queues.get(chat_id) or queues[chat_id][0] is not track:
            break
        try:
            photo = await asyncio.to_thread(make_thumb, track, elapsed)
            await message.edit(card_text(track, "Now Playing", chat_id), file=photo,
                               buttons=buttons())
        except errors.FloodWaitError as ex:
            await asyncio.sleep(ex.seconds)
        except Exception as ex:
            print("Progress update:", ex)


def stop_progress(chat_id):
    paused.discard(chat_id)
    if task := updaters.pop(chat_id, None):
        task.cancel()


async def send_card(chat_id, track):
    """Now Playing card. Premium reject ho to normal emoji wala bhejo."""
    global premium_on
    stop_progress(chat_id)
    text = card_text(track, "Now Playing", chat_id)
    photo = None
    try:
        photo = await asyncio.to_thread(make_thumb, track)
    except Exception as ex:
        print("Thumbnail error:", ex)

    async def post():
        if photo:
            photo.seek(0)
            return await bot.send_file(chat_id, photo, caption=text, buttons=buttons())
        return await bot.send_message(chat_id, text, buttons=buttons())

    try:
        message = await post()
    except errors.RPCError as ex:
        print("Premium emoji reject, normal emoji use:", ex)
        was, premium_on = premium_on, False
        try:
            message = await post()
        finally:
            premium_on = was
    current = queues.get(chat_id)
    if photo and current and current[0] is track:
        stop_progress_task = updaters.pop(chat_id, None)
        if stop_progress_task:
            stop_progress_task.cancel()
        updaters[chat_id] = spawn(progress(chat_id, track, message))


async def prefetch(chat_id):
    """Agla gaana pehle se download, taaki skip par turant baje."""
    queue = queues.get(chat_id, [])
    if len(queue) < 2 or not queue[1].get("remote"):
        return
    track = queue[1]
    try:
        async with download_slots:
            fresh = await asyncio.to_thread(
                fetch, f"https://www.youtube.com/watch?v={track['id']}", track["video"])
        if queues.get(chat_id) and track in queues[chat_id]:
            track.update(fresh)
        else:
            cleanup([fresh])
    except Exception as ex:
        print("Prefetch fail:", ex)


def _original_search(query):
    """Sirf info (download nahi), isliye card jaldi aata hai."""
    if not query.startswith(("http://", "https://")):
        query = f"ytsearch1:{query}"
    with YoutubeDL({"quiet": True, "no_warnings": True, "noplaylist": True,
                    "extract_flat": "in_playlist", "socket_timeout": 8}) as ydl:
        info = ydl.extract_info(query, download=False, process=query.startswith("ytsearch"))
    if "entries" in info:
        entries = list(info["entries"])
        if not entries:
            raise ValueError("Kuch nahi mila.")
        info = entries[0]
    return {"id": info["id"], "title": info.get("title", "Unknown"),
            "duration": int(info.get("duration") or 0),
            "thumb": f"https://i.ytimg.com/vi/{info['id']}/hqdefault.jpg"}






async def ensure_assistant(chat_id):
    """Assistant group mein nahi hai to invite link se join karwao."""
    if chat_id in joined_chats:
        return
    me = await user.get_me()
    try:
        perms = await bot.get_permissions(chat_id, me.username or me.id)
        joined = not (perms.has_left or perms.is_banned)
    except (UserNotParticipantError, ValueError):
        joined = False
    if not joined:
        link = (await bot(ExportChatInviteRequest(chat_id))).link
        try:
            await user(ImportChatInviteRequest(link.split("/")[-1].lstrip("+")))
        except UserAlreadyParticipantError:
            pass
    try:
        await user.get_input_entity(chat_id)
    except ValueError:
        await user.get_dialogs()
    joined_chats.add(chat_id)


ADMINS_FILE = DATA / "admins.json"          # /bot se banaye gaye bot admins


def load_admins():
    try:
        return dict(json.loads(ADMINS_FILE.read_text()))
    except (OSError, ValueError, TypeError):
        return {}


def is_bot_admin(user_id):
    return user_id == OWNER_ID or str(user_id) in load_admins()


async def manage_admin(event, target, add):
    """/bot @user  aur  /botdel @user  (sirf owner). Reply ya user ID bhi chalega."""
    if event.sender_id != OWNER_ID:
        return await event.reply(f"{em('bad')} " + stylize("Sirf owner."))
    admins = load_admins()
    reply = await event.get_reply_message()
    name = target.lstrip("@")
    user_id = None
    try:
        if target:
            entity = await bot.get_entity(int(target) if target.isdecimal() else target)
        elif reply:
            entity = await reply.get_sender()
        else:
            return await event.reply("Usage: /bot @username  ya  /botdel @username")
        if not hasattr(entity, "first_name"):
            raise ValueError("Ye user nahi hai")
        user_id = str(entity.id)
        name = entity.username or entity.first_name or user_id
    except Exception as ex:
        print("Admin lookup:", ex)
        if not add:                    # username badal gaya ho to saved naam se hatao
            user_id = next((i for i, n in admins.items() if n.casefold() == name.casefold()), None)
        if not user_id:
            return await event.reply(f"{em('bad')} " + stylize("User nahi mila. Uske message pe reply karke try karo."))
    if add:
        admins[user_id] = name
    elif not admins.pop(user_id, None):
        return await event.reply(f"{em('bad')} " + stylize("Ye bot admin nahi hai."))
    ADMINS_FILE.parent.mkdir(parents=True, exist_ok=True)
    ADMINS_FILE.write_text(json.dumps(admins, ensure_ascii=False))
    action = "Bot admin ban gaya" if add else "Bot admin se hata diya"
    await event.reply(f"{em('ok')} {name}: {stylize(action)}")


async def is_admin(event):
    if is_bot_admin(event.sender_id):
        return True
    if event.sender_id == event.chat_id:          # anonymous admin
        return True
    perms = await bot.get_permissions(event.chat_id, await event.get_input_sender())
    return perms.is_admin


async def cmd_start(event):
    await event.reply(
        f"{em('music')} {stylize('Mujhe group mein admin banao, voice chat start karo, phir:')}\n\n"
        "/play naam ya link\n/nowplay naam ya link (priority)\n"
        "/play gaana1  gaana2  gaana3 (beech mein 2 space)\n"
        "/vplay (video)\n/queue /playlist\n"
        "/music naam (audio file)\n/vmusic naam (video file)\n"
        "/saveplay Naam gaana1  gaana2  gaana3\n"
        "/delplay Naam songNo\n/delplylst Naam\n"
        "/ping /id\n"
        f"{stylize('Admin:')} /pause /resume /skip /stop /loop /shuffle"
    )


LINK_RE = re.compile(r"^https?://", re.I)


def split_songs(text):
    """2+ space ya nayi line = agla gaana. Ek space gaane ke naam ka hissa hai."""
    songs = []
    for part in re.split(r"[^\S\n]{2,}|\n+", text.strip()):
        words = part.split()
        if not words:
            continue
        if all(LINK_RE.match(w) for w in words):     # links ek space se bhi alag
            songs.extend(words)
        else:
            songs.append(" ".join(words))
    return songs


async def cmd_play(event, cmd, query):
    chat_id = event.chat_id
    if not query:
        return await event.reply(stylize("Aise likho:") + " /play kesariya\n" +
                                  stylize("Kai gaane (beech mein 2 space):") + " /play mune di tumne  rab di menu")

    # "/play gaana1  gaana2" — ek se zyada gaane ho to batch mode.
    songs = split_songs(query)
    if len(songs) > 1:
        return await cmd_play_batch(event, cmd, songs)

    if len(queues.get(chat_id, [])) >= MAX_QUEUE:
        return await event.reply(f"{em('bad')} " + stylize("Queue full hai."))
    status = await event.reply(f"{em('search')} {stylize('Loading, please wait...')}")
    await queue_track(event, cmd, query, status)


async def cmd_play_batch(event, cmd, links):
    """Kai links ek saath diye gaye: pehla turant bajega, baaki background mein
    ek-ek karke (parallel nahi — chhoti VPS pe load control karne ke liye)
    fetch hoke khud-ba-khud queue mein lagte jaate hain."""
    chat_id = event.chat_id
    room = MAX_QUEUE - len(queues.get(chat_id, []))
    if room <= 0:
        return await event.reply(f"{em('bad')} " + stylize("Queue full hai."))
    links = links[:room]
    status = await event.reply(
        f"{em('search')} {len(links)} " +
        stylize("gaane mile. Pehla gaana load ho raha hai, baaki apne aap queue mein lagte jaayenge..."))
    first_track = await queue_track(event, cmd, links[0], status)
    if first_track is None:
        return                                   # pehle link ki error already dikh chuki hai
    rest = links[1:]
    if rest:
        spawn(queue_remaining(event, cmd, rest))


async def queue_remaining(event, cmd, links):
    chat_id = event.chat_id
    added = failed = 0
    generation = stops.get(chat_id, 0)
    for link in links:
        if stops.get(chat_id, 0) != generation:
            return
        if len(queues.get(chat_id, [])) >= MAX_QUEUE:
            break
        track = await queue_track(event, cmd, link, status=None)
        added += 1 if track else 0
        failed += 0 if track else 1
    summary = f"{em('ok')} {added} " + stylize("gaane queue mein add ho gaye.")
    if failed:
        summary += f"\n{em('bad')} {failed} " + stylize("fail ho gaye.")
    try:
        await bot.send_message(chat_id, summary)
    except Exception as ex:
        print("Batch summary fail:", ex)










NOTHING_PLAYING = stylize("Kuch chal nahi raha.")




async def on_command(event):
    """Har group ke commands yahin aate hain (koi group ID set nahi karni)."""
    cmd, target, query = event.pattern_match.groups()
    cmd = cmd.lower()
    if target and target.lower() != BOT_USERNAME:
        return
    if cmd == "id":
        reply = await event.get_reply_message()
        ids = [e.document_id for e in (reply.entities or [] if reply else [])
               if isinstance(e, MessageEntityCustomEmoji)]
        await event.reply("\n".join(map(str, ids)) or stylize("Premium emoji wale message pe reply karo."))
    elif cmd == "ping":
        await event.reply(f"{em('brand')} {stylize('Pong')}: {await calls_ping()} ms")
    elif cmd in ("start", "help"):
        await cmd_start(event)
    elif cmd in ("music", "vmusic"):
        await _send_media(event, (query or "").strip(), cmd == "vmusic")
    elif cmd in ("bot", "botdel"):
        await manage_admin(event, (query or "").strip(), cmd == "bot")
    elif cmd == "admin":
        if not is_bot_admin(event.sender_id):
            return await event.reply(f"{em('bad')} " + stylize("Sirf owner. OWNER_ID check karo."))
        text, keys = admin_panel()
        await event.reply(text, buttons=keys)
    elif not event.is_group:
        await event.reply(stylize("Ye command group mein use karo."))
    elif cmd in ("play", "vplay"):
        await cmd_play(event, cmd, (query or "").strip())
    elif cmd == "nowplay":
        if not event.is_group:
            return await event.reply(stylize("Ye command group mein use karo."))
        await _nowplay(event, (query or "").strip())
    elif cmd == "saveplay":
        if not event.is_group:
            return await event.reply(stylize("Ye command group mein use karo."))
        await _saveplay(event, (query or "").strip())
    elif cmd in ("delplay", "delplaylist", "delplylst"):
        if not event.is_group:
            return await event.reply(stylize("Ye command group mein use karo."))
        handler = _delplay if cmd == "delplay" else _delplaylist
        await handler(event, (query or "").strip())
    elif cmd == "playlist":
        await _show_playlists(event)
    elif cmd == "queue":
        await cmd_queue(event)
    else:
        await cmd_control(event, cmd)


async def calls_ping():
    start = asyncio.get_running_loop().time()
    await bot.get_me()
    return int((asyncio.get_running_loop().time() - start) * 1000)






# ================= XIRUS V2: scheduler, playlists, cache, recovery =================
import shlex
import base64
import time
from collections import OrderedDict

active_chat: int | None = None
waiting_groups: list[int] = []
scheduler_lock = asyncio.Lock()
intentional_leaves: set[int] = set()
search_cache: OrderedDict[str, tuple[float, dict]] = OrderedDict()
SEARCH_CACHE_TTL = 900
SEARCH_CACHE_MAX = 100
PLAYLIST_FILE = DATA / "playlists.json"
CACHE_MAX_AGE = 6 * 60 * 60


def _actor_name(sender):
    if not sender:
        return "Unknown"
    name = " ".join(x for x in [getattr(sender, "first_name", None),
                                  getattr(sender, "last_name", None)] if x)
    return name or (f"@{sender.username}" if getattr(sender, "username", None) else str(sender.id))


def _load_playlists():
    try:
        data = json.loads(PLAYLIST_FILE.read_text())
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _save_playlists(data):
    PLAYLIST_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = PLAYLIST_FILE.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2))
    tmp.replace(PLAYLIST_FILE)


def search(query):
    key = query.strip().casefold()
    now = time.monotonic()
    cached = search_cache.get(key)
    if cached and now - cached[0] < SEARCH_CACHE_TTL:
        search_cache.move_to_end(key)
        return dict(cached[1])
    result = _original_search(query)
    search_cache[key] = (now, dict(result))
    search_cache.move_to_end(key)
    while len(search_cache) > SEARCH_CACHE_MAX:
        search_cache.popitem(last=False)
    return result



def cleanup_cache():
    """Remove unreferenced old downloads; never delete files still in a queue."""
    used = {str(t.get('path')) for q in queues.values() for t in q if not t.get('remote')}
    cutoff = time.time() - CACHE_MAX_AGE
    for path in DOWNLOADS.glob('*'):
        try:
            if path.is_file() and str(path) not in used and path.stat().st_mtime < cutoff:
                path.unlink(missing_ok=True)
        except OSError:
            pass


async def _schedule_next_group():
    global active_chat
    async with scheduler_lock:
        if active_chat is not None:
            return
        while waiting_groups:
            candidate = waiting_groups.pop(0)
            if not queues.get(candidate):
                continue
            active_chat = candidate
            try:
                await ensure_assistant(candidate)
                await start_stream(candidate, queues[candidate][0])
                await send_card(candidate, queues[candidate][0])
                await bot.send_message(candidate, f"{em('ok')} {stylize('Bot is now available. Your queue has started.')}")
                return
            except Exception as exc:
                print('Waiting group recovery:', candidate, exc)
                active_chat = None
                try:
                    await bot.send_message(candidate, f"{em('bad')} {stylize('Could not start playback:')} {str(exc)[:180]}")
                except Exception:
                    pass
        cleanup_cache()


async def _release_group(chat_id, clear=False):
    global active_chat
    if clear:
        cleanup(queues.pop(chat_id, []))
    if active_chat == chat_id:
        active_chat = None
    if chat_id in waiting_groups:
        waiting_groups[:] = [x for x in waiting_groups if x != chat_id]
    await _schedule_next_group()


async def _start_or_wait(chat_id):
    global active_chat
    if not queues.get(chat_id):
        return False
    if active_chat is None:
        async with scheduler_lock:
            if active_chat is None:
                active_chat = chat_id
                try:
                    await ensure_assistant(chat_id)
                    await start_stream(chat_id, queues[chat_id][0])
                    await send_card(chat_id, queues[chat_id][0])
                    return True
                except Exception:
                    active_chat = None
                    if queues.get(chat_id):
                        cleanup([queues[chat_id].pop(0)])
                    raise
    if active_chat != chat_id and chat_id not in waiting_groups:
        waiting_groups.append(chat_id)
    return False


async def queue_track(event, cmd, query, status):
    chat_id = event.chat_id
    generation = stops.get(chat_id, 0)
    try:
        join_task = spawn(ensure_assistant(chat_id))
        meta = await asyncio.to_thread(search, query)
        async with download_slots:
            load_task = asyncio.to_thread(
                fetch, f"https://www.youtube.com/watch?v={meta['id']}", cmd == 'vplay')
            _, track, sender = await asyncio.gather(join_task, load_task, event.get_sender())
        track['by'] = _actor_name(sender)
        async with lock(chat_id):
            if stops.get(chat_id, 0) != generation:
                cleanup([track])
                if status:
                    await status.delete()
                return None
            queue = queues.setdefault(chat_id, [])
            if len(queue) >= MAX_QUEUE:
                cleanup([track])
                raise ValueError(f"Queue full hai (maximum {MAX_QUEUE}).")
            queue.append(track)
            position = len(queue) - 1
        started = await _start_or_wait(chat_id)
        if started:
            if status:
                await status.delete()
        elif active_chat == chat_id:
            if status:
                await status.edit(f"{em('add')} {stylize(f'Added to queue #{position}') }\n\n{track['title']}")
            spawn(prefetch(chat_id))
        else:
            if status:
                await status.edit(f"{em('time')} {stylize('Added to waiting queue')}\n\n{track['title']}\n\n{stylize('Bot Busy in another group. Your request is saved.')}")
        return track
    except Exception as e:
        joined_chats.discard(chat_id)
        error = re.sub(r"\x1b\[[0-9;]*m", "", str(e))
        if isinstance(e, exceptions.NoActiveGroupCall):
            error = stylize('Pehle group mein voice chat start karo.')
        elif _is_drm(e):
            error = stylize('Ye gaana DRM-protected hai, doosra try karo.')
        elif '403' in error:
            error = stylize('YouTube ne block kiya (403). yt-dlp update karo ya doosra link bhejo.')
        if status:
            await status.edit(f"{em('bad')} {error[:300]}")
        else:
            try:
                await event.reply(f"{em('bad')} {query[:60]} — {error[:200]}")
            except Exception:
                pass
        return None


async def play_next(chat_id):
    queue = queues.get(chat_id, [])
    if queue:
        finished = queue.pop(0)
        cleanup([finished])
    if queue:
        try:
            await start_stream(chat_id, queue[0])
            spawn(send_card(chat_id, queue[0]))
            spawn(prefetch(chat_id))
            return
        except Exception as exc:
            print('Next track failed:', exc)
            return await play_next(chat_id)
    stop_progress(chat_id)
    intentional_leaves.add(chat_id)
    try:
        await calls.leave_call(chat_id)
    except Exception:
        pass
    await _release_group(chat_id, clear=True)
    cleanup_cache()


async def leave(chat_id):
    stop_progress(chat_id)
    loops.discard(chat_id)
    intentional_leaves.add(chat_id)
    try:
        await calls.leave_call(chat_id)
    except Exception:
        pass
    await _release_group(chat_id, clear=True)


async def _nowplay(event, query):
    chat_id = event.chat_id
    if not query:
        return await event.reply('Usage: /nowplay song name or link')
    if active_chat not in (None, chat_id):
        if chat_id not in waiting_groups:
            waiting_groups.append(chat_id)
        return await event.reply(f"{em('bad')} {stylize('Bot Busy in another group. Your priority request was not started; use /play to join waiting queue.')}")
    status = await event.reply(f"{em('search')} {stylize('Loading priority track...')}")
    try:
        meta = await asyncio.to_thread(search, query)
        async with download_slots:
            track = await asyncio.to_thread(fetch, f"https://www.youtube.com/watch?v={meta['id']}", False)
        sender = await event.get_sender()
        track['by'] = _actor_name(sender)
        old = list(queues.get(chat_id, []))
        if len(old) + 1 > MAX_QUEUE:
            raise ValueError('Queue full hai; pehle kuch songs remove karo.')
        queues[chat_id] = [track] + old
        if active_chat is None:
            await _start_or_wait(chat_id)
        else:
            stop_progress(chat_id)
            await start_stream(chat_id, track)
            await send_card(chat_id, track)
        await status.delete()
    except Exception as exc:
        await status.edit(f"{em('bad')} {str(exc)[:250]}")


async def cmd_queue(event):
    queue = queues.get(event.chat_id, [])
    if not queue:
        return await event.reply(f"{em('bad')} {stylize('Queue khali hai.')}")
    lines = [f"{i+1}. {t['title'][:75]}" for i, t in enumerate(queue)]
    state = 'Currently playing' if active_chat == event.chat_id else 'Waiting for bot'
    await event.reply(f"{stylize(state)}\n\n" + '\n'.join(lines))


async def control(chat_id, cmd, actor='Unknown'):
    if not queues.get(chat_id):
        return stylize('Kuch chal nahi raha.')
    try:
        if cmd == 'pause':
            if active_chat != chat_id:
                return stylize('Is group ki queue waiting mein hai.')
            await calls.pause(chat_id); paused.add(chat_id)
            return f"{em('ok')} {stylize('Paused by')} {actor}"
        if cmd == 'resume':
            if active_chat != chat_id:
                return stylize('Is group ki queue waiting mein hai.')
            await calls.resume(chat_id); paused.discard(chat_id)
            return f"{em('ok')} {stylize('Resumed by')} {actor}"
        async with lock(chat_id):
            if cmd == 'loop':
                loops.symmetric_difference_update({chat_id})
                label = 'Loop enabled by' if chat_id in loops else 'Loop disabled by'
                return f"{em('loop')} {stylize(label)} {actor}"
            if cmd == 'shuffle':
                queue = queues.get(chat_id, [])
                rest = queue[1:]
                if len(rest) < 2:
                    return f"{em('bad')} {stylize('Shuffle ke liye 2 ya zyada queued songs chahiye.') }"
                random.shuffle(rest); queue[1:] = rest
                return f"{em('ok')} {stylize('Shuffled by')} {actor}"
            if cmd == 'skip':
                if active_chat != chat_id:
                    return stylize('Is group ki queue waiting mein hai.')
                await play_next(chat_id)
                return f"{em('skip')} {stylize('Skipped by')} {actor}"
            if cmd == 'stop':
                stops[chat_id] = stops.get(chat_id, 0) + 1
                await leave(chat_id)
                return f"{em('stop')} {stylize('Playback stopped by')} {actor}\n\n{stylize('Queue cleared.') }"
        return stylize(cmd.title())
    except Exception as e:
        return f"{em('bad')} {str(e)[:150]}"


async def cmd_control(event, cmd):
    if not await is_admin(event):
        return await event.reply(f"{em('bad')} {stylize('Sirf admin.')}")
    sender = await event.get_sender()
    await event.reply(await control(event.chat_id, cmd, _actor_name(sender)))


async def _saveplay(event, raw):
    match = re.match(r'(?s)^\s*(?:["“]([^"”]+)["”]|(\S+))\s+(.+)$', raw)
    if not match:
        return await event.reply("Usage: /saveplay Xirus mune di tumne  rab di menu\n"
                                 "(gaano ke beech 2 space ya nayi line)")
    name = (match[1] or match[2]).strip()
    rest = match[3].strip()
    if rest.startswith('"'):                          # purana "quotes" wala tareeka
        try:
            items = shlex.split(rest)
        except ValueError as exc:
            return await event.reply(f"Invalid quotes: {exc}")
    else:
        items = split_songs(rest)
    if len(name) > 32 or len(name.encode('utf-8')) > 32:
        return await event.reply('Playlist name maximum 32 characters / 32 UTF-8 bytes.')
    data = _load_playlists()
    old = data.get(name.casefold())
    songs = list(old.get("items", [])) if old else []
    seen = {x.casefold() for x in songs}
    new = []
    for item in items:                              # jo pehle se hai wo dobara nahi
        if item.casefold() not in seen:
            seen.add(item.casefold())
            new.append(item)
    if not new:
        return await event.reply("Ye gaane playlist mein pehle se hain.")
    if len(songs) + len(new) > 100:
        return await event.reply(f"Ek playlist mein maximum 100 songs. Abhi {len(songs)} hain.")
    if old:
        old["items"] = songs + new                  # purane rahenge, naye neeche
        name = old["name"]
    else:
        sender = await event.get_sender()
        data[name.casefold()] = {"name": name, "items": new, "created_by": _actor_name(sender),
                                 "created_at": int(time.time())}
    _save_playlists(data)
    title = "Songs added" if old else "Playlist saved"
    lines = "\n".join(f"{n}. {x[:60]}" for n, x in enumerate(new[:20], len(songs) + 1))
    await event.reply(f"{em('ok')} {stylize(title)}\n\n{name}\n"
                      f"+{len(new)} songs, total {len(songs) + len(new)}\n{lines}")


def _clean_name(text):
    return text.strip().strip('"“”').strip()


async def _delplay(event, raw):
    """/delplay Naam 2   (ya kai numbers: /delplay Naam 2 4)"""
    if not await is_admin(event):
        return await event.reply(f"{em('bad')} {stylize('Sirf admin.')}")
    words = raw.replace(",", " ").split()
    numbers = set()
    while words and words[-1].isdecimal():
        numbers.add(int(words.pop()))
    name = _clean_name(" ".join(words))
    if not name or not numbers:
        return await event.reply("Usage: /delplay Xirus 2")
    data = _load_playlists()
    item = data.get(name.casefold())
    if not item:
        return await event.reply("Playlist nahi mili. /playlist se naam dekho.")
    songs = item.get("items", [])
    wrong = sorted(n for n in numbers if not 1 <= n <= len(songs))
    if wrong:
        return await event.reply(f"Galat number: {wrong}. Is playlist mein {len(songs)} songs hain.")
    removed = [songs[n - 1] for n in sorted(numbers)]
    item["items"] = [x for i, x in enumerate(songs, 1) if i not in numbers]
    if not item["items"]:
        del data[name.casefold()]                 # khali playlist rakhne ka matlab nahi
    _save_playlists(data)
    text = f"{em('ok')} {item['name']} se delete hua:\n" + "\n".join(x[:60] for x in removed)
    if not item["items"]:
        text += "\n\nPlaylist khali ho gayi, isliye hata di."
    await event.reply(text[:4000])


async def _delplaylist(event, raw):
    if not await is_admin(event):
        return await event.reply(f"{em('bad')} {stylize('Sirf admin.')}")
    name = _clean_name(raw)
    if not name:
        return await event.reply("Usage: /delplylst Xirus")
    data = _load_playlists()
    item = data.pop(name.casefold(), None)
    if not item:
        return await event.reply("Playlist nahi mili. /playlist se naam dekho.")
    _save_playlists(data)
    await event.reply(f"{em('ok')} Playlist delete ho gayi: {item['name']}")


def _pl_token(name):
    return base64.urlsafe_b64encode(name.encode()).decode().rstrip('=')


def _pl_name(token):
    return base64.urlsafe_b64decode(token + '=' * (-len(token) % 4)).decode()


send_slots = asyncio.Semaphore(1)     # chhoti VPS: ek time pe ek hi file


send_pending = 0
MAX_SEND_PENDING = 5
SEND_WAIT_LIMIT = 60 * 60          # VC khali hone ka max intezaar


MAX_SEND_SECONDS = 20 * 60          # /music, /vmusic ki max lambai
SEND_TIMEOUT = 8 * 60               # itne mein download na ho to band


async def download_file(query, video, folder):
    """Alag, kam-priority process mein download: VC ka gaana atke nahi, aur
    RAM khatam ho to ye process mare, bot nahi."""
    if shutil.disk_usage(folder).free < 600 * 1024 * 1024:
        raise ValueError("Server par jagah kam hai.")
    if not LINK_RE.match(query):
        query = f"ytsearch1:{query}"
    busy = active_chat is not None          # VC chal raha hai to halka download
    height = 480 if busy else 720
    cmd = [sys.executable, "-m", "yt_dlp", "--ignore-config", "--no-playlist", "--no-cache-dir",
           "--quiet", "--no-warnings", "--socket-timeout", "20", "--retries", "3",
           "--concurrent-fragments", "1", "--max-filesize", "200M",
           "--match-filter", f"!is_live & duration<=?{MAX_SEND_SECONDS}",
           "-o", str(folder / "%(id)s.%(ext)s"), "--no-simulate",
           "--print", "after_move:%(.{title,duration,width,height,uploader,filepath})j"]
    if busy:
        cmd += ["--limit-rate", "2M"]
    if video:      # H.264 + m4a: sirf jodna padta hai, re-encode (heavy CPU) nahi
        cmd += ["-f", f"bv*[height<=?{height}][vcodec^=avc1]+ba[ext=m4a]/"
                      f"b[height<=?{height}][ext=mp4]/b[height<=?{height}]",
                "--merge-output-format", "mp4"]
    else:
        cmd += ["-f", "ba[ext=m4a]/ba/b", "-x", "--audio-format", "m4a"]
    if shutil.which("nice"):
        cmd = ["nice", "-n", "15", *cmd]

    attempts = [["--cookies", str(COOKIES)]] if COOKIES.exists() else []
    attempts.append([])
    attempts += [["--extractor-args", f"youtube:player_client={c}"] for c in ("android_vr", "tv")]
    error = "Download nahi hua."
    deadline = asyncio.get_running_loop().time() + SEND_TIMEOUT
    for extra in attempts:
        proc = await asyncio.create_subprocess_exec(
            *cmd, *extra, "--", query, start_new_session=True,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        try:                    # Linux: RAM kam ho to pehle ise maaro
            Path(f"/proc/{proc.pid}/oom_score_adj").write_text("800")
        except OSError:
            pass
        try:
            out, err = await asyncio.wait_for(
                proc.communicate(), max(1, deadline - asyncio.get_running_loop().time()))
        except asyncio.TimeoutError:
            raise ValueError("Download mein bahut time laga, band kar diya.")
        finally:
            if proc.returncode is None:     # yt-dlp aur uska ffmpeg dono band
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except (OSError, AttributeError):
                    proc.kill()
                await proc.wait()
        lines = out.decode(errors="replace").strip().splitlines()
        if proc.returncode == 0:
            if lines:
                info = json.loads(lines[-1])
                return info, info["filepath"]
            raise ValueError(f"Nahi bhej sakta: live, {MAX_SEND_SECONDS // 60} min se lamba "
                             "ya 200MB se bada.")
        if proc.returncode < 0:
            raise ValueError("Server ki RAM kam padi, download band hua.")
        error = err.decode(errors="replace").strip()[-250:] or error
        print("Download attempt fail:", error)
    raise ValueError(error)


async def _send_media(event, query, video):
    command = "/vmusic" if video else "/music"
    if not query:
        return await event.reply(f"Usage: {command} gaane ka naam ya link")
    global send_pending
    if send_pending >= MAX_SEND_PENDING:
        return await event.reply(f"{em('bad')} {stylize('Abhi bahut requests hain, thodi der baad try karo.')}")
    status = await event.reply(f"{em('search')} {stylize('Downloading, please wait...')}")
    send_pending += 1
    folder = DOWNLOADS / f"send_{event.chat_id}_{event.id}"
    try:
        if active_chat is not None:         # VC chal raha hai: pehle gaana, baad mein download
            await status.edit(f"{em('time')} " + stylize("VC mein song chal raha hai. Song off hone ke baad downloading hogi."))
            deadline = asyncio.get_running_loop().time() + SEND_WAIT_LIMIT
            while active_chat is not None:
                if asyncio.get_running_loop().time() > deadline:
                    raise ValueError("VC abhi bhi busy hai, baad mein dobara try karo.")
                await asyncio.sleep(5)
            await status.edit(f"{em('search')} {stylize('Downloading, please wait...')}")
        async with send_slots:
            folder.mkdir(parents=True, exist_ok=True)
            info, path = await download_file(query, video, folder)
            title = info.get("title", "Unknown")
            duration = int(info.get("duration") or 0)
            if video:
                attr = DocumentAttributeVideo(duration=duration, w=int(info.get("width") or 1280),
                                              h=int(info.get("height") or 720),
                                              supports_streaming=True)
            else:
                attr = DocumentAttributeAudio(duration=duration, title=title[:60],
                                              performer=info.get("uploader") or "YouTube")
            await bot.send_file(event.chat_id, path, reply_to=event.id, attributes=[attr],
                                supports_streaming=video,
                                caption=f"{em('music')} {title[:200]}\n{em('brand')} {BRAND}")
        await status.delete()
    except Exception as ex:
        print("Send media:", ex)
        error = "YouTube ne block kiya (403)." if "403" in str(ex) else str(ex)[:250]
        await status.edit(f"{em('bad')} {error}")
    finally:
        send_pending -= 1
        shutil.rmtree(folder, ignore_errors=True)


async def _show_playlists(event):
    data = _load_playlists()
    if not data:
        return await event.reply('Abhi koi saved playlist nahi hai. /saveplay se banao.')
    for item in data.values():
        name = item['name']
        text = (f"{em('music')} {stylize(name)}\n\n"
                f"{stylize('Songs:')} {len(item.get('items', []))}\n"
                f"{stylize('Created by:')} {item.get('created_by', 'Unknown')}")
        token = _pl_token(name)
        def keys():
            return [[button("queue", "View Songs", f"plv:{token}", "primary"),
                     button("resume", "Play", f"plp:{token}", "success")]]

        global premium_on
        try:
            await event.reply(text, buttons=keys())
        except errors.RPCError as ex:           # premium reject ho to normal emoji
            print("Premium emoji reject:", ex)
            was, premium_on = premium_on, False
            try:
                await event.reply(text, buttons=keys())
            finally:
                premium_on = was


async def _playlist_callback(event):
    try:
        action, token = event.data.decode().split(':', 1)
        name = _pl_name(token)
        item = _load_playlists().get(name.casefold())
        if not item:
            return await event.answer('Playlist nahi mili.', alert=True)
        if action == 'plv':
            songs = item.get('items', [])
            text = f"📀 {item['name']} — {len(songs)} songs\n\n" + '\n'.join(
                f"{i}. {song}" for i, song in enumerate(songs, 1))
            return await event.respond(text[:4000])
        await event.answer('Playlist queue mein add ho rahi hai...')
        spawn(_play_playlist(event, item))
    except Exception as exc:
        await event.answer(str(exc)[:150], alert=True)


async def _play_playlist(event, item):
    added = 0
    generation = stops.get(event.chat_id, 0)
    for query in item.get('items', []):
        if stops.get(event.chat_id, 0) != generation:
            return
        if len(queues.get(event.chat_id, [])) >= MAX_QUEUE:
            break
        track = await queue_track(event, 'play', query, None)
        if track:
            added += 1
    try:
        await bot.send_message(event.chat_id, f"📀 {item['name']}: {added} songs added to queue.")
    except Exception:
        pass


async def on_button(event):
    action = event.data.decode()[2:]
    if not await is_admin(event):
        return await event.answer(stylize('Sirf admin.'), alert=True)
    sender = await event.get_sender()
    actor = _actor_name(sender)
    await event.answer(f"{em('ok')} {stylize(action.title())}")
    if action == 'replay':
        queue = queues.get(event.chat_id, [])
        if not queue:
            return await event.respond(stylize('Kuch replay karne ke liye nahi hai.'))
        current = dict(queue[0]); current['by'] = actor
        if len(queue) >= MAX_QUEUE:
            return await event.respond(stylize('Queue full hai.'))
        queue.append(current)
        return await event.respond(f"{em('ok')} {stylize('Replay added to queue by')} {actor}")
    text = await control(event.chat_id, action, actor)
    if action in ('loop', 'shuffle', 'skip', 'stop') or text.startswith(em('bad')):
        await event.respond(text)


async def on_stream_end(_, update: StreamEnded):
    if update.stream_type != StreamEnded.Type.AUDIO:
        return
    chat_id = update.chat_id
    if active_chat != chat_id:
        return
    async with lock(chat_id):
        queue = queues.get(chat_id)
        if chat_id in loops and queue:
            try:
                await start_stream(chat_id, queue[0])
                await send_card(chat_id, queue[0])
            except Exception as exc:
                print('Loop recovery:', exc)
                await play_next(chat_id)
        else:
            await play_next(chat_id)


async def _recover_group(chat_id):
    """Try to restore the active stream twice without losing its queue."""
    global active_chat
    await asyncio.sleep(2)
    for attempt in range(2):
        if active_chat != chat_id or not queues.get(chat_id):
            return
        try:
            await ensure_assistant(chat_id)
            await start_stream(chat_id, queues[chat_id][0])
            await send_card(chat_id, queues[chat_id][0])
            await bot.send_message(chat_id, f"{em('ok')} {stylize('Playback recovered automatically.')}")
            return
        except Exception as exc:
            print(f"Auto recovery {attempt + 1}/2:", exc)
            await asyncio.sleep(3)
    # Keep the queue intact and hand the global player to the next waiting group.
    if active_chat == chat_id:
        active_chat = None
        if chat_id not in waiting_groups:
            waiting_groups.append(chat_id)
        await _schedule_next_group()
    try:
        await bot.send_message(chat_id, f"{em('bad')} {stylize('Auto recovery failed. Your queue is saved for retry.')}")
    except Exception:
        pass


async def on_call_closed(_, update: ChatUpdate):
    chat_id = update.chat_id
    if chat_id in intentional_leaves:
        intentional_leaves.discard(chat_id)
        return
    if active_chat == chat_id:
        stop_progress(chat_id)
        spawn(_recover_group(chat_id))



otp_codes = queue_lib.Queue()


async def web_otp():
    """Browser se /otp?key=...&otp=12345 aane tak ruko."""
    while not otp_codes.empty():
        otp_codes.get_nowait()
    print("OTP bhej diya. Browser mein kholo: /otp?key=OTP_KEY&otp=CODE")
    while otp_codes.empty():
        await asyncio.sleep(2)
    return otp_codes.get_nowait()


def start_web():
    """Hosting ko port chahiye to chhota Flask page (bot alag chalta rehta hai)."""
    port = os.environ.get("PORT")
    if not port:
        return
    from flask import Flask, request
    app = Flask(__name__)
    app.get("/")(lambda: "Bot is running")

    @app.get("/otp")
    def otp():
        secret = os.environ.get("OTP_KEY", "")
        if not secret or request.args.get("key") != secret:
            return "Galat key", 403           # warna koi bhi OTP bhej sakta hai
        code = request.args.get("otp", "").strip()
        if not code.isdecimal():
            return "OTP sirf numbers mein do", 400
        otp_codes.put(code)
        return "OTP mil gaya, logs check karo"

    threading.Thread(target=app.run, kwargs={"host": "0.0.0.0", "port": int(port)},
                     daemon=True).start()


async def main():
    global bot, user, calls, OWNER_ID, BOT_USERNAME
    if not (API_ID and API_HASH and BOT_TOKEN and PHONE):
        raise SystemExit("bot.py ke CONFIG section mein API_ID, API_HASH, PHONE aur NEW BOT_TOKEN bharo.")
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        import static_ffmpeg
        static_ffmpeg.add_paths()          # pehli baar download karta hai
    DATA.mkdir(exist_ok=True)
    shutil.rmtree(DOWNLOADS, ignore_errors=True)      # pichhle run ka kachra
    DOWNLOADS.mkdir(exist_ok=True)

    # Pehli baar: OTP Telegram par aayega, terminal mein daalo (2FA ho to password bhi)
    user = TelegramClient(str(DATA / "assistant_tl"), API_ID, API_HASH, flood_sleep_threshold=60)
    start_web()                       # login se pehle, taaki /otp khul sake
    login = {}
    if os.environ.get("PORT"):
        login["code_callback"] = web_otp
        if os.environ.get("TG_PASSWORD"):            # 2FA password
            login["password"] = os.environ["TG_PASSWORD"]
    await user.start(phone=PHONE, **login)
    bot = TelegramClient(str(DATA / "bot_tl"), API_ID, API_HASH, flood_sleep_threshold=60)
    await bot.start(bot_token=BOT_TOKEN)
    BOT_USERNAME = (await bot.get_me()).username.lower()
    try:                                   # "/" dabane par command list dikhe
        await bot(SetBotCommandsRequest(BotCommandScopeDefault(), "", [
            BotCommand(c, d) for c, d in [
                ("play", "Gaana bajao"), ("vplay", "Video bajao"), ("music", "Gaana file bhejo"), ("vmusic", "Video file bhejo"), ("nowplay", "Priority song"),
                ("queue", "Queue dekho"), ("saveplay", "Playlist save karo"), ("playlist", "Saved playlists"),
                ("delplay", "Playlist se song hatao"), ("delplylst", "Playlist delete karo"),
                ("pause", "Pause"), ("resume", "Resume"), ("skip", "Agla gaana"),
                ("stop", "Band karo"), ("loop", "Loop on/off"), ("shuffle", "Queue shuffle"),
                ("bot", "Bot admin banao"), ("botdel", "Bot admin hatao"), ("ping", "Ping"), ("help", "Help")]]))
    except Exception as ex:
        print("Command menu set nahi hua:", ex)
    calls = PyTgCalls(user)
    OWNER_ID = OWNER_ID or (await user.get_me()).id
    load_theme()
    bot.parse_mode = Premium

    bot.add_event_handler(on_command, events.NewMessage(
        incoming=True,
        pattern=r"(?is)^/(start|help|play|vplay|music|vmusic|nowplay|queue|saveplay|playlist|delplaylist|delplylst|delplay|pause|resume|skip|stop|loop|shuffle|ping|id|admin|botdel|bot)"
                r"(?:@(\w+))?(?:\s+(.*))?$"))
    calls.on_update(call_filters.stream_end())(on_stream_end)
    calls.on_update(call_filters.chat_update(
        ChatUpdate.Status.LEFT_CALL))(on_call_closed)

    bot.add_event_handler(on_button, events.CallbackQuery(
        pattern=rb"^c:(pause|resume|skip|stop|loop|shuffle|replay)$"))
    bot.add_event_handler(_playlist_callback, events.CallbackQuery(pattern=rb"^pl[vp]:"))

    bot.add_event_handler(on_admin_button, events.CallbackQuery(
        pattern=rb"^a:(shuffle|premium|reset|test)$"))

    await calls.start()
    print("✅ Bot chal raha hai. Band karne ke liye Ctrl+C")
    await bot.run_until_disconnected()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
    except EOFError:
        print("Login ke liye bot terminal mein chalao.")
    except Exception:
        import traceback
        traceback.print_exc()
        print("Bot crash hua, 10 sec mein restart...")
        time.sleep(10)
        os.execv(sys.executable, [sys.executable, *sys.argv])
