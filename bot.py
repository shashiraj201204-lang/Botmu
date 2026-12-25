"""
Xirus Telegram VC Music Bot (all in one)
Run: python all.py
"""
# ===================== CONFIG: sirf ye bharo =====================
API_ID = 32185221
API_HASH = "da15b7e593c026a62ef52746e24fa76f"
PHONE = "+18302505892"    # assistant account
BOT_TOKEN = "9141868308:AAFJkWWzMCIlrw4V4PWz-hSutoRiOACcsfU"   # badalna zaroori
OWNER_ID = 7692008537
BRAND = "𝗫ɪʀᴜꜱ | 𝗠𝗿 𝗦ʜᴀꜱʜɪ"
POSTER_BRAND = "Xirus | Mr Shashi"
# =================================================================

IDS = {
    "🎵": 6091127317881428561, "🎶": 4958562566688211974, "🎧": 5411371652921435502,
    "🎤": 4956441587283395517, "📀": 5462956611033117422, "💿": 4981177188704323426,
    "🔊": 6283080899672156443, "⏸": 4956442665320186933, "▶️": 4956583802240500602,
    "⏩": 6136514547990666308, "🚀": 6129639980387015660, "⏹": 6273801171857580534,
    "🛑": 6120597291817506586, "⛔": 6053385309947695467, "🔄": 4956371914323920049,
    "♻️": 4979099747382986307, "🎲": 6149697357400250661, "🪄": 5787400390488105934,
    "📋": 5926764846518376076, "👇": 6075586403922613321, "✨": 4956436416142771580,
    "🌟": 4956745198521549627, "⭐": 6129421254882500490, "💫": 4956259055468282692,
    "💎": 4956269706987177066, "⏱": 6332151145842086690, "⏰": 6334676084100960782,
    "⌛": 5386367538735104399, "👤": 5902335789798265487, "👑": 4958725487682650920,
    "😎": 6131893910504480009, "⚡": 6129695952400820630, "🔥": 4956701046257746974,
    "🔎": 5893382531037794941, "🔍": 4958587679361991667, "✅": 4958610528588008305,
    "✔️": 4956721670690702265, "☑️": 6332192128420025521, "❌": 4956612582816351459,
    "🚫": 4956337889593000947, "⚠️": 4956611513369494230, "➕": 4956507094124594921,
    "⚙️": 6122716050724230012, "🛠": 5462921117423384478, "🤖": 6129873536413605540,
}
SLOTS = {"music": ["🎵", "🎶", "🎧", "🎤", "📀", "💿", "🔊"], "pause": ["⏸"], "resume": ["▶️"],
         "skip": ["⏩", "🚀"], "stop": ["⏹", "🛑", "⛔"], "loop": ["🔄", "♻️"],
         "shuffle": ["🎲", "🪄"], "queue": ["📋", "👇"], "star": ["✨", "🌟", "⭐", "💫", "💎"],
         "time": ["⏱", "⏰", "⌛"], "user": ["👤", "👑", "😎"], "brand": ["⚡", "🔥", "💎", "👑", "🚀"],
         "search": ["🔎", "🔍"], "ok": ["✅", "✔️", "☑️"], "bad": ["❌", "🚫", "⚠️"],
         "add": ["➕"], "admin": ["⚙️", "🛠", "🤖"]}

import asyncio
import base64
import importlib.util
import json
import os
import random
import re
import shlex
import shutil
import signal
import site
import subprocess
import sys
import threading
import time
from collections import OrderedDict
from pathlib import Path

# ---------- live logs (owner DM mein) ----------
import logging

LOG_LOCK = threading.Lock()
LOG = {"pending": "", "all": "", "on": True}


def redact(text):
    text = re.sub(r"\x1b\[[0-9;]*m", "", text)
    for secret in (BOT_TOKEN, API_HASH, PHONE, PHONE.lstrip("+")):
        if secret:
            text = text.replace(secret, "***")
    return text


class Tee:
    def __init__(self, stream):
        self.stream = stream

    def write(self, text):
        self.stream.write(text)
        with LOG_LOCK:
            LOG["pending"] = (LOG["pending"] + text)[-20000:]
            LOG["all"] = (LOG["all"] + text)[-300000:]
        return len(text)

    def __getattr__(self, name):
        return getattr(self.stream, name)


sys.stdout, sys.stderr = Tee(sys.stdout), Tee(sys.stderr)
logging.basicConfig(level=logging.INFO, stream=sys.stderr,
                    format="%(asctime)s %(levelname)s %(name)s: %(message)s", datefmt="%H:%M:%S")

missing = [pkg for mod, pkg in [
    ("telethon", "telethon"), ("pytgcalls", "py-tgcalls"), ("yt_dlp", "yt-dlp[default]"),
    ("deno", "deno"), ("static_ffmpeg", "static-ffmpeg"), ("PIL", "pillow"), ("flask", "flask"),
] if not importlib.util.find_spec(mod)]
if missing:
    if os.environ.get("BOT_INSTALLED"):
        raise SystemExit(f"Install nahi hua: {missing}")
    tmp = Path(__file__).resolve().parent / "tmp"
    tmp.mkdir(exist_ok=True)
    user_flag = [] if sys.prefix != sys.base_prefix else ["--user"]
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--no-cache-dir", *user_flag, *missing],
                          env={**os.environ, "TMPDIR": str(tmp)})
    shutil.rmtree(tmp, ignore_errors=True)
    os.environ["BOT_INSTALLED"] = "1"
    os.execv(sys.executable, [sys.executable, *sys.argv])
os.environ["PATH"] += os.pathsep + os.path.join(site.USER_BASE, "bin")

from telethon import Button, errors, events
from telethon.errors import UserAlreadyParticipantError, UserNotParticipantError
from telethon.tl.functions.messages import ExportChatInviteRequest, ImportChatInviteRequest
from telethon.tl.types import (DocumentAttributeAudio, DocumentAttributeVideo,
                               MessageEntityBold, MessageEntityCustomEmoji)
from pytgcalls import PyTgCalls, exceptions
from pytgcalls import filters as call_filters
from pytgcalls.types import AudioQuality, ChatUpdate, GroupCallConfig, MediaStream, StreamEnded, VideoQuality
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
DOWNLOADS = BASE / "downloads"
COOKIES = BASE / "cookies.txt"
PLAYLIST_FILE = DATA / "playlists.json"
ADMINS_FILE = DATA / "admins.json"
MAX_DURATION = 60 * 60
MAX_QUEUE = 20
PROGRESS_INTERVAL = 30
SEARCH_CACHE_TTL = 900
SEARCH_CACHE_MAX = 100
CACHE_MAX_AGE = 6 * 60 * 60
MAX_SEND_PENDING = 5
SEND_WAIT_LIMIT = 60 * 60
MAX_SEND_SECONDS = 20 * 60
SEND_TIMEOUT = 8 * 60

bot = user = calls = None
BOT_USERNAME = ""
queues: dict = {}
locks: dict = {}
download_slots = asyncio.Semaphore(2)
send_slots = asyncio.Semaphore(1)
scheduler_lock = asyncio.Lock()
send_pending = 0
joined_chats: set = set()
loops: set = set()
stops: dict = {}
updaters: dict = {}
paused: set = set()
background: set = set()
active_chat = None
waiting_groups: list = []
intentional_leaves: set = set()
search_cache: OrderedDict = OrderedDict()
LINK_RE = re.compile(r"^https?://", re.I)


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


def oops(err):
    """Poora error sirf logs/DM mein; group ko chhota saaf message."""
    print("ERROR:", err)
    text = str(err)
    if "not a bot" in text:
        print("FIX: bot ke DM mein naya cookies.txt bhejo.")
    if isinstance(err, ValueError) and "ERROR" not in text and len(text) < 120:
        return text
    return "Ye gaana abhi nahi chal paya. Thodi der baad ya dusra gaana try karo."


def _is_drm(err):
    return any(m in str(err).lower() for m in ("drm", "widevine", "protected content"))


LAST_GOOD: dict = {}


def fetch(query, video, stream=False):
    opts = {
        "quiet": True, "no_warnings": True, "noplaylist": True,
        "format": "bv*[height<=480]+ba/b[height<=480]/b" if video else "ba[abr<=130]/ba/bestaudio/b",
        "outtmpl": str(DOWNLOADS / ("%(id)s_v.%(ext)s" if video else "%(id)s_a.%(ext)s")),
        "concurrent_fragment_downloads": 2, "http_chunk_size": 4 * 1024 * 1024,
        "continuedl": False, "cachedir": False, "retries": 2, "socket_timeout": 12,
    }
    if not LINK_RE.match(query):
        query = f"ytsearch1:{query}"
    clients = lambda *c: {"extractor_args": {"youtube": {"player_client": list(c)}}}
    attempts = [{"cookiefile": str(COOKIES)}] if COOKIES.exists() else []
    attempts += [{}, clients("android_vr"), clients("web_safari"), clients("tv")]
    attempts.sort(key=lambda a: repr(a) != LAST_GOOD.get(video))
    last_error, drm_hits = None, 0
    for n, extra in enumerate(attempts, 1):
        try:
            result = extract(query, video, {**opts, **extra})
            LAST_GOOD[video] = repr(extra)
            return result
        except Exception as e:
            if _is_drm(e):
                drm_hits += 1
            else:
                print(f"Fetch attempt {n}/{len(attempts)} fail:", e)
            last_error = e
    if drm_hits == len(attempts):
        raise ValueError("Ye content DRM-protected hai. Koi aur gaana try karo.")
    raise last_error or DownloadError("Stream nahi mil paya.")


def extract(query, video, opts):
    with YoutubeDL(opts) as ydl:
        info = ydl.extract_info(query, download=False)
        if "entries" in info:
            if not info["entries"]:
                raise ValueError("Kuch nahi mila.")
            info = info["entries"][0]
        if info.get("is_live") or (info.get("duration") or 0) > MAX_DURATION:
            raise ValueError("Live ya 60 minute se lamba gaana allowed nahi.")
        info = ydl.process_ie_result(info, download=True)
        path = info["requested_downloads"][0]["filepath"]
    return {"title": info.get("title", "Unknown"), "path": path, "video": video, "id": info["id"],
            "remote": False, "duration": int(info.get("duration") or 0),
            "thumb": f"https://i.ytimg.com/vi/{info['id']}/hqdefault.jpg"}


def _original_search(query):
    if not LINK_RE.match(query):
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
            "duration": int(info.get("duration") or 0)}


def search(query):
    key, now = query.strip().casefold(), time.monotonic()
    cached = search_cache.get(key)
    if cached and now - cached[0] < SEARCH_CACHE_TTL:
        search_cache.move_to_end(key)
        return dict(cached[1])
    result = _original_search(query)
    search_cache[key] = (now, dict(result))
    while len(search_cache) > SEARCH_CACHE_MAX:
        search_cache.popitem(last=False)
    return result


def cleanup(tracks):
    used = {t["path"] for q in queues.values() for t in q}
    for t in tracks:
        if t["path"] not in used:
            Path(t["path"]).unlink(missing_ok=True)


def cleanup_cache():
    used = {str(t["path"]) for q in queues.values() for t in q}
    cutoff = time.time() - CACHE_MAX_AGE
    for path in DOWNLOADS.glob("*"):
        try:
            if path.is_file() and str(path) not in used and path.stat().st_mtime < cutoff:
                path.unlink(missing_ok=True)
        except OSError:
            pass


# ---------- style ----------
theme = {slot: options[0] for slot, options in SLOTS.items()}
premium_on = True


def em(slot):
    return theme[slot]


_BOLD_UPPER = {chr(65 + i): chr(0x1D5D4 + i) for i in range(26)}
_SMALL_CAPS = dict(zip("abcdefghijklmnopqrstuvwxyz", "ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀꜱᴛᴜᴠᴡxʏᴢ"))
_BOLD_DIGIT = {str(i): chr(0x1D7EC + i) for i in range(10)}


def stylize(text):
    return "".join(_BOLD_UPPER.get(c) or _SMALL_CAPS.get(c) or _BOLD_DIGIT.get(c) or c for c in text)


KEEP = re.compile(r"(/\w+|https?://\S+|@\w+)")


def fancy(text):
    """Commands, links aur @username chhodkar sab stylish font mein."""
    return "".join(p if i % 2 else stylize(p) for i, p in enumerate(KEEP.split(str(text))))


def btn(label, data, style=None):
    return Button.inline(fancy(label), data.encode(),
                         style=style or random.choice(["primary", "success", "danger"]))


_answer = events.CallbackQuery.Event.answer


async def _fancy_answer(self, message=None, *args, **kwargs):
    return await _answer(self, fancy(message) if message else message, *args, **kwargs)


def premium_entities(text):
    if not premium_on:
        return []
    pattern = "|".join(map(re.escape, sorted(IDS, key=len, reverse=True)))
    units = lambda part: len(part.encode("utf-16-le")) // 2
    return [MessageEntityCustomEmoji(units(text[:m.start()]), units(m[0]), IDS[m[0]])
            for m in re.finditer(pattern, text)]


class Premium:
    @staticmethod
    def parse(text):
        if not text:                 # sirf button edit: text None hota hai
            return text, []
        text = fancy(text)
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
    return Button.inline(label if icon else f"{emoji} {label}", data.encode(), style=style, icon=icon)


def admin_panel():
    text = (f"{em('admin')} {stylize('Admin Panel')}\n\n{' '.join(theme.values())}\n\n"
            f"{stylize('Premium')}: {em('ok') if premium_on else em('bad')}\n{em('brand')} {BRAND}")
    return text, [[button("shuffle", "Shuffle Emojis", "a:shuffle", "success")],
                  [button("add", "Test Premium", "a:test", "primary")],
                  [button("star", "Premium On/Off", "a:premium", "primary"),
                   button("bad", "Reset", "a:reset", "danger")]]


async def on_admin_button(event):
    global premium_on
    if not is_bot_admin(event.sender_id):
        return await event.answer("Sirf owner.", alert=True)
    action = event.data.decode()[2:]
    if action == "test":
        sent = await event.respond(f"{em('brand')} Premium test {em('music')}")
        ok = any(isinstance(x, MessageEntityCustomEmoji) for x in sent.entities or [])
        return await event.answer("Premium emoji chal rahe hain." if ok else
                                  "Premium emoji nahi chale. Bot owner account par Premium chahiye.",
                                  alert=True)
    if action == "premium":
        premium_on = not premium_on
    else:
        theme.update({k: random.choice(v) if action == "shuffle" else v[0] for k, v in SLOTS.items()})
    save_theme()
    await event.answer("Done")
    text, keys_ = admin_panel()
    await event.edit(text, buttons=keys_)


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


def stop_progress(chat_id):
    paused.discard(chat_id)
    if task := updaters.pop(chat_id, None):
        task.cancel()


# ---------- assistant and admins ----------
async def ensure_assistant(chat_id):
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


def load_admins():
    try:
        return dict(json.loads(ADMINS_FILE.read_text()))
    except (OSError, ValueError, TypeError):
        return {}


def is_bot_admin(user_id):
    return user_id == OWNER_ID or str(user_id) in load_admins()


async def manage_admin(event, target, add):
    if event.sender_id != OWNER_ID:
        return await event.reply("Sirf owner.")
    admins = load_admins()
    reply = await event.get_reply_message()
    name, user_id = target.lstrip("@"), None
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
        if not add:
            user_id = next((i for i, n in admins.items() if n.casefold() == name.casefold()), None)
        if not user_id:
            return await event.reply("User nahi mila. Uske message pe reply karke try karo.")
    if add:
        admins[user_id] = name
    elif not admins.pop(user_id, None):
        return await event.reply("Ye bot admin nahi hai.")
    ADMINS_FILE.parent.mkdir(parents=True, exist_ok=True)
    ADMINS_FILE.write_text(json.dumps(admins, ensure_ascii=False))
    await event.reply(f"{em('ok')} {name}: " + ("Bot admin ban gaya" if add else "Bot admin se hata diya"))


async def is_admin(event):
    if is_bot_admin(event.sender_id) or event.sender_id == event.chat_id:
        return True
    perms = await bot.get_permissions(event.chat_id, await event.get_input_sender())
    return perms.is_admin


async def cmd_start(event):
    await event.reply(
        f"{em('music')} Mujhe group mein admin banao, voice chat start karo, phir:\n\n"
        "/play naam ya link\n/nowplay (priority)\n/play gaana1  gaana2 (2 space)\n/vplay (video)\n"
        "/queue /playlist\n/music (audio file)\n/vmusic (video file)\n"
        "/saveplay Naam gaana1  gaana2\n/delplay Naam songNo\n/delplylst Naam\n/ping /id\n"
        "Admin: /pause /resume /skip /stop /loop /shuffle")


# ---------- play ----------
def split_songs(text):
    songs = []
    for part in re.split(r"[^\S\n]{2,}|\n+", text.strip()):
        words = part.split()
        if not words:
            continue
        if all(LINK_RE.match(w) for w in words):
            songs.extend(words)
        else:
            songs.append(" ".join(words))
    return songs


async def cmd_play(event, cmd, query):
    if not query:
        return await event.reply("Aise likho: /play kesariya")
    songs = split_songs(query)
    if len(songs) > 1:
        return await cmd_play_batch(event, cmd, songs)
    if len(queues.get(event.chat_id, [])) >= MAX_QUEUE:
        return await event.reply("Queue full hai.")
    status = await event.reply(f"{em('search')} {stylize('Loading, please wait...')}")
    await queue_track(event, cmd, query, status)


async def cmd_play_batch(event, cmd, songs):
    room = MAX_QUEUE - len(queues.get(event.chat_id, []))
    if room <= 0:
        return await event.reply("Queue full hai.")
    songs = songs[:room]
    status = await event.reply(f"{em('search')} {len(songs)} gaane mile. Load ho rahe hain...")
    await queue_track(event, cmd, songs[0], status)
    spawn(queue_remaining(event, cmd, songs[1:]))


async def queue_remaining(event, cmd, songs):
    chat_id = event.chat_id
    added, generation = 0, stops.get(chat_id, 0)
    for song in songs:
        if stops.get(chat_id, 0) != generation or len(queues.get(chat_id, [])) >= MAX_QUEUE:
            break
        added += bool(await queue_track(event, cmd, song, None))
    await bot.send_message(chat_id, f"{em('ok')} {added} aur gaane queue mein add hue.")


async def on_command(event):
    cmd, target, query = event.pattern_match.groups()
    cmd, query = cmd.lower(), (query or "").strip()
    if cmd == "id":
        reply = await event.get_reply_message()
        ids = [e.document_id for e in (reply.entities or [] if reply else [])
               if isinstance(e, MessageEntityCustomEmoji)]
        await event.reply("\n".join(map(str, ids)) or "Premium emoji wale message pe reply karo.")
    elif cmd == "ping":
        start = asyncio.get_running_loop().time()
        await bot.get_me()
        await event.reply(f"{em('brand')} Pong: {int((asyncio.get_running_loop().time() - start) * 1000)} ms")
    elif cmd in ("start", "help"):
        await cmd_start(event)
    elif cmd in ("music", "vmusic"):
        await _send_media(event, query, cmd == "vmusic")
    elif cmd in ("bot", "botdel"):
        await manage_admin(event, query, cmd == "bot")
    elif cmd == "admin":
        if not is_bot_admin(event.sender_id):
            return await event.reply("Sirf owner.")
        text, keys_ = admin_panel()
        await event.reply(text, buttons=keys_)
    elif not event.is_group:
        await event.reply("Ye command group mein use karo.")
    elif cmd in ("play", "vplay"):
        await cmd_play(event, cmd, query)
    elif cmd == "nowplay":
        await _nowplay(event, query)
    elif cmd == "saveplay":
        await _saveplay(event, query)
    elif cmd == "delplay":
        await _delplay(event, query)
    elif cmd in ("delplaylist", "delplylst"):
        await _delplaylist(event, query)
    elif cmd == "playlist":
        await _show_playlists(event)
    elif cmd == "queue":
        await cmd_queue(event)
    else:
        await cmd_control(event, cmd)


# ---------- scheduler ----------
def _actor_name(sender):
    if not sender:
        return "Unknown"
    name = " ".join(x for x in [getattr(sender, "first_name", None),
                                getattr(sender, "last_name", None)] if x)
    return name or (f"@{sender.username}" if getattr(sender, "username", None) else str(sender.id))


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
                return
            except Exception as exc:
                print("Waiting group:", candidate, exc)
                active_chat = None
        cleanup_cache()


async def _release_group(chat_id, clear=False):
    global active_chat
    if clear:
        cleanup(queues.pop(chat_id, []))
    if active_chat == chat_id:
        active_chat = None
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


async def _nowplay(event, query):
    chat_id = event.chat_id
    if not query:
        return await event.reply("Usage: /nowplay gaane ka naam ya link")
    if active_chat not in (None, chat_id):
        return await event.reply("Bot dusre group mein busy hai. /play se waiting queue mein add karo.")
    status = await event.reply(f"{em('search')} Loading priority track...")
    try:
        meta = await asyncio.to_thread(search, query)
        async with download_slots:
            track = await asyncio.to_thread(fetch, f"https://www.youtube.com/watch?v={meta['id']}", False)
        track["by"] = _actor_name(await event.get_sender())
        old = queues.get(chat_id, [])
        if len(old) >= MAX_QUEUE:
            raise ValueError("Queue full hai.")
        queues[chat_id] = [track] + old
        if active_chat is None:
            await _start_or_wait(chat_id)
        else:
            stop_progress(chat_id)
            await start_stream(chat_id, track)
            await send_card(chat_id, track)
        await status.delete()
    except Exception as exc:
        await status.edit(oops(exc))


async def control(chat_id, cmd, actor="Unknown"):
    if not queues.get(chat_id):
        return "Kuch chal nahi raha."
    try:
        if cmd in ("pause", "resume", "skip") and active_chat != chat_id:
            return "Is group ki queue waiting mein hai."
        if cmd == "pause":
            await calls.pause(chat_id)
            paused.add(chat_id)
            return f"{em('ok')} Paused by {actor}"
        if cmd == "resume":
            await calls.resume(chat_id)
            paused.discard(chat_id)
            return f"{em('ok')} Resumed by {actor}"
        async with lock(chat_id):
            if cmd == "loop":
                loops.symmetric_difference_update({chat_id})
                return f"{em('loop')} Loop {'on' if chat_id in loops else 'off'} by {actor}"
            if cmd == "shuffle":
                rest = queues[chat_id][1:]
                if len(rest) < 2:
                    return "Shuffle ke liye 2 ya zyada queued songs chahiye."
                random.shuffle(rest)
                queues[chat_id][1:] = rest
                return f"{em('ok')} Shuffled by {actor}"
            if cmd == "skip":
                await play_next(chat_id)
                return f"{em('skip')} Skipped by {actor}"
            if cmd == "stop":
                stops[chat_id] = stops.get(chat_id, 0) + 1
                await leave(chat_id)
                return f"{em('stop')} Stopped by {actor}. Queue cleared."
        return cmd.title()
    except Exception as e:
        return oops(e)


async def cmd_control(event, cmd):
    if not await is_admin(event):
        return await event.reply("Sirf admin.")
    await event.reply(await control(event.chat_id, cmd, _actor_name(await event.get_sender())))


# ---------- playlists ----------
def _load_playlists():
    try:
        data = json.loads(PLAYLIST_FILE.read_text())
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _save_playlists(data):
    PLAYLIST_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = PLAYLIST_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2))
    tmp.replace(PLAYLIST_FILE)


async def _saveplay(event, raw):
    match = re.match(r'(?s)^\s*(?:["“]([^"”]+)["”]|(\S+))\s+(.+)$', raw)
    if not match:
        return await event.reply("Usage: /saveplay Xirus gaana1  gaana2 (2 space)")
    name, rest = (match[1] or match[2]).strip(), match[3].strip()
    if rest.startswith('"'):
        try:
            items = shlex.split(rest)
        except ValueError as exc:
            return await event.reply(f"Invalid quotes: {exc}")
    else:
        items = split_songs(rest)
    if len(name.encode()) > 32:
        return await event.reply("Playlist name maximum 32 bytes.")
    data = _load_playlists()
    old = data.get(name.casefold())
    songs = list(old["items"]) if old else []
    seen = {x.casefold() for x in songs}
    new = []
    for item in items:
        if item.casefold() not in seen:
            seen.add(item.casefold())
            new.append(item)
    if not new:
        return await event.reply("Ye gaane playlist mein pehle se hain.")
    if len(songs) + len(new) > 100:
        return await event.reply("Ek playlist mein maximum 100 songs.")
    if old:
        old["items"] = songs + new
    else:
        data[name.casefold()] = {"name": name, "items": new, "created_at": int(time.time()),
                                 "created_by": _actor_name(await event.get_sender())}
    _save_playlists(data)
    await event.reply(f"{em('ok')} {name}: +{len(new)} songs, total {len(songs) + len(new)}")


def _clean_name(text):
    return text.strip().strip('"“”').strip()


async def _delplay(event, raw):
    if not await is_admin(event):
        return await event.reply("Sirf admin.")
    words = raw.replace(",", " ").split()
    numbers = set()
    while words and words[-1].isdecimal():
        numbers.add(int(words.pop()))
    name = _clean_name(" ".join(words))
    data = _load_playlists()
    item = data.get(name.casefold())
    if not item or not numbers:
        return await event.reply("Usage: /delplay Xirus 2")
    songs = item["items"]
    if any(not 1 <= n <= len(songs) for n in numbers):
        return await event.reply(f"Galat number. Is playlist mein {len(songs)} songs hain.")
    item["items"] = [x for i, x in enumerate(songs, 1) if i not in numbers]
    if not item["items"]:
        del data[name.casefold()]
    _save_playlists(data)
    await event.reply(f"{em('ok')} Delete ho gaya.")


async def _delplaylist(event, raw):
    if not await is_admin(event):
        return await event.reply("Sirf admin.")
    data = _load_playlists()
    item = data.pop(_clean_name(raw).casefold(), None)
    if not item:
        return await event.reply("Playlist nahi mili. /playlist se naam dekho.")
    _save_playlists(data)
    await event.reply(f"{em('ok')} Playlist delete ho gayi: {item['name']}")


def _pl_token(name):
    return base64.urlsafe_b64encode(name.encode()).decode().rstrip("=")


def _pl_name(token):
    return base64.urlsafe_b64decode(token + "=" * (-len(token) % 4)).decode()


async def _show_playlists(event):
    global premium_on
    data = _load_playlists()
    if not data:
        return await event.reply("Abhi koi saved playlist nahi hai.")
    for item in data.values():
        token = _pl_token(item["name"])
        text = (f"{em('music')} {stylize(item['name'])}\n\nSongs: {len(item['items'])}\n"
                f"Created by: {item.get('created_by', 'Unknown')}")

        def keys_():
            return [[button("queue", "View Songs", f"plv:{token}", "primary"),
                     button("resume", "Play", f"plp:{token}", "success")]]

        try:
            await event.reply(text, buttons=keys_())
        except errors.RPCError as ex:
            print("Premium emoji reject:", ex)
            was, premium_on = premium_on, False
            try:
                await event.reply(text, buttons=keys_())
            finally:
                premium_on = was


async def _playlist_callback(event):
    item = _load_playlists().get(_pl_name(event.data.decode().split(":", 1)[1]).casefold())
    if not item:
        return await event.answer("Playlist nahi mili.", alert=True)
    await event.answer()
    songs = "\n".join(f"{i}. {s}" for i, s in enumerate(item["items"], 1))
    await event.respond(f"📀 {item['name']}\n\n{songs}"[:4000])


# ---------- /music /vmusic ----------
async def download_file(query, video, folder):
    if shutil.disk_usage(folder).free < 600 * 1024 * 1024:
        raise ValueError("Server par jagah kam hai.")
    if not LINK_RE.match(query):
        query = f"ytsearch1:{query}"
    busy = active_chat is not None
    height = 480 if busy else 720
    cmd = [sys.executable, "-m", "yt_dlp", "--ignore-config", "--no-playlist", "--no-cache-dir",
           "--quiet", "--no-warnings", "--socket-timeout", "20", "--retries", "3",
           "--concurrent-fragments", "1", "--max-filesize", "200M",
           "--match-filter", f"!is_live & duration<=?{MAX_SEND_SECONDS}",
           "-o", str(folder / "%(id)s.%(ext)s"), "--no-simulate",
           "--print", "after_move:%(.{title,duration,width,height,uploader,filepath})j"]
    if busy:
        cmd += ["--limit-rate", "2M"]
    if video:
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
        try:
            Path(f"/proc/{proc.pid}/oom_score_adj").write_text("800")
        except OSError:
            pass
        try:
            out, err = await asyncio.wait_for(
                proc.communicate(), max(1, deadline - asyncio.get_running_loop().time()))
        except asyncio.TimeoutError:
            raise ValueError("Download mein bahut time laga.")
        finally:
            if proc.returncode is None:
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
            raise ValueError("Nahi bhej sakta: live, bahut lamba ya 200MB se bada.")
        if proc.returncode < 0:
            raise ValueError("Server ki RAM kam padi.")
        error = err.decode(errors="replace").strip()[-250:] or error
    raise ValueError(error)


async def _send_media(event, query, video):
    global send_pending
    if not query:
        return await event.reply("Usage: /music ya /vmusic gaane ka naam")
    if send_pending >= MAX_SEND_PENDING:
        return await event.reply("Abhi bahut requests hain, thodi der baad try karo.")
    status = await event.reply(f"{em('search')} Downloading, please wait...")
    send_pending += 1
    folder = DOWNLOADS / f"send_{event.chat_id}_{event.id}"
    try:
        if active_chat is not None:
            await status.edit("VC mein song chal raha hai. Song off hone ke baad downloading hogi.")
            deadline = asyncio.get_running_loop().time() + SEND_WAIT_LIMIT
            while active_chat is not None:
                if asyncio.get_running_loop().time() > deadline:
                    raise ValueError("VC abhi bhi busy hai, baad mein try karo.")
                await asyncio.sleep(5)
        async with send_slots:
            folder.mkdir(parents=True, exist_ok=True)
            info, path = await download_file(query, video, folder)
            title, duration = info.get("title", "Unknown"), int(info.get("duration") or 0)
            if video:
                attr = DocumentAttributeVideo(duration=duration, w=int(info.get("width") or 1280),
                                              h=int(info.get("height") or 720), supports_streaming=True)
            else:
                attr = DocumentAttributeAudio(duration=duration, title=title[:60],
                                              performer=info.get("uploader") or "YouTube")
            await bot.send_file(event.chat_id, path, reply_to=event.id, attributes=[attr],
                                supports_streaming=video,
                                caption=f"{em('music')} {title[:200]}\n{em('brand')} {BRAND}")
        await status.delete()
    except Exception as ex:
        print("Send media:", ex)
        await status.edit(oops(ex))
    finally:
        send_pending -= 1
        shutil.rmtree(folder, ignore_errors=True)


# ---------- call events ----------
async def on_stream_end(_, update):
    chat_id = update.chat_id
    if update.stream_type != StreamEnded.Type.AUDIO or active_chat != chat_id:
        return
    async with lock(chat_id):
        queue = queues.get(chat_id)
        if chat_id in loops and queue:
            try:
                await start_stream(chat_id, queue[0])
                await send_card(chat_id, queue[0])
            except Exception as exc:
                print("Loop recovery:", exc)
                await play_next(chat_id)
        else:
            await play_next(chat_id)


async def _recover_group(chat_id):
    global active_chat
    await asyncio.sleep(2)
    for attempt in range(2):
        if active_chat != chat_id or not queues.get(chat_id):
            return
        try:
            await ensure_assistant(chat_id)
            await start_stream(chat_id, queues[chat_id][0])
            await send_card(chat_id, queues[chat_id][0])
            return
        except Exception as exc:
            print("Auto recovery:", exc)
            await asyncio.sleep(3)
    if active_chat == chat_id:
        active_chat = None
        if chat_id not in waiting_groups:
            waiting_groups.append(chat_id)
        await _schedule_next_group()


async def on_call_closed(_, update):
    chat_id = update.chat_id
    if chat_id in intentional_leaves:
        intentional_leaves.discard(chat_id)
        return
    if active_chat == chat_id:
        stop_progress(chat_id)
        spawn(_recover_group(chat_id))


# ================= XIRUS ADD-ON =================
import asyncio
import io
import unicodedata
import zipfile
import json
import random
import re
import secrets
import textwrap
import time
import urllib.request

import sys
core = sys.modules[__name__]
old_command, old_playlist, old_stream_end = on_command, _playlist_callback, on_stream_end

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
from telethon import Button, TelegramClient, errors, events, utils
from telethon.tl.functions.bots import SetBotCommandsRequest
from telethon.tl.types import BotCommand, BotCommandScopeDefault, InputMessageEntityMentionName
from yt_dlp import YoutubeDL

SETTINGS_FILE = core.DATA / "settings.json"
STATS_FILE = core.DATA / "stats.json"
DEFAULTS = {"autoplay": False, "play_mode": "all", "del_cmd": False,
            "del_ctrl": False, "banned": []}

cards: dict[int, object] = {}       # chat_id -> player message
volumes: dict[int, int] = {}
history: dict[int, list] = {}       # autoplay repeat na kare
searches: dict[str, tuple] = {}
tagging: set[int] = set()


# ---------------- storage ----------------
def load(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {}


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False))
    tmp.replace(path)


def cfg(chat_id):
    return {**DEFAULTS, **load(SETTINGS_FILE).get(str(chat_id), {})}


def set_cfg(chat_id, key, value):
    data = load(SETTINGS_FILE)
    data.setdefault(str(chat_id), {})[key] = value
    save(SETTINGS_FILE, data)


def norm(title):
    title = re.sub(r"\(.*?\)|\[.*?\]", " ", title.casefold())
    return " ".join(re.sub(r"[^\w\s]", " ", title).split())


async def can_play(event):
    return cfg(event.chat_id)["play_mode"] == "all" or await core.is_admin(event)


def banned(event):
    return (event.sender_id in cfg(event.chat_id)["banned"]
            and not core.is_bot_admin(event.sender_id))


# ---------------- poster ----------------
FONT_URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/poppins/Poppins-{}.ttf"


def font(size, weight="Bold"):
    path = core.DATA / f"Poppins-{weight}.ttf"
    try:
        if not path.exists():
            path.write_bytes(urllib.request.urlopen(FONT_URL.format(weight), timeout=10).read())
        return ImageFont.truetype(str(path), size)
    except Exception as ex:
        print("Font:", ex)
        return ImageFont.load_default(size)


def thumb_image(url):
    raw = urllib.request.urlopen(url, timeout=8).read()
    return Image.open(io.BytesIO(raw)).convert("RGB")


def make_base(track):
    art = thumb_image(track["thumb"])
    bg = ImageOps.fit(art, (1280, 720)).filter(ImageFilter.GaussianBlur(30))
    img = Image.blend(bg, Image.new("RGB", bg.size, (8, 6, 18)), 0.62).convert("RGBA")
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    colors = random.choice([((255, 20, 147), (80, 220, 255)), ((150, 80, 255), (255, 170, 60)),
                            ((0, 230, 160), (60, 120, 255))])
    gd.ellipse((-200, 250, 450, 900), fill=colors[0] + (110,))
    gd.ellipse((850, -200, 1500, 400), fill=colors[1] + (100,))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(120)))
    panel = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle((50, 80, 1230, 640), 44, fill=(10, 8, 20, 150),
                                            outline=colors[0] + (220,), width=4)
    img = Image.alpha_composite(img, panel)
    cover = ImageOps.fit(art, (440, 440))
    mask = Image.new("L", cover.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 439, 439), 36, fill=255)
    img.paste(cover, (100, 140), mask)
    d = ImageDraw.Draw(img)
    draw_caps(d, 590, 190, "Now Playing", 34, colors[1])
    y = 215
    for line in textwrap.wrap(clean(track["title"]), 20)[:3]:
        draw_caps(d, 590, y + 44, line, 48, "white")
        y += 66
    draw_caps(d, 590, 468, f"Requested by {track.get('by', '-')}"[:34], 30, (205, 200, 220), "Medium")
    draw_caps(d, 590, 614, core.POSTER_BRAND, 28, (170, 165, 190), "Medium")
    track["accent"] = colors[0]
    return img.convert("RGB")


def make_thumb(track, elapsed=0):
    if "base" not in track:
        track["base"] = make_base(track)
    img = track["base"].copy()
    d = ImageDraw.Draw(img)
    total = max(track.get("duration", 0), 1)
    x = 590 + int(580 * min(max(elapsed / total, 0), 1))
    d.rounded_rectangle((590, 512, 1170, 522), 5, fill=(110, 105, 130))
    d.rounded_rectangle((590, 512, max(x, 600), 522), 5, fill=track["accent"])
    d.ellipse((x - 13, 504, x + 13, 530), fill="white")
    small = font(24, "Medium")
    d.text((590, 540), core.clock(elapsed), font=small, fill="white")
    d.text((1170, 540), core.clock(total), font=small, fill="white", anchor="ra")
    out = io.BytesIO()
    img.save(out, "JPEG", quality=90)
    out.seek(0)
    out.name = "card.jpg"
    return out


# ---------------- player ----------------
def keys(track, menu=None):
    if menu:
        track["menu"] = menu
    colors = track.setdefault("colors", random.choices(["primary", "success", "danger"], k=14))
    b = lambda slot, label, data, n: core.button(slot, label, f"x:{data}", colors[n])
    if track.get("menu") == "vol":
        return [[b("music", "Volume -", "down", 0), b("music", "Volume +", "up", 1)],
                [b("queue", "Back to Music", "back", 2)]]
    return [[b("time", "-30s", "b30", 0), b("time", "-10s", "b10", 1),
             b("time", "+10s", "f10", 2), b("time", "+30s", "f30", 3)],
            [b("pause", "Pause", "pause", 4), b("resume", "Resume", "resume", 5),
             b("skip", "Next", "next", 6)],
            [b("loop", "Loop", "loop", 7), b("shuffle", "Shuffle", "shuffle", 8),
             b("stop", "Stop", "stop", 9)],
            [b("queue", "Queue", "queue", 10), b("music", "Volume", "vol", 11)]]


async def position(chat_id, track):
    try:
        return track.get("offset", 0) + int(await core.calls.time(chat_id))
    except Exception:
        return track.get("offset", 0)


async def start_stream(chat_id, track):
    offset = track.get("offset", 0)
    stream = core.MediaStream(
        track["path"],
        audio_parameters=core.AudioQuality.HIGH,
        video_parameters=core.VideoQuality.SD_480p,
        video_flags=(core.MediaStream.Flags.AUTO_DETECT if track["video"]
                     else core.MediaStream.Flags.IGNORE),
        ffmpeg_parameters=f"-ss {offset}" if offset else None)
    core.intentional_leaves.discard(chat_id)
    await core.calls.play(chat_id, stream, config=core.GroupCallConfig(auto_start=False))
    core.spawn(unmute_assistant(chat_id))
    size = core.os.path.getsize(track["path"]) if core.os.path.exists(track["path"]) else 0
    print(f"PLAY: {track['title'][:40]} | file {size // 1024} KB | {track['duration']}s")
    core.spawn(check_playing(chat_id, track))


async def check_playing(chat_id, track):
    await asyncio.sleep(8)
    queue = core.queues.get(chat_id)
    if queue and queue[0] is track and chat_id not in core.paused:
        played = await position(chat_id, track) - track.get("offset", 0)
        print(f"CHECK: 8s baad stream {played}s chala")


async def unmute_assistant(chat_id):
    try:
        await core.calls.unmute(chat_id)
        if chat_id in volumes:
            await core.calls.change_volume_call(chat_id, volumes[chat_id])
    except Exception as ex:
        print("Unmute/volume:", ex)


async def retire_card(chat_id):
    message = cards.pop(chat_id, None)
    if not message:
        return
    try:
        if cfg(chat_id)["del_ctrl"]:
            await message.delete()
        else:
            await message.edit(buttons=None)
    except Exception as ex:
        print("Card:", ex)


def record(chat_id, track):
    if track.get("by") == "Autoplay":
        return
    data = load(STATS_FILE)
    stat = data.setdefault(str(chat_id), {"songs": {}, "users": {}})
    for key, name in (("songs", track["title"]), ("users", track.get("by", "-"))):
        stat[key][name] = stat[key].get(name, 0) + 1
    save(STATS_FILE, data)


async def send_card(chat_id, track):
    core.stop_progress(chat_id)
    await retire_card(chat_id)
    if not track.get("counted"):
        track["counted"] = True
        record(chat_id, track)
        history[chat_id] = (history.get(chat_id, []) + [norm(track["title"])])[-40:]
    track.pop("colors", None)
    track.pop("menu", None)
    text = core.card_text(track, "Now Playing", chat_id)
    try:
        photo = await asyncio.to_thread(make_thumb, track, track.get("offset", 0))
    except Exception as ex:
        print("Thumbnail:", ex)
        photo = None

    async def post():
        if photo:
            photo.seek(0)
            return await core.bot.send_file(chat_id, photo, caption=text, buttons=keys(track))
        return await core.bot.send_message(chat_id, text, buttons=keys(track))

    try:
        message = await post()
    except errors.RPCError as ex:
        print("Premium emoji reject:", ex)
        was, core.premium_on = core.premium_on, False
        try:
            message = await post()
        finally:
            core.premium_on = was
    cards[chat_id] = message
    core.spawn(watch_end(chat_id, track))
    if photo:
        core.updaters[chat_id] = core.spawn(progress(chat_id, track, message))


async def progress(chat_id, track, message):
    while core.queues.get(chat_id) and core.queues[chat_id][0] is track:
        await asyncio.sleep(core.PROGRESS_INTERVAL)
        if chat_id in core.paused:
            continue
        if not core.queues.get(chat_id) or core.queues[chat_id][0] is not track:
            break
        try:
            photo = await asyncio.to_thread(make_thumb, track, await position(chat_id, track))
            await message.edit(core.card_text(track, "Now Playing", chat_id), file=photo,
                               buttons=keys(track))
        except errors.FloodWaitError as ex:
            await asyncio.sleep(ex.seconds)
        except errors.MessageNotModifiedError:
            pass
        except Exception as ex:
            print("Progress:", ex)


async def seek(chat_id, delta=None):
    """delta=None matlab shuru se."""
    queue = core.queues.get(chat_id)
    if not queue or core.active_chat != chat_id:
        return "Kuch chal nahi raha."
    async with core.lock(chat_id):
        track = queue[0]
        new = 0 if delta is None else max(0, await position(chat_id, track) + delta)
        if track["duration"] and new >= track["duration"]:
            return "Gaana itna lamba nahi hai."
        track["offset"] = new
        await start_stream(chat_id, track)
        core.paused.discard(chat_id)
    return f"Position: {core.clock(new)}"


# ---------------- autoplay ----------------
def flat(url, limit):
    opts = {"quiet": True, "no_warnings": True, "extract_flat": True,
            "playlistend": limit, "socket_timeout": 12}
    with YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
    return [e for e in info.get("entries", []) if e and e.get("id") and e.get("title")]


async def autoplay_track(chat_id, last):
    try:
        mix = f"https://www.youtube.com/watch?v={last['id']}&list=RD{last['id']}"
        entries = await asyncio.to_thread(flat, mix, 25)
    except Exception as ex:
        print("Autoplay mix:", ex)
        return None
    used = set(history.get(chat_id, [])) | {norm(last["title"])}
    picks = [e for e in entries if norm(e["title"]) not in used
             and (e.get("duration") or 0) <= core.MAX_DURATION]
    for start in range(0, min(len(picks), 6), 2):          # do-do ek saath
        results = await asyncio.gather(*[
            asyncio.to_thread(core.fetch, f"https://www.youtube.com/watch?v={e['id']}", False)
            for e in picks[start:start + 2]], return_exceptions=True)
        good = [r for r in results if isinstance(r, dict)]
        if good:
            core.cleanup(good[1:])
            good[0]["by"] = "Autoplay"
            return good[0]
        print("Autoplay fetch:", results)
    return None


async def watch_end(chat_id, track):
    """Gaana khatam hone se pehle agla autoplay gaana fetch karke queue mein rakho."""
    while core.queues.get(chat_id) and core.queues[chat_id][0] is track:
        await asyncio.sleep(5)
        queue = core.queues.get(chat_id)
        if (not queue or queue[0] is not track or len(queue) > 1 or "next_task" in track
                or chat_id in core.loops or core.waiting_groups or not cfg(chat_id)["autoplay"]
                or track["duration"] - await position(chat_id, track) > 45):
            continue
        track["next_task"] = core.spawn(autoplay_track(chat_id, track))
        found = await track["next_task"]
        if found and core.queues.get(chat_id) == [track]:
            core.queues[chat_id].append(found)


async def play_next(chat_id):
    queue = core.queues.get(chat_id, [])
    finished = queue.pop(0) if queue else None
    if finished:
        core.cleanup([finished])
    if not queue and finished and cfg(chat_id)["autoplay"] and not core.waiting_groups:
        generation = core.stops.get(chat_id, 0)
        task = finished.get("next_task")
        track = (await task) if task else None
        if not track:
            track = await autoplay_track(chat_id, finished)
        if core.stops.get(chat_id, 0) != generation:
            return
        if track and not queue:
            queue = core.queues.setdefault(chat_id, [])
            queue.append(track)
    if queue:
        queue[0]["offset"] = 0
        try:
            await start_stream(chat_id, queue[0])
            core.spawn(send_card(chat_id, queue[0]))
            return
        except Exception as ex:
            print("Next track:", ex)
            return await play_next(chat_id)
    await leave(chat_id, keep_loop=True)


async def leave(chat_id, keep_loop=False):
    core.stop_progress(chat_id)
    if not keep_loop:
        core.loops.discard(chat_id)
    core.intentional_leaves.add(chat_id)
    try:
        await core.calls.leave_call(chat_id)
    except Exception:
        pass
    await retire_card(chat_id)
    await core._release_group(chat_id, clear=True)


async def on_stream_end(client, update):
    if update.stream_type != core.StreamEnded.Type.AUDIO:
        return
    queue = core.queues.get(update.chat_id)
    if queue:
        print(f"END: {await position(update.chat_id, queue[0])}s / {queue[0]['duration']}s")
        queue[0]["offset"] = 0
    await old_stream_end(client, update)


# ---------------- queue (duplicate title block) ----------------
async def queue_track(event, cmd, query, status):
    chat_id = event.chat_id
    generation = core.stops.get(chat_id, 0)
    duplicate = lambda title: any(norm(t["title"]) == norm(title)
                                  for t in core.queues.get(chat_id, []))
    try:
        meta = await asyncio.to_thread(core.search, query)
        if duplicate(meta["title"]):
            if status:
                await status.edit(f"Ye gaana queue mein pehle se hai:\n{meta['title']}")
            return None
        await core.ensure_assistant(chat_id)
        async with core.download_slots:
            track = await asyncio.to_thread(
                core.fetch, f"https://www.youtube.com/watch?v={meta['id']}", cmd == "vplay")
        track["by"] = core._actor_name(await event.get_sender())
        async with core.lock(chat_id):
            queue = core.queues.setdefault(chat_id, [])
            waiting = [t for t in queue[1:] if t.get("by") == "Autoplay"]
            for t in waiting:
                queue.remove(t)
            core.cleanup(waiting)
            if (core.stops.get(chat_id, 0) != generation or duplicate(track["title"])
                    or len(queue) >= core.MAX_QUEUE):
                core.cleanup([track])
                if status:
                    await status.edit("Add nahi hua (stop, duplicate ya queue full).")
                return None
            queue.append(track)
            number = len(queue)
        if await core._start_or_wait(chat_id):
            if status:
                await status.delete()
        elif status:
            where = "Queue" if core.active_chat == chat_id else "Waiting queue"
            await status.edit(f"{where} mein add hua #{number}\n{track['title']}")
        return track
    except Exception as ex:
        core.joined_chats.discard(chat_id)
        error = ("Pehle group mein voice chat start karo."
                 if isinstance(ex, core.exceptions.NoActiveGroupCall) else core.oops(ex))
        print("Queue:", ex)
        if status:
            await status.edit(error)
        return None


async def cmd_queue(event):
    queue = core.queues.get(event.chat_id, [])
    if not queue:
        return await event.reply("Queue khali hai.")
    total = sum(t["duration"] for t in queue)
    if core.active_chat == event.chat_id:
        total -= min(await position(event.chat_id, queue[0]), queue[0]["duration"])
    lines = "\n".join(f"{i}. {t['title'][:60]} ({core.clock(t['duration'])})"
                      for i, t in enumerate(queue, 1))
    await event.reply(f"Queue\n\n{lines}\n\nTotal queue time: {core.clock(total)}"[:4000])


# ---------------- settings ----------------
def settings_panel(chat_id):
    c = cfg(chat_id)
    on = lambda v: "ON" if v else "OFF"
    rows = [("autoplay", f"Autoplay: {on(c['autoplay'])}"),
            ("play_mode", "Play: " + ("Everyone" if c["play_mode"] == "all" else "Admin")),
            ("del_cmd", f"Command auto delete: {on(c['del_cmd'])}"),
            ("del_ctrl", f"Player msg auto delete: {on(c['del_ctrl'])}")]
    return "Settings", [[btn(label, f"s:{key}")] for key, label in rows]


# ---------------- search / import / stats / tag ----------------
_UNSTYLE = str.maketrans("ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀꜱᴛᴜᴠᴡʏᴢ", "abcdefghijklmnopqrstuvwyz")


def clean(text):
    """Font jo letters/emoji nahi bana sakta unhe normal karo ya hatao."""
    text = unicodedata.normalize("NFKC", str(text).translate(_UNSTYLE))
    return "".join(c for c in text if ord(c) < 0x2500 and unicodedata.category(c) not in ("So", "Cn"))


def draw_caps(d, x, y, text, size, fill, weight="Bold"):
    """Image mein bhi wahi style: bade capital + chhote small caps."""
    text = clean(text)
    if not text.isascii():
        d.text((x, y), text, font=font(size, weight), fill=fill, anchor="ls")
        return
    for ch in text:
        f = font(int(size * 0.76) if ch.islower() else size, weight)
        d.text((x, y), ch.upper(), font=f, fill=fill, anchor="ls")
        x += d.textlength(ch.upper(), font=f)


def search_thumb(video_id):
    try:
        return thumb_image(f"https://i.ytimg.com/vi/{video_id}/maxresdefault.jpg")
    except Exception:
        return thumb_image(f"https://i.ytimg.com/vi/{video_id}/mqdefault.jpg")


def collage(entries):
    w, h, gap = 620, 349, 14                      # har thumbnail same 16:9 size
    rows = (len(entries) + 1) // 2
    sheet = Image.new("RGB", (w * 2 + gap * 3, rows * (h + gap) + gap), (12, 10, 22))
    colors = [(255, 20, 147), (80, 160, 255), (0, 200, 140), (150, 80, 255), (255, 150, 40)]
    for i, e in enumerate(entries):
        try:
            tile = ImageOps.fit(search_thumb(e["id"]), (w, h)).convert("RGBA")
        except Exception:
            tile = Image.new("RGBA", (w, h), (40, 36, 60, 255))
        shade = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(shade).rectangle((0, h - 70, w, h), fill=(0, 0, 0, 185))
        tile = Image.alpha_composite(tile, shade)
        d = ImageDraw.Draw(tile)
        d.ellipse((14, 14, 94, 94), fill=colors[i % 5], outline="white", width=4)
        d.text((54, 54), str(i + 1), font=font(40), fill="white", anchor="mm")
        title = e["title"]
        draw_caps(d, 18, h - 24, title[:30] + ("..." if len(title) > 30 else ""), 30, "white")
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), 24, fill=255)
        sheet.paste(tile, (gap + (i % 2) * (w + gap), gap + (i // 2) * (h + gap)), mask)
    out = io.BytesIO()
    sheet.save(out, "JPEG", quality=92)
    out.seek(0)
    out.name = "search.jpg"
    return out


async def cmd_search(event, query):
    if not query:
        return await event.reply("Aise likho: /search ishq")
    status = await event.reply("Search ho raha hai...")
    try:
        entries = await asyncio.to_thread(flat, f"ytsearch10:{query}", 10)
        if not entries:
            raise ValueError("Kuch nahi mila.")
        photo = await asyncio.to_thread(collage, entries)
        token = secrets.token_hex(4)
        searches[token] = (event.sender_id, entries, time.time())
        for old in [k for k, v in searches.items() if time.time() - v[2] > 600]:
            del searches[old]
        buttons = [btn(str(i + 1), f"q:{token}:{i}") for i in range(len(entries))]
        text = "\n".join(f"{i}. {e['title'][:60]}" for i, e in enumerate(entries, 1))
        await core.bot.send_file(event.chat_id, photo, caption=text[:1000],
                                 buttons=[buttons[i:i + 5] for i in range(0, len(buttons), 5)])
        await status.delete()
    except Exception as ex:
        await status.edit(core.oops(ex))


async def cmd_ytimpt(event, raw):
    match = re.match(r"(.+?)\s+(https?://\S+)$", raw)
    if not match:
        return await event.reply("Aise likho: /ytimpt PlaylistName youtube-playlist-link")
    name, url = match[1].strip().strip('"'), match[2]
    if len(name.encode()) > 32:
        return await event.reply("Naam chhota rakho (32 bytes tak).")
    status = await event.reply("Playlist import ho rahi hai...")
    try:
        entries = await asyncio.to_thread(flat, url, 100)
        data = core._load_playlists()
        item = data.get(name.casefold()) or {
            "name": name, "items": [], "created_at": int(time.time()),
            "created_by": core._actor_name(await event.get_sender())}
        seen = {norm(x) for x in item["items"]}
        added = 0
        for e in entries:
            title = e["title"]
            if title in ("[Private video]", "[Deleted video]") or norm(title) in seen:
                continue
            if len(item["items"]) >= 100:
                break
            seen.add(norm(title))
            item["items"].append(title)
            added += 1
        if not added:
            raise ValueError("Koi naya gaana nahi mila (link check karo).")
        data[name.casefold()] = item
        core._save_playlists(data)
        await status.edit(f"{item['name']}: {added} gaane add hue, total {len(item['items'])}")
    except Exception as ex:
        await status.edit(core.oops(ex))


async def cmd_stats(event):
    stat = load(STATS_FILE).get(str(event.chat_id))
    if not stat:
        return await event.reply("Abhi koi stats nahi hai.")
    stat["users"].pop("Autoplay", None)
    top = lambda d: "\n".join(f"{i}. {k[:50]} ({v})" for i, (k, v) in enumerate(
        sorted(d.items(), key=lambda x: -x[1])[:10], 1))
    await event.reply(f"Stats\n\nTop songs:\n{top(stat['songs'])}\n\nTop users:\n{top(stat['users'])}")


async def cmd_tag(event, message):
    chat_id = event.chat_id
    if chat_id in tagging:
        return await event.reply("Tag chal raha hai. /tagstop se roko.")
    tagging.add(chat_id)
    message = fancy((message or "COME IN VC")[:200])
    try:
        users = [u async for u in core.bot.iter_participants(chat_id)
                 if not u.bot and not u.deleted]
        for start in range(0, len(users), 5):
            if chat_id not in tagging:
                break
            text, entities = message + "\n", []
            for u in users[start:start + 5]:
                name = stylize(re.sub(r"[^A-Za-z0-9 ]", "", u.first_name or "").strip()[:15] or "User")
                offset = len(text.encode("utf-16-le")) // 2
                entities.append(InputMessageEntityMentionName(
                    offset, len(name.encode("utf-16-le")) // 2, utils.get_input_user(u)))
                text += name + "  "
            try:
                await core.bot.send_message(chat_id, text, formatting_entities=entities)
            except errors.FloodWaitError as ex:
                await asyncio.sleep(ex.seconds)
            await asyncio.sleep(3)
    except Exception as ex:
        print("Tag:", ex)
        await event.reply("Tag nahi ho paya. Bot ko group admin banao.")
    finally:
        tagging.discard(chat_id)


# ---------------- ban / remove ----------------
async def cmd_ban(event, target, ban):
    try:
        reply = await event.get_reply_message()
        if target:
            entity = await core.bot.get_entity(int(target) if target.isdecimal() else target)
        else:
            entity = await reply.get_sender()
        user_id = entity.id
    except Exception:
        return await event.reply("User ke message pe reply karo ya @username do.")
    if ban:
        if core.is_bot_admin(user_id):
            return await event.reply("Owner/bot admin ban nahi ho sakta.")
        try:
            if (await core.bot.get_permissions(event.chat_id, entity)).is_admin:
                return await event.reply("Group admin ban nahi ho sakta.")
        except Exception:
            pass
    users = set(cfg(event.chat_id)["banned"])
    users.add(user_id) if ban else users.discard(user_id)
    set_cfg(event.chat_id, "banned", list(users))
    await event.reply("User ban ho gaya." if ban else "User unban ho gaya.")


async def cmd_remove(event, raw):
    queue = core.queues.get(event.chat_id, [])
    if not raw.isdecimal() or not 2 <= int(raw) <= len(queue):
        return await event.reply("Aise likho: /remove 3 (chalu gaane ke liye /skip)")
    async with core.lock(event.chat_id):
        track = queue.pop(int(raw) - 1)
        core.cleanup([track])
    await event.reply(f"Hata diya: {track['title']}")


# ---------------- handlers ----------------
PLAY_CMDS = {"play", "vplay", "nowplay", "search", "ytimpt", "saveplay", "music", "vmusic"}
ADMIN_CMDS = {"replay", "remove", "ban", "unban", "tag", "tagstop"}
NEW_CMDS = ADMIN_CMDS | {"search", "ytimpt", "stats", "settings", "next"}


# ---------------- start menu ----------------
HELP = {
    "play": ("music", "Play Commands", [
        ("/play", "gaana bajao"), ("/vplay", "video bajao"), ("/search", "10 results se chuno"),
        ("/nowplay", "priority gaana"), ("/music", "audio file"), ("/vmusic", "video file")]),
    "queue": ("queue", "Queue & Playlist", [
        ("/queue", "queue dekho"), ("/remove 3", "queue se hatao"), ("/playlist", "saved playlists"),
        ("/saveplay", "playlist save"), ("/ytimpt", "YouTube playlist import"),
        ("/delplay", "playlist se gaana hatao"), ("/delplylst", "playlist delete")]),
    "admin": ("admin", "Admin Commands", [
        ("/pause", "roko"), ("/resume", "chalu karo"), ("/next", "agla gaana"), ("/replay", "shuru se"),
        ("/stop", "band karo"), ("/loop", "loop"), ("/shuffle", "shuffle"), ("/ban", "user ban"),
        ("/unban", "user unban"), ("/tag", "sabko VC bulao"), ("/tagstop", "tag roko")]),
    "extra": ("star", "Extra", [
        ("/settings", "bot settings"), ("/stats", "top gaane aur users"), ("/ping", "speed check"),
        ("/bot", "bot admin banao"), ("/botdel", "bot admin hatao")]),
}


def start_text():
    e = core.em
    return (f"{e('brand')} Welcome To Xirus Music {e('brand')}\n\n"
            f"{e('music')} Group voice chat mein gaane aur video\n"
            f"{e('star')} Autoplay, playlist aur player controls\n\n"
            f"{e('ok')} Bot ko group mein admin banao\n"
            f"{e('ok')} Voice chat start karo\n"
            f"{e('ok')} /play gaane ka naam likho\n\n"
            f"{e('queue')} Niche button se commands dekho\n\n"
            f"{e('user')} {core.BRAND}")


def start_keys():
    return [[Button.url(fancy("Add Me To Your Group"),
                        f"https://t.me/{core.BOT_USERNAME}?startgroup=true", style="success")],
            [core.button("music", "Play", "h:play", "primary"),
             core.button("queue", "Playlist", "h:queue", "primary")],
            [core.button("admin", "Admin", "h:admin", "danger"),
             core.button("star", "Extra", "h:extra", "success")]]


def banner():
    img = Image.new("RGB", (1280, 640), (12, 8, 24))
    glow = Image.new("RGB", img.size, (12, 8, 24))
    g = ImageDraw.Draw(glow)
    g.ellipse((-150, 200, 600, 900), fill=(255, 20, 147))
    g.ellipse((750, -300, 1450, 350), fill=(50, 130, 255))
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(130)), 0.7)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((70, 90, 1210, 550), 48, outline=(255, 155, 220), width=5)
    for text, size, y, color in (("Xirus Music", 120, 320, "white"),
                                 ("Voice Chat Music Player", 46, 410, (190, 220, 255)),
                                 (clean(core.POSTER_BRAND), 36, 490, (255, 170, 220))):
        width = sum(d.textlength(c.upper(), font=font(int(size * 0.76) if c.islower() else size))
                    for c in text)
        draw_caps(d, (1280 - width) / 2, y, text, size, color)
    out = io.BytesIO()
    img.save(out, "JPEG", quality=92)
    out.seek(0)
    out.name = "start.jpg"
    return out


async def cmd_start(event):
    try:
        photo = await asyncio.to_thread(banner)
        await core.bot.send_file(event.chat_id, photo, caption=start_text(),
                                 buttons=start_keys(), reply_to=event.id)
    except Exception as ex:
        print("Start menu:", ex)
        await event.reply(start_text(), buttons=start_keys())


async def on_help(event):
    if banned(event):
        return await event.answer("Aap ban ho.", alert=True)
    key = event.data.decode()[2:]
    await event.answer()
    if key not in HELP:
        return await event.edit(start_text(), buttons=start_keys())
    slot, title, commands = HELP[key]
    lines = "\n".join(f"{cmd}  »  {info}" for cmd, info in commands)
    await event.edit(f"{core.em(slot)} {title}\n\n{lines}\n\n{core.em('brand')} {core.BRAND}",
                     buttons=[[core.button("skip", "Back", "h:home", "danger")]])


async def on_command(event):
    cmd, target, query = event.pattern_match.groups()
    cmd, query = cmd.lower(), (query or "").strip()
    if target and target.lower() != core.BOT_USERNAME:
        return
    if event.is_group and banned(event):
        return
    try:
        if cmd in NEW_CMDS or cmd in PLAY_CMDS:
            if not event.is_group:
                return await event.reply("Ye command group mein use karo.")
        if cmd in PLAY_CMDS and not await can_play(event):
            return await event.reply("Abhi sirf admin play kar sakte hain.")
        if cmd in ADMIN_CMDS and not await core.is_admin(event):
            return await event.reply("Sirf admin.")
        if cmd == "settings":
            if not core.is_bot_admin(event.sender_id):
                return await event.reply("Sirf bot owner/bot admin.")
            text, buttons = settings_panel(event.chat_id)
            await event.reply(text, buttons=buttons)
        elif cmd == "search":
            await cmd_search(event, query)
        elif cmd == "ytimpt":
            await cmd_ytimpt(event, query)
        elif cmd == "stats":
            await cmd_stats(event)
        elif cmd == "replay":
            await event.reply(await seek(event.chat_id))
        elif cmd == "remove":
            await cmd_remove(event, query)
        elif cmd in ("ban", "unban"):
            await cmd_ban(event, query, cmd == "ban")
        elif cmd == "tag":
            core.spawn(cmd_tag(event, query))
        elif cmd == "tagstop":
            tagging.discard(event.chat_id)
            await event.reply("Tag band.")
        elif cmd == "next":
            if not await core.is_admin(event):
                return await event.reply("Sirf admin.")
            actor = core._actor_name(await event.get_sender())
            await event.reply(await core.control(event.chat_id, "skip", actor))
        elif cmd in ("start", "help"):
            await cmd_start(event)
        else:
            await old_command(event)
    except Exception as ex:
        print("Command:", cmd, ex)


async def on_any_command(event):
    """Setting ON ho to har /command delete. Sticker aur normal chat kabhi nahi."""
    if not (event.is_group and cfg(event.chat_id)["del_cmd"]):
        return
    if event.sticker or not (event.raw_text or "").startswith("/"):
        return
    try:
        await event.delete()
    except Exception as ex:
        print("Command delete:", ex)


async def on_player(event):
    if banned(event):
        return await event.answer("Aap ban ho.", alert=True)
    chat_id, action = event.chat_id, event.data.decode()[2:]
    queue = core.queues.get(chat_id)
    if not queue:
        return await event.answer("Kuch chal nahi raha.", alert=True)
    if action == "queue":
        await event.answer()
        return await cmd_queue(event)
    if not await core.is_admin(event):
        return await event.answer("Sirf admin.", alert=True)
    if action in ("vol", "back"):
        await event.answer()
        return await event.edit(buttons=keys(queue[0], "vol" if action == "vol" else "main"))
    try:
        if action in ("up", "down"):
            volume = volumes.get(chat_id, 100) + (20 if action == "up" else -20)
            volume = min(200, max(20, volume))
            await core.calls.change_volume_call(chat_id, volume)
            volumes[chat_id] = volume
            await event.answer(f"Volume {volume}%")
        elif action in ("b30", "b10", "f10", "f30"):
            await event.answer("Seek ho raha hai...")
            result = await seek(chat_id, {"b30": -30, "b10": -10, "f10": 10, "f30": 30}[action])
            if not result.startswith("Position"):
                await event.respond(result)
        else:
            await event.answer("OK")
            actor = core._actor_name(await event.get_sender())
            action = "skip" if action == "next" else action
            text = await core.control(chat_id, action, actor)
            if action in ("skip", "stop", "loop", "shuffle"):
                await event.respond(text)
    except Exception as ex:
        print("Player:", ex)
        await event.answer("Abhi nahi ho paya.", alert=True)


async def on_settings(event):
    if not core.is_bot_admin(event.sender_id):
        return await event.answer("Sirf bot owner/bot admin.", alert=True)
    key = event.data.decode()[2:]
    value = cfg(event.chat_id)[key]
    if key == "play_mode":
        set_cfg(event.chat_id, key, "admin" if value == "all" else "all")
    else:
        set_cfg(event.chat_id, key, not value)
    await event.answer("Saved")
    text, buttons = settings_panel(event.chat_id)
    await event.edit(text, buttons=buttons)


async def on_search_pick(event):
    _, token, index = event.data.decode().split(":")
    item = searches.get(token)
    if not item:
        return await event.answer("Search purana ho gaya.", alert=True)
    owner, entries, _ = item
    if event.sender_id != owner or banned(event) or not await can_play(event):
        return await event.answer("Ye aapke liye nahi hai.", alert=True)
    searches.pop(token, None)
    await event.answer("Loading...")
    await event.delete()
    status = await event.respond("Loading...")
    url = f"https://www.youtube.com/watch?v={entries[int(index)]['id']}"
    await queue_track(event, "play", url, status)


async def on_playlist(event):
    if banned(event):
        return await event.answer("Aap ban ho.", alert=True)
    action, token = event.data.decode().split(":", 1)
    if action == "plv":
        return await old_playlist(event)
    if not await can_play(event):
        return await event.answer("Sirf admin play kar sakte hain.", alert=True)
    if action == "plp":
        await event.answer()
        return await event.respond("Kya play karu?", buttons=[[
            btn("Play (Audio)", f"pla:{token}", "success"),
            btn("Video Play", f"plx:{token}", "primary")]])
    item = core._load_playlists().get(core._pl_name(token).casefold())
    if not item:
        return await event.answer("Playlist nahi mili.", alert=True)
    await event.answer("Queue mein add ho rahi hai...")
    await event.delete()
    core.spawn(play_playlist(event, item, "vplay" if action == "plx" else "play"))


async def play_playlist(event, item, cmd):
    added, generation = 0, core.stops.get(event.chat_id, 0)
    for query in item["items"]:
        if (core.stops.get(event.chat_id, 0) != generation
                or len(core.queues.get(event.chat_id, [])) >= core.MAX_QUEUE):
            break
        added += bool(await queue_track(event, cmd, query, None))
    await core.bot.send_message(event.chat_id, f"{item['name']}: {added} gaane add hue.")


# ---------------- login: OTP owner ke DM se ----------------
async def ask_owner(prompt):
    future = asyncio.get_running_loop().create_future()

    async def reply(event):
        if not future.done() and not event.raw_text.startswith("/"):
            future.set_result(event.raw_text.strip())
            try:
                await event.delete()
            except Exception:
                pass

    started = asyncio.Event()

    async def on_start(event):
        started.set()

    core.bot.add_event_handler(reply, events.NewMessage(incoming=True, from_users=core.OWNER_ID))
    start_filter = events.NewMessage(incoming=True, from_users=core.OWNER_ID, pattern="/start")
    core.bot.add_event_handler(on_start, start_filter)
    try:
        try:
            await core.bot.send_message(core.OWNER_ID, prompt)
        except Exception:
            print("Owner bot ko DM mein /start bhejo.")
            await asyncio.wait_for(started.wait(), 600)
            await core.bot.send_message(core.OWNER_ID, prompt)
        return await asyncio.wait_for(future, 600)
    finally:
        core.bot.remove_event_handler(reply)
        core.bot.remove_event_handler(on_start)


async def ask_code():
    print("OTP ka intezaar hai (bot DM mein bhejo)...")
    text = await ask_owner("Assistant account ka OTP bhejo.\n\nZaroori: digits ke beech dash lagao, "
                           "jaise 1-2-3-4-5. Seedha bheja to Telegram code expire kar deta hai.")
    return re.sub(r"\D", "", text)


async def ask_password():
    return await ask_owner("2FA password bhejo (message delete kar dunga).")


def start_web():
    """Sirf hosting ke port ke liye. OTP URL hata diya gaya hai."""
    port = core.os.environ.get("PORT")
    if not port:
        return
    from flask import Flask
    app = Flask(__name__)
    app.get("/")(lambda: "Bot is running")
    core.threading.Thread(target=app.run, daemon=True,
                          kwargs={"host": "0.0.0.0", "port": int(port)}).start()


async def flush_logs():
    with LOG_LOCK:
        text, LOG["pending"] = LOG["pending"], ""
    if not (LOG["on"] and text.strip()):
        return
    try:
        await core.bot.send_message(core.OWNER_ID, redact(text)[-3900:],
                                    parse_mode=None, link_preview=False)
    except Exception:          # yahan print nahi: warna logs ka loop ban jayega
        with LOG_LOCK:         # owner ne /start nahi kiya: baad mein bhejenge
            LOG["pending"] = (text + LOG["pending"])[-20000:]


async def log_sender():
    while True:
        await flush_logs()
        await asyncio.sleep(2)


DATA_FILES = ("settings.json", "stats.json", "playlists.json", "admins.json", "theme.json",
              "assistant_tl.session", "bot_tl.session")


async def on_backup(event):
    if event.sender_id != core.OWNER_ID:
        return
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name in DATA_FILES:
            if (core.DATA / name).exists():
                z.write(core.DATA / name, name)
    out.seek(0)
    out.name = "xirus_data.zip"
    await core.bot.send_file(event.chat_id, out, force_document=True,
                             caption="Backup. Ise kisi ko mat dena, isme login session hai.")


async def on_restore(event):
    if event.sender_id != core.OWNER_ID or not (event.file and str(event.file.name).endswith(".zip")):
        return
    if event.file.size > 20 * 1024 * 1024:
        return await event.reply("Zip bahut badi hai.")
    try:
        with zipfile.ZipFile(io.BytesIO(await event.download_media(bytes))) as z:
            added = []
            for name in DATA_FILES:                  # sirf yahi files li jayengi
                if name not in z.namelist():
                    continue
                if name.endswith(".session"):        # chalu session ko abhi mat chhedo
                    (core.DATA / "restore").mkdir(exist_ok=True)
                    (core.DATA / "restore" / name).write_bytes(z.read(name))
                else:
                    new = json.loads(z.read(name))
                    old = load(core.DATA / name)
                    if name == "playlists.json" or name in ("settings.json", "stats.json", "admins.json"):
                        new = {**old, **new}
                    save(core.DATA / name, new)
                added.append(name)
        core.load_theme()
        await event.reply("Data add ho gaya: " + ", ".join(added) +
                          "\nLogin session restart ke baad lagega.")
    except Exception as ex:
        await event.reply(f"Restore fail: {str(ex)[:150]}")


async def on_cookies(event):
    if event.sender_id != core.OWNER_ID or str(event.file.name).lower() != "cookies.txt":
        return
    data = await event.download_media(bytes)
    if len(data) > 1024 * 1024 or b"youtube.com" not in data:
        return await event.reply("Ye YouTube ki cookies.txt nahi lag rahi.")
    core.COOKIES.write_bytes(data)
    core.LAST_GOOD.clear()
    await event.delete()
    await core.bot.send_message(event.chat_id, "Cookies save ho gayi. Ab gaana try karo.")


async def on_logs(event):
    if event.sender_id != core.OWNER_ID:
        return
    mode = event.pattern_match.group(1)
    if mode:
        LOG["on"] = mode.lower() == "on"
        return await event.reply(f"Live logs {mode.lower()}.", parse_mode=None)
    out = io.BytesIO(redact(LOG["all"]).encode())
    out.name = "bot_logs.txt"
    await core.bot.send_file(event.chat_id, out, parse_mode=None)


async def guarded():
    try:
        await main()
    except Exception:
        import traceback
        traceback.print_exc()
        if core.bot and core.bot.is_connected():
            await flush_logs()
        raise


async def main():
    events.CallbackQuery.Event.answer = _fancy_answer
    if not core.OWNER_ID:
        raise SystemExit("bot.py mein OWNER_ID bharo.")
    if not (core.shutil.which("ffmpeg") and core.shutil.which("ffprobe")):
        import static_ffmpeg
        static_ffmpeg.add_paths()
    core.DATA.mkdir(exist_ok=True)
    for pending in (core.DATA / "restore").glob("*.session"):
        pending.replace(core.DATA / pending.name)
    core.shutil.rmtree(core.DOWNLOADS, ignore_errors=True)
    core.DOWNLOADS.mkdir(exist_ok=True)
    start_web()

    core.bot = TelegramClient(str(core.DATA / "bot_tl"), core.API_ID, core.API_HASH,
                              flood_sleep_threshold=60)
    await core.bot.start(bot_token=core.BOT_TOKEN)
    core.BOT_USERNAME = (await core.bot.get_me()).username.lower()
    core.load_theme()
    core.bot.parse_mode = core.Premium
    core.bot.add_event_handler(on_logs, events.NewMessage(
        incoming=True, func=lambda e: e.is_private, pattern=r"(?i)^/logs?(?:\s+(on|off))?$"))
    core.spawn(log_sender())
    core.bot.add_event_handler(on_backup, events.NewMessage(
        incoming=True, func=lambda e: e.is_private, pattern=r"(?i)^/backup$"))
    core.bot.add_event_handler(on_restore, events.NewMessage(
        incoming=True, func=lambda e: e.is_private and bool(e.document)))
    print("Bot login ho gaya. Ab assistant account check ho raha hai...")

    core.user = TelegramClient(str(core.DATA / "assistant_tl"), core.API_ID, core.API_HASH,
                               flood_sleep_threshold=60)
    await core.user.connect()
    if not await core.user.is_user_authorized():
        print("Assistant login nahi hai. OTP bheja ja raha hai...")
        await core.user.start(phone=core.PHONE, code_callback=ask_code, password=ask_password)
        await core.bot.send_message(core.OWNER_ID, "Login successful. Bot ready hai.")

    print("Assistant login OK.")
    core.calls = core.PyTgCalls(core.user)
    try:
        names = ("play vplay search music vmusic nowplay queue replay next remove stats "
                 "playlist saveplay ytimpt delplay delplylst pause resume skip stop loop "
                 "shuffle settings ban unban tag tagstop help").split()
        await core.bot(SetBotCommandsRequest(BotCommandScopeDefault(), "",
                                             [BotCommand(n, fancy(n.title())) for n in names]))
    except Exception as ex:
        print("Menu:", ex)

    add = core.bot.add_event_handler
    add(on_command, events.NewMessage(
        incoming=True,
        pattern=r"(?is)^/(start|help|play|vplay|music|vmusic|nowplay|queue|saveplay|playlist|"
                r"delplaylist|delplylst|delplay|pause|resume|skip|stop|loop|shuffle|ping|id|"
                r"admin|botdel|bot|search|ytimpt|stats|settings|replay|remove|unban|ban|"
                r"tagstop|tag|next)(?![a-z])(?:@(\w+))?(?:\s+(.*))?$"))
    add(on_any_command, events.NewMessage(incoming=True, pattern=r"^/"))
    add(on_cookies, events.NewMessage(
        incoming=True, func=lambda e: e.is_private and bool(e.document)))
    add(on_player, events.CallbackQuery(pattern=rb"^x:"))
    add(on_help, events.CallbackQuery(pattern=rb"^h:"))
    add(on_settings, events.CallbackQuery(pattern=rb"^s:"))
    add(on_search_pick, events.CallbackQuery(pattern=rb"^q:"))
    add(on_playlist, events.CallbackQuery(pattern=rb"^pl[vpax]:"))
    add(core.on_admin_button, events.CallbackQuery(pattern=rb"^a:(shuffle|premium|reset|test)$"))
    core.calls.on_update(core.call_filters.stream_end())(on_stream_end)
    core.calls.on_update(core.call_filters.chat_update(
        core.ChatUpdate.Status.LEFT_CALL))(core.on_call_closed)

    await core.calls.start()
    print("Bot chal raha hai.")
    await core.bot.run_until_disconnected()


# purane functions ko naye se badlo
for fn in (start_stream, send_card, play_next, leave, queue_track, cmd_queue,
           make_base, make_thumb):
    setattr(core, fn.__name__, fn)

if __name__ == "__main__":
    try:
        asyncio.run(guarded())
    except KeyboardInterrupt:
        pass
