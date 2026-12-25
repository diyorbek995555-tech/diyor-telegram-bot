import asyncio
import random
import re
import sqlite3
import time
from html import escape

from aiogram import Bot, Dispatcher, F, types
from aiogram.client.default import DefaultBotProperties
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.types import BotCommand, InlineKeyboardButton as Btn, InlineKeyboardMarkup as Kb

TOKEN = "9277226968:AAEW8OrdqtT2CY56yfNT0nBa3x7pWzT1cyo"
ADMIN_ID = 8676049727  # o'z ID raqamingiz (botga /id yuboring)

db = sqlite3.connect("mina.db")
db.execute("""CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY, name TEXT, bal INTEGER DEFAULT 1000,
    bet INTEGER DEFAULT 10, mines INTEGER DEFAULT 3, games INTEGER DEFAULT 0,
    bonus REAL DEFAULT 0, daily REAL DEFAULT 0, refs INTEGER DEFAULT 0)""")
db.execute("CREATE TABLE IF NOT EXISTS history(uid INTEGER, game TEXT, result INTEGER)")
for c in ("lang TEXT DEFAULT 'uz'", "banned INTEGER DEFAULT 0", "freecase REAL DEFAULT 0", "wheel REAL DEFAULT 0", "turnover INTEGER DEFAULT 0", "lost INTEGER DEFAULT 0", "joined REAL DEFAULT 0", "collected INTEGER DEFAULT 0"):
    try:
        db.execute(f"ALTER TABLE users ADD COLUMN {c}")
    except sqlite3.OperationalError:
        pass
db.commit()

db.execute("CREATE TABLE IF NOT EXISTS checks(code TEXT PRIMARY KEY, owner INTEGER, amount INTEGER, used INTEGER)")
db.execute("CREATE TABLE IF NOT EXISTS deps(uid INTEGER, amount INTEGER, days INTEGER, start REAL)")
db.commit()
LANGS = ("uz", "ru", "en")
# har bir matn: (o'zbek, rus, ingliz)
T = {
 "hello": ("👋 Salom! O'yin botiga xush kelibsiz. Tangalar pulga almashtirilmaydi.", "👋 Привет! Добро пожаловать. Монеты не обмениваются на деньги.", "👋 Hi! Welcome. Coins cannot be exchanged for money."),
 "menu": ("🎮 MENYU\n💰 Balans: {}\n💸 Stavka: {}\n💣 Minalar: {}", "🎮 МЕНЮ\n💰 Баланс: {}\n💸 Ставка: {}\n💣 Мины: {}", "🎮 MENU\n💰 Balance: {}\n💸 Bet: {}\n💣 Mines: {}"),
 "games": ("🎲 O'yinlar", "🎲 Игры", "🎲 Games"),
 "set": ("⚙️ Sozlamalar", "⚙️ Настройки", "⚙️ Settings"),
 "back": ("⬅️ Orqaga", "⬅️ Назад", "⬅️ Back"),
 "mines": ("💣 Minalar", "💣 Мины", "💣 Mines"),
 "crash": ("🚀 Krash", "🚀 Краш", "🚀 Crash"),
 "how": ("Yozing: krash 50 2\n50 — stavka, 2 — 2x", "Напишите: краш 50 2\n50 — ставка, 2 — 2x", "Type: crash 50 2\n50 is the bet, 2 is 2x"),
 "win": ("🎉 Yutdingiz: {}", "🎉 Вы выиграли: {}", "🎉 You won: {}"),
 "lose": ("😔 Yutqazdingiz", "😔 Вы проиграли", "😔 You lost"),
 "bal": ("💰 Balans: {}", "💰 Баланс: {}", "💰 Balance: {}"),
 "nomoney": ("❗ Tanga yetarli emas", "❗ Недостаточно монет", "❗ Not enough coins"),
 "notyours": ("Bu sizniki emas", "Это не ваше", "This is not yours"),
 "bet": ("✏️ Stavka", "✏️ Ставка", "✏️ Bet"),
 "cnt": ("💣 Minalar soni", "💣 Число мин", "💣 Mine count"),
 "lang": ("Tilni tanlang:", "Выберите язык:", "Choose a language:"),
 "take": ("💰 Olish: {}", "💰 Забрать: {}", "💰 Cash out: {}"),
 "again": ("🔁 Yana", "🔁 Ещё", "🔁 Again"),
 "over": ("O'yin tugagan", "Игра окончена", "Game over"),
 "wait": ("⏳ {} soat {} daqiqadan keyin", "⏳ Через {} ч {} мин", "⏳ Come back in {}h {}m"),
 "gift": ("🎁 +{} tanga", "🎁 +{} монет", "🎁 +{} coins"),
 "profile": ("👤 ID: {}\n💰 {}\n🎮 O'yinlar: {}\n👥 Takliflar: {}", "👤 ID: {}\n💰 {}\n🎮 Игры: {}\n👥 Приглашения: {}", "👤 ID: {}\n💰 {}\n🎮 Games: {}\n👥 Invites: {}"),
 "empty": ("Hali o'yin yo'q", "Игр пока нет", "No games yet"),
 "ref": ("🔗 Taklif uchun ikkalangizga 500:", "🔗 По 500 вам обоим:", "🔗 500 for you both:"),
 "help": ("/play /bonus /daily /case /lottery /history /profile /top /ref /settings\nkrash 50 2", "/play /bonus /daily /case /lottery /history /profile /top /ref /settings\nкраш 50 2", "/play /bonus /daily /case /lottery /history /profile /top /ref /settings\ncrash 50 2"),
}


def t(uid, key, *a, lang=None):
    lang = lang or get(uid, "lang")
    return T[key][LANGS.index(lang)].format(*a)


dp = Dispatcher()
active = {}  # davom etayotgan mina o'yinlari

MIN_BET, MAX_BET = 10, 50_000_000
SLOT = {1: 10, 22: 10, 43: 10, 64: 20}
# o'yin: emoji, (uz, ru, en), standart tanlov, {tanlov: (qiymatlar, koeffitsiyent)}
DICE = {
    "basketball": ("🏀", ("Basketbol", "Баскетбол", "Basketball"), "gol",
                   {"gol": ({4, 5}, 2.4), "mimo": ({1, 2, 3}, 1.6)}),
    "football": ("⚽", ("Futbol", "Футбол", "Football"), "gol",
                 {"gol": ({3, 4, 5}, 1.6), "mimo": ({1, 2}, 2.4)}),
    "darts": ("🎯", ("Darts", "Дартс", "Darts"), "markaz",
              {"markaz": ({6}, 5), "qizil": ({2, 4}, 1.9), "oq": ({3, 5}, 1.9), "mimo": ({1}, 5)}),
    "bowling": ("🎳", ("Bouling", "Боулинг", "Bowling"), "strike",
                {"strike": ({6}, 5), "mimo": ({1}, 5)}),
    "dice": ("🎲", ("Kubik", "Кубик", "Dice"), "juft",
             {"juft": ({2, 4, 6}, 1.9), "toq": ({1, 3, 5}, 1.9), **{str(i): ({i}, 5) for i in range(1, 7)}}),
    "slots": ("🎰", ("Slot", "Слоты", "Slots"), "777", {"777": (set(SLOT), 0)}),
}
# tanlov so'zlari va ularning 3 tildagi nomi
CHOICES = {
    "gol": ("gol", "гол", "goal"), "mimo": ("mimo", "мимо", "miss"),
    "markaz": ("markaz", "центр", "center"), "qizil": ("qizil", "красное", "red"),
    "oq": ("oq", "белое", "white"), "strike": ("strayk", "страйк", "strike"),
    "juft": ("juft", "чет", "even"), "toq": ("toq", "нечет", "odd"),
}
ALIAS = {w: c for c, words in CHOICES.items() for w in words}
ALIAS.update({"к": "qizil", "б": "oq", "м": "mimo", "ц": "markaz", "г": "gol"})
GAMES = {"basketbol": "basketball", "futbol": "football", "bouling": "bowling", "kubik": "dice", "slot": "slots"}
for key, v in DICE.items():
    GAMES[key] = key
    for n in v[1]:
        GAMES[n.lower()] = key


def get(uid, col):
    return db.execute(f"SELECT {col} FROM users WHERE id=?", (uid,)).fetchone()[0]


def put(uid, col, val):
    db.execute(f"UPDATE users SET {col}=? WHERE id=?", (val, uid))
    db.commit()


def add(uid, amount):
    db.execute("UPDATE users SET bal=bal+? WHERE id=?", (amount, uid))
    db.commit()


def take(uid, amount):
    cur = db.execute("UPDATE users SET bal=bal-?, turnover=turnover+? WHERE id=? AND bal>=?", (amount, amount, uid, amount))
    db.commit()
    return cur.rowcount == 1


def reg(user):
    cur = db.execute("INSERT OR IGNORE INTO users(id,name) VALUES(?,?)", (user.id, user.first_name))
    db.execute("UPDATE users SET joined=? WHERE id=? AND joined=0", (time.time(), user.id))
    db.execute("UPDATE users SET name=? WHERE id=?", (user.first_name, user.id))
    db.commit()
    return cur.rowcount == 1


def log(uid, game, result):
    db.execute("INSERT INTO history VALUES(?,?,?)", (uid, game, result))
    db.execute("UPDATE users SET lost=lost+? WHERE id=?", (max(-result, 0), uid))
    db.execute("UPDATE users SET games=games+1 WHERE id=?", (uid,))
    db.commit()


# ---------- MENYU ----------
def kb(*rows):
    return Kb(inline_keyboard=[[Btn(text=x, callback_data=d) for x, d in r] for r in rows])


def menu(uid):
    fast, modes = {"uz": ("Tezkor", "Rejimlar"), "ru": ("Быстрые", "Режимы"), "en": ("Fast", "Modes")}[get(uid, "lang")]
    return kb([(v[0], f"dice:{uid}:{k}") for k, v in DICE.items()],
              [("🚀 " + fast, f"crash:{uid}"), (modes + " 💣", f"new:{uid}")],
              [(t(uid, "games"), f"games:{uid}"), (t(uid, "set"), f"settings:{uid}")],
              [(t(uid, "bet"), f"bets:{uid}")])


def games_menu(uid):
    i = LANGS.index(get(uid, "lang"))
    btns = [(f"{v[0]} {v[1][i]}", f"info:{uid}:{k}") for k, v in DICE.items()]
    return kb(*[btns[n:n + 2] for n in range(0, len(btns), 2)],
              [(t(uid, "mines"), f"new:{uid}"), (t(uid, "crash"), f"crash:{uid}")],
              [(t(uid, "back"), f"home:{uid}")])


def settings_menu(uid):
    return kb([("🇺🇿 O'zbek", f"set:{uid}:lang:uz"), ("🇷🇺 Русский", f"set:{uid}:lang:ru"),
               ("🇬🇧 English", f"set:{uid}:lang:en")],
              [(t(uid, "bet"), f"bets:{uid}"), (t(uid, "cnt"), f"cnt:{uid}")],
              [(t(uid, "back"), f"home:{uid}")])


def menu_text(uid):
    return t(uid, "menu", get(uid, "bal"), get(uid, "bet"), get(uid, "mines"))


@dp.message(CommandStart())
async def start(m: types.Message, command: CommandObject):
    uid = m.from_user.id
    new = reg(m.from_user)
    ref = command.args
    if ref and ref.startswith("c_"):
        got = claim(ref[2:], uid)
        await m.answer(t(uid, "gift", got) if got else "🧾 ❌")
    if new and ref and ref.isdigit() and int(ref) != uid:
        ref = int(ref)
        if db.execute("SELECT 1 FROM users WHERE id=?", (ref,)).fetchone():
            add(ref, 500)
            add(uid, 500)
            db.execute("UPDATE users SET refs=refs+1 WHERE id=?", (ref,))
            db.commit()
    await m.answer(t(uid, "hello"), reply_markup=menu(uid))


@dp.message(Command("play", "game"))
async def play(m: types.Message):
    reg(m.from_user)
    await m.answer(menu_text(m.from_user.id), reply_markup=menu(m.from_user.id))


def who(user):
    return f'<a href="tg://user?id={user.id}">{escape(user.first_name)}</a>'


def num(n):
    return f"{n:,}".replace(",", " ") + " 🪙"


def bonus_menu(uid):
    names = {"uz": ("Bepul 📦 keys", "G'ildirakni aylantirish 🌀", "Lotereya 💼", "🏝 Kunlik bonus"),
             "ru": ("Бесплатный 📦 Кейс", "Прокрутить колесо 🌀", "Лотерея 💼", "🏝 Ежедневный бонус"),
             "en": ("Free 📦 case", "Spin the wheel 🌀", "Lottery 💼", "🏝 Daily bonus")}[get(uid, "lang")]
    return kb(*[[(n, f"b:{uid}:{k}")] for n, k in zip(names, ("freecase", "wheel", "lottery", "daily"))])


@dp.message(F.text.regexp(r"(?i)^/?(bonus|бонус)(@\w+)?$"))
async def bonus(m: types.Message):
    reg(m.from_user)
    uid = m.from_user.id
    left = int(get(uid, "bonus") + 3600 - time.time())
    if left > 0:
        return await m.reply("🙊 <i>" + L(uid, "Bonusni olib bo'lgansiz!", "Ты уже получил свой бонус!", "You already got your bonus!")
            + f"\n⚡ {L(uid, 'Jami', 'Всего собрано', 'Total')}: {get(uid, 'collected')}\n⏳ {left // 60} m {left % 60} s\n"
            + t(uid, "bal", num(get(uid, "bal"))) + "</i>", reply_markup=bonus_menu(uid))
    amount = random.randint(100, 200)
    put(uid, "bonus", time.time())
    put(uid, "collected", get(uid, "collected") + amount)
    add(uid, amount)
    a, b = {"uz": ("sizga bonus berildi", "Quyidagi bonuslarni ham olishingiz mumkin 👇"),
            "ru": ("тебе был выдан бонус в размере", "Также ты можешь собрать следующие бонусы 👇"),
            "en": ("you received a bonus of", "You can also collect these bonuses 👇")}[get(uid, "lang")]
    await m.reply(f"🎁 <i>{who(m.from_user)}, {a}: {num(amount)}!\n•••••••••••••••••••\n"
                  f"{t(uid, 'bal', num(get(uid, 'bal')))}</i>\n<blockquote>ℹ️ {b}</blockquote>",
                  reply_markup=bonus_menu(uid))


@dp.callback_query(F.data.startswith("b:"))
async def bonus_button(c: types.CallbackQuery):
    uid = c.from_user.id
    if not owner(c):
        return await c.answer(t(uid, "notyours"), show_alert=True)
    kind = c.data.split(":")[2]
    if kind == "lottery":
        if not take(uid, 50):
            return await c.answer(t(uid, "nomoney") + " (50)", show_alert=True)
        win = 500 if random.random() < 0.08 else 0
        add(uid, win)
        log(uid, "🍀 Lottery", win - 50)
        return await c.answer(t(uid, "win", win) if win else t(uid, "lose"), show_alert=True)
    if kind == "daily":
        await c.answer()
        return await show_daily(c.message, uid, c.bot)
    wait, amount = {"freecase": (86400, random.randint(50, 300)),
                    "wheel": (43200, random.choice([25, 50, 100, 200, 500]))}[kind]
    left = int(get(uid, kind) + wait - time.time())
    if left > 0:
        return await c.answer(t(uid, "wait", left // 3600, left % 3600 // 60), show_alert=True)
    put(uid, kind, time.time())
    add(uid, amount)
    await c.answer(t(uid, "gift", amount), show_alert=True)


@dp.message(Command("top"))
async def top(m: types.Message):
    rows = db.execute("SELECT name,bal FROM users ORDER BY bal DESC LIMIT 10").fetchall()
    text = "\n".join(f"{i}. {escape(n)}: {b}" for i, (n, b) in enumerate(rows, 1))
    await m.answer("🌐 TOP 10\n" + text)


@dp.message(Command("ref"))
async def ref_link(m: types.Message, bot: Bot):
    reg(m.from_user)
    me = await bot.me()
    await m.answer(t(m.from_user.id, "ref") + "\n"
                   f"https://t.me/{me.username}?start={m.from_user.id}")


@dp.message(Command("case"))
async def case(m: types.Message):
    reg(m.from_user)
    if not take(m.from_user.id, 200):
        return await m.answer(t(m.from_user.id, "nomoney") + " (200)")
    win = random.choices([50, 100, 200, 400, 1000], [30, 30, 25, 12, 3])[0]
    add(m.from_user.id, win)
    log(m.from_user.id, "📦 Keys", win - 200)
    await m.answer("📦 " + t(m.from_user.id, "win", win))


@dp.message(Command("help"))
async def help_cmd(m: types.Message):
    reg(m.from_user)
    await m.answer(t(m.from_user.id, "help"))


def owner(c):
    return int(c.data.split(":")[1]) == c.from_user.id


# ---------- STAVKA ----------
@dp.callback_query(F.data.startswith(("bets:", "cnt:")))
async def choose(c: types.CallbackQuery):
    if not owner(c):
        return await c.answer(t(c.from_user.id, "notyours"), show_alert=True)
    bets = c.data.startswith("bets")
    col, values = ("bet", [10, 50, 100, 500]) if bets else ("mines", [1, 3, 5, 10, 16])
    row = [Btn(text=str(v), callback_data=f"set:{c.from_user.id}:{col}:{v}") for v in values]
    await c.message.edit_text(t(c.from_user.id, "bet" if bets else "cnt"),
                              reply_markup=Kb(inline_keyboard=[row]))
    await c.answer()


@dp.callback_query(F.data.startswith("set:"))
async def set_value(c: types.CallbackQuery):
    if not owner(c):
        return await c.answer(t(c.from_user.id, "notyours"), show_alert=True)
    _, _, col, v = c.data.split(":")
    put(c.from_user.id, col, v if col == "lang" else int(v))
    await c.message.edit_text(menu_text(c.from_user.id), reply_markup=menu(c.from_user.id))
    await c.answer("✅")


# ---------- O'YINLAR ----------
def parse_bet(text):
    s = text.lower().replace("k", "к")
    n = s.rstrip("к")
    return int(n) * 1000 ** (len(s) - len(n))


async def limit(m, lang):
    a, b = {"uz": ("Stavka limitdan oshdi", "Eng katta stavka"),
            "ru": ("Ставка превышает лимит", "Максимальная ставка"),
            "en": ("Bet is over the limit", "Maximum bet")}[lang]
    await m.reply(f"{who(m.from_user)}\n🚫 <b>{a}</b>\n<blockquote>ℹ️ <i>{b}: {num(MAX_BET)}</i></blockquote>")


async def play_dice(m, user, key, bet, choice, lang):
    uid = user.id
    emoji, names, default, choices = DICE[key]
    choice = choice if choice in choices else default
    bet = max(bet, MIN_BET)
    if not take(uid, bet):
        return await m.reply(t(uid, "nomoney", lang=lang))
    msg = await m.reply_dice(emoji=emoji)
    values, k = choices[choice]
    value = msg.dice.value
    if key == "slots":
        k = SLOT.get(value, 0)
    win = int(bet * k) if value in values else 0
    add(uid, win)
    log(uid, f"{emoji} {names[0]}", win - bet)
    await asyncio.sleep(4)
    i = LANGS.index(lang)
    head = ("Yutuq!" if win else "Mag'lubiyat!", "Выигрыш!" if win else "Проигрыш!", "Win!" if win else "Loss!")[i]
    stake, picked, prize = (("Stavka", "Tanlandi", "Yutuq"), ("Ставка", "Выбрано", "Выигрыш"), ("Bet", "Picked", "Prize"))[i]
    word = CHOICES[choice][i] if choice in CHOICES else choice
    await msg.reply(f"{who(user)}\n{'🥳' if win else '😣'} <b>{names[i]} · {head}</b>\n•••••••••••••••••••\n"
                    f"💸 <b>{stake}:</b> {num(bet)}\n🎲 <b>{picked}:</b> {word}\n••••••••••••\n"
                    f"💰 <b>{prize}:</b> {num(win)}\n{t(uid, 'bal', num(get(uid, 'bal')), lang=lang)}")


WORDS = "|".join(sorted(GAMES, key=len, reverse=True))


@dp.message(F.text.regexp(rf"(?i)^/?({WORDS})(@\w+)?\s+(\d{{1,9}}[kк]{{0,3}})(\s+\S+)?\s*$").as_("x"))
async def text_game(m: types.Message, x: re.Match):
    reg(m.from_user)
    word = x[1].lower()
    key = GAMES[word]
    lang = get(m.from_user.id, "lang")
    if not m.text.startswith("/"):
        if re.search("[а-я]", word):
            lang = "ru"
        elif word in ("basketbol", "futbol", "bouling", "kubik", "slot"):
            lang = "uz"
        elif word in ("basketball", "football", "bowling", "dice", "slots"):
            lang = "en"
    bet = parse_bet(x[3])
    if bet > MAX_BET:
        return await limit(m, lang)
    w = (x[4] or "").strip().lower()
    choice = ALIAS.get(w, w)
    if w and choice not in DICE[key][3]:
        return await m.reply("❓ " + " / ".join(CHOICES[c][LANGS.index(lang)] if c in CHOICES else c for c in DICE[key][3]))
    await play_dice(m, m.from_user, key, bet, choice, lang)


@dp.callback_query(F.data.startswith("dice:"))
async def dice(c: types.CallbackQuery):
    uid = c.from_user.id
    if not owner(c):
        return await c.answer(t(uid, "notyours"), show_alert=True)
    await c.answer()
    await play_dice(c.message, c.from_user, c.data.split(":")[2], get(uid, "bet"), "", get(uid, "lang"))


@dp.callback_query(F.data.startswith("info:"))
async def info(c: types.CallbackQuery):
    uid = c.from_user.id
    if not owner(c):
        return await c.answer(t(uid, "notyours"), show_alert=True)
    key = c.data.split(":")[2]
    emoji, names, default, choices = DICE[key]
    i = LANGS.index(get(uid, "lang"))
    word = lambda x: CHOICES[x][i] if x in CHOICES else x
    rates = "\n".join(f"{word(x)}: x{k}" for x, (_, k) in choices.items()) if key != "slots" else "x10 / 777: x20"
    about, start, bet, example = (
        ("natijani toping va yutuqni oling", "o'yinni boshlash uchun", "stavka", "Misol"),
        ("угадай результат и получи выигрыш", "чтобы начать игру, используй команду", "ставка", "Пример"),
        ("guess the result and win", "to start the game, use", "bet", "Example"))[i]
    await c.message.edit_text(
        f"<blockquote expandable>ℹ️ <i>{names[i]}: {about}.\n{rates}</i></blockquote>\n"
        f"🤖 <i>{who(c.from_user)}, {start}:</i>\n\n{emoji} <b>/{key} [{bet}]</b>\n\n"
        f"{example}: /{key} 100\n{example}: {names[i].lower()} 100 {word(default) if key != 'slots' else ''}",
        reply_markup=kb([(t(uid, "back"), f"games:{uid}")]))
    await c.answer()


# ---------- MINALAR ----------
def coef(mines, opened):
    k = 1.0
    for i in range(opened):
        k *= (25 - i) / (25 - mines - i)
    return round(k * 0.97, 2) if opened else 1.0


def board(uid, g, end=False):
    rows = []
    for r in range(5):
        row = []
        for i in range(r * 5, r * 5 + 5):
            if end and i in g["bombs"]:
                t = "💣"
            elif i in g["open"]:
                t = "💎"
            else:
                t = "⬜"
            row.append(Btn(text=t, callback_data=f"cell:{uid}:{g['id']}:{i}"))
        rows.append(row)
    if not end and g["open"]:
        money = int(g["bet"] * coef(g["mines"], len(g["open"])))
        rows.append([Btn(text=t(uid, "take", money), callback_data=f"cash:{uid}:{g['id']}")])
    if end:
        rows.append([Btn(text=t(uid, "again"), callback_data=f"new:{uid}")])
    return Kb(inline_keyboard=rows)


async def start_mines(m, uid, bet, mines):
    if uid in active:
        return await m.reply("💣", reply_markup=board(uid, active[uid]))
    if not take(uid, bet):
        return await m.reply(t(uid, "nomoney"))
    g = {"id": str(time.time_ns()), "bet": bet, "mines": mines,
         "bombs": set(random.sample(range(25), mines)), "open": set()}
    active[uid] = g
    await m.reply(f"💣 {mines} | 💸 {num(bet)}", reply_markup=board(uid, g))


@dp.callback_query(F.data.startswith("new:"))
async def new_game(c: types.CallbackQuery):
    uid = c.from_user.id
    if not owner(c):
        return await c.answer(t(uid, "notyours"), show_alert=True)
    await c.answer()
    await start_mines(c.message, uid, get(uid, "bet"), min(get(uid, "mines"), 16))


@dp.message(F.text.regexp(r"(?i)^/?(мины|мина|minalar|mina|mines)(@\w+)?\s+(\d{1,9}[kк]{0,3})(\s+\d{1,2})?\s*$").as_("x"))
async def text_mines(m: types.Message, x: re.Match):
    reg(m.from_user)
    uid = m.from_user.id
    bet, mines = max(parse_bet(x[3]), MIN_BET), int(x[4] or get(uid, "mines"))
    if bet > MAX_BET:
        return await limit(m, get(uid, "lang"))
    if not 1 <= mines <= 16:
        return await m.reply("💣 1 - 16")
    await start_mines(m, uid, bet, mines)


async def finish(c, g, win):
    uid = c.from_user.id
    active.pop(uid, None)
    add(uid, win)
    log(uid, "💣 Minalar", win - g["bet"])
    text = t(uid, "win", win) if win else "💥 " + t(uid, "lose")
    await c.message.edit_text(f"{text}\n" + t(uid, "bal", get(uid, "bal")), reply_markup=board(uid, g, True))


@dp.callback_query(F.data.startswith(("cell:", "cash:")))
async def move(c: types.CallbackQuery):
    if not owner(c):
        return await c.answer(t(c.from_user.id, "notyours"), show_alert=True)
    parts = c.data.split(":")
    g = active.get(c.from_user.id)
    if not g or g["id"] != parts[2]:
        return await c.answer(t(c.from_user.id, "over"))
    if parts[0] == "cash":
        await finish(c, g, int(g["bet"] * coef(g["mines"], len(g["open"]))))
        return await c.answer()
    i = int(parts[3])
    if i in g["open"]:
        return await c.answer()
    if i in g["bombs"]:
        await finish(c, g, 0)
    else:
        g["open"].add(i)
        k = coef(g["mines"], len(g["open"]))
        if len(g["open"]) == 25 - g["mines"]:
            await finish(c, g, int(g["bet"] * k))
        else:
            await c.message.edit_text(f"💎 x{k}", reply_markup=board(c.from_user.id, g))
    await c.answer()


# ---------- BO'LIMLAR ----------
@dp.callback_query(F.data.startswith(("games:", "settings:", "home:", "crash:")))
async def section(c: types.CallbackQuery):
    uid = c.from_user.id
    if not owner(c):
        return await c.answer(t(uid, "notyours"), show_alert=True)
    key = c.data.split(":")[0]
    text, markup = {"games": (t(uid, "games"), games_menu(uid)),
                    "settings": (t(uid, "lang"), settings_menu(uid)),
                    "home": (menu_text(uid), menu(uid)),
                    "crash": (t(uid, "how"), games_menu(uid))}[key]
    if c.message.text != text:
        await c.message.edit_text(text, reply_markup=markup)
    await c.answer()


@dp.message(Command("settings"))
async def settings_cmd(m: types.Message):
    reg(m.from_user)
    await m.answer(t(m.from_user.id, "lang"), reply_markup=settings_menu(m.from_user.id))


# ---------- KRASH ----------
@dp.message(F.text.regexp(r"(?i)^/?(krash|краш|crash)(@\w+)?\s+(\d{1,9}[kк]{0,3})\s+(\d{1,3}([.,]\d{1,2})?)x?\s*$").as_("x"))
async def crash(m: types.Message, x: re.Match):
    reg(m.from_user)
    uid = m.from_user.id
    lang = {"krash": "uz", "краш": "ru", "crash": "en"}[x[1].lower()]
    bet, k = max(parse_bet(x[3]), MIN_BET), float(x[4].replace(",", "."))
    if bet > MAX_BET:
        return await limit(m, lang)
    if not 1.01 <= k <= 100:
        return await m.answer("x: 1.01 - 100")
    if not take(uid, bet):
        return await m.answer(t(uid, "nomoney", lang=lang))
    point = max(1.0, int(97 / (1 - random.random())) / 100)
    win = int(bet * k) if point >= k else 0
    add(uid, win)
    log(uid, "🚀 Crash", win - bet)
    i = LANGS.index(lang)
    fly = (("Raketa quladi", "Ракета упала на", "The rocket fell at"),
           ("Raketa uchib ketdi", "Ракета улетела на", "The rocket flew to"))[bool(win)][i]
    if win:
        res = ("✅ Siz yutdingiz! Yutug'ingiz", "✅ Ты выиграл! Твой выигрыш составил", "✅ You won! Your prize is")[i]
    else:
        res = ("❌ Siz yutqazdingiz", "❌ Ты проиграл", "❌ You lost")[i]
    shown = f"{point:.2f}".replace(".", ",")
    await m.reply(f"{who(m.from_user)}\n🚀 {fly} <b>x{shown}</b> {'📈' if win else '📉'}\n{res} <b>{num(win or bet)}</b>")


# ---------- PROFIL, BALANS, TARIX ----------
def L(uid, uz, ru, en):
    return (uz, ru, en)[LANGS.index(get(uid, "lang"))]


DOTS = "•••••••••••••••••••"


@dp.message(Command("balance"))
async def balance(m: types.Message):
    reg(m.from_user)
    u = m.from_user.id
    await m.reply(f"<i>👜 {t(u, 'bal', num(get(u, 'bal')))}\n{DOTS}\n💣 {L(u, 'Oʻyinlar', 'Сыграно игр', 'Games')}: {get(u, 'games')}\n"
                  f"🗿 {L(u, 'Yutqazilgan', 'Проиграно', 'Lost')}: {num(get(u, 'lost'))}</i>")


@dp.message(Command("profile"))
async def profile(m: types.Message):
    reg(m.from_user)
    u = m.from_user.id
    xp = get(u, "games") * 10
    level = int((xp / 100) ** 0.5) + 1
    title = ["NEW", "PLAYER", "LOYAL 🎖", "MASTER 👑"][min(level // 5, 3)]
    place = db.execute("SELECT COUNT(*)+1 FROM users WHERE bal>?", (get(u, "bal"),)).fetchone()[0]
    rows = [("⭐", L(u, "Daraja", "Уровень", "Level"), level),
            ("🧩", L(u, "Tajriba", "Опыт", "XP"), f"{xp} / {level ** 2 * 100}"),
            ("🌸", L(u, "Unvon", "Титул", "Title"), title),
            ("🕹", L(u, "Oʻyinlar", "Сыграно игр", "Games"), get(u, "games")),
            ("🏆", L(u, "Reytingdagi oʻrin", "Место в топе", "Rank"), place),
            ("🔄", L(u, "Aylanma", "Оборот", "Turnover"), num(get(u, "turnover"))),
            ("📉", L(u, "Yutqazilgan", "Проиграно", "Lost"), num(get(u, "lost")))]
    body = "\n".join(f"├ {e} {n}: {v}" for e, n, v in rows)
    date = time.strftime("%d-%m-%Y %H:%M", time.localtime(get(u, "joined")))
    await m.reply(f"<i>🆔 {L(u, 'Profil', 'Профиль', 'Profile')}: <code>{u}</code>\n{DOTS}\n├ 👤 {who(m.from_user)}\n{body}</i>\n"
                  f"<blockquote>📅 {date}</blockquote>\n{DOTS}\n<i>👜 {t(u, 'bal', num(get(u, 'bal')))}</i>",
                  reply_markup=kb([(t(u, "set"), f"settings:{u}")]))


@dp.message(Command("history"))
async def history(m: types.Message):
    reg(m.from_user)
    u = m.from_user.id
    top_rows = [[(f"🟢 {t(u, 'mines')} • {num(active[u]['bet'])}", f"new:{u}")]] if u in active else []
    await m.reply(f"🕓 <b>{L(u, 'OXIRGI OʻYINLAR', 'НЕДАВНИЕ ИГРЫ', 'RECENT GAMES')}</b>\n{DOTS}",
                  reply_markup=kb(*top_rows, [("🎮 " + L(u, "Tarix", "История игр", "History"), f"h:{u}:list"),
                                              (L(u, "Statistika", "Статистика", "Stats") + " 📊", f"h:{u}:stat")]))


@dp.callback_query(F.data.startswith("h:"))
async def history_button(c: types.CallbackQuery):
    u = c.from_user.id
    if not owner(c):
        return await c.answer(t(u, "notyours"), show_alert=True)
    if c.data.endswith("list"):
        rows = db.execute("SELECT game,result FROM history WHERE uid=? ORDER BY rowid DESC LIMIT 10", (u,)).fetchall()
        text = "\n".join(f"{g}: {r:+}" for g, r in rows) or t(u, "empty")
    else:
        text = f"🎮 {get(u, 'games')}\n🔄 {num(get(u, 'turnover'))}\n📉 {num(get(u, 'lost'))}"
    await c.message.answer(text)
    await c.answer()


# ---------- LOTEREYA VA KUNLIK BONUS ----------
@dp.message(Command("lottery"))
async def lottery(m: types.Message):
    reg(m.from_user)
    u = m.from_user.id
    await m.reply(f"🚀 <b>{L(u, 'Omadni sinang! (50)', 'Время рискнуть! (50)', 'Take a chance! (50)')}</b>\n<i>{who(m.from_user)}, "
                  f"{L(u, 'sovrin qaysi sumkada?', 'угадай, в какой сумке спрятан приз?', 'which bag hides the prize?')} 👇</i>",
                  reply_markup=kb([("💼", f"bag:{u}:{i}") for i in range(3)]))


@dp.callback_query(F.data.startswith("bag:"))
async def bag(c: types.CallbackQuery):
    u = c.from_user.id
    if not owner(c):
        return await c.answer(t(u, "notyours"), show_alert=True)
    if not take(u, 50):
        return await c.answer(t(u, "nomoney"), show_alert=True)
    win = 120 if random.randrange(3) == 0 else 0
    add(u, win)
    log(u, "💼 Lottery", win - 50)
    await c.message.edit_text(t(u, "win", num(win)) if win else t(u, "lose"))
    await c.answer()


async def show_daily(m, uid, bot):
    name = (await bot.me()).username
    await m.answer(f"🏝 <b>{L(uid, 'Kunlik bonus', 'Ежедневный бонус', 'Daily bonus')}</b>\n{DOTS}\n"
                   + L(uid, f"Profilingizdagi «Bio»ga @{name} ni qoʻshing va tugmani bosing.",
                       f"Добавьте @{name} в «О себе» и нажмите кнопку.", f"Add @{name} to your bio and press the button."),
                   reply_markup=kb([("✅ " + L(uid, "Bajardim!", "Я всё сделал!", "Done!"), f"dok:{uid}")]))


@dp.message(Command("daily"))
async def daily(m: types.Message, bot: Bot):
    reg(m.from_user)
    await show_daily(m, m.from_user.id, bot)


@dp.callback_query(F.data.startswith("dok:"))
async def daily_ok(c: types.CallbackQuery, bot: Bot):
    u = c.from_user.id
    if not owner(c):
        return await c.answer(t(u, "notyours"), show_alert=True)
    bio = (await bot.get_chat(u)).bio or ""
    if (await bot.me()).username.lower() not in bio.lower():
        return await c.answer("❌ Bio", show_alert=True)
    left = int(get(u, "daily") + 86400 - time.time())
    if left > 0:
        return await c.answer(t(u, "wait", left // 3600, left % 3600 // 60), show_alert=True)
    put(u, "daily", time.time())
    add(u, 500)
    await c.answer(t(u, "gift", 500), show_alert=True)


# ---------- CHEK VA BANK (faqat o'yin tangasi) ----------
asking = {}
RATES = {1: 0.15, 3: 0.5, 7: 1.2, 15: 3, 30: 7, 0: 0.1}


@dp.message(Command("check"))
async def check(m: types.Message):
    reg(m.from_user)
    u = m.from_user.id
    await m.reply(f"🧾 <b>{L(u, 'CHEK DAFTARCHASI', 'ЧЕКОВАЯ КНИЖКА', 'CHECKBOOK')}</b>\n{DOTS}\n<blockquote>ℹ️ 100 - 1 000 000</blockquote>",
                  reply_markup=kb([("🔗 " + L(u, "Chek yaratish", "Создать чек", "Create check"), f"q:{u}:check")],
                                  [(L(u, "Cheklarim", "Мои чеки", "My checks") + " 🔰", f"q:{u}:mine")]))


@dp.message(Command("deposit"))
async def deposit(m: types.Message):
    reg(m.from_user)
    u = m.from_user.id
    lines = "\n".join(f"├ {d} {L(u, 'kun', 'дн.', 'days')} — {r}%" for d, r in RATES.items() if d)
    save = L(u, "Jamgʻarma", "Накопительный счет", "Savings")
    await m.reply(f"{who(m.from_user)}\n🏦 <b>{L(u, 'DEPOZIT BANK', 'ДЕПОЗИТ БАНК', 'DEPOSIT BANK')}</b>\n{DOTS}\n"
                  f"<blockquote>{lines}</blockquote>\n💸 <b>{save}</b>\n<blockquote>└ 0.1% / {L(u, 'kun', 'день', 'day')}</blockquote>",
                  reply_markup=kb([(f"{d}", f"q:{u}:dep{d}") for d in RATES if d], [(save + " 💸", f"q:{u}:dep0")],
                                  [("📂 " + L(u, "Omonatlarim", "Мои депозиты", "My deposits"), f"q:{u}:deps")]))


@dp.callback_query(F.data.startswith("q:"))
async def ask(c: types.CallbackQuery):
    u = c.from_user.id
    if not owner(c):
        return await c.answer(t(u, "notyours"), show_alert=True)
    act = c.data.split(":")[2]
    if act == "mine":
        rows = db.execute("SELECT code,amount,used FROM checks WHERE owner=? ORDER BY rowid DESC LIMIT 10", (u,)).fetchall()
        name = (await c.bot.me()).username
        await c.message.answer("\n".join(f"{'✅' if used else '🟢'} {num(a)}: https://t.me/{name}?start=c_{k}"
                                         for k, a, used in rows) or "—")
    elif act == "deps":
        rows = db.execute("SELECT rowid,amount,days FROM deps WHERE uid=? LIMIT 10", (u,)).fetchall()
        buttons = [[(f"💰 {num(a)} • {d or '∞'}", f"w:{u}:{i}")] for i, a, d in rows]
        await c.message.answer(L(u, "Muddatidan oldin olinsa, foizsiz qaytadi.", "До срока вернётся без процентов.",
                                 "Early withdrawal returns no interest.") if rows else "—", reply_markup=kb(*buttons))
    else:
        asking[u] = act
        await c.message.answer(L(u, "Summani yozing:", "Напишите сумму:", "Type the amount:"))
    await c.answer()


@dp.callback_query(F.data.startswith("w:"))
async def withdraw(c: types.CallbackQuery):
    u = c.from_user.id
    if not owner(c):
        return await c.answer(t(u, "notyours"), show_alert=True)
    i = int(c.data.split(":")[2])
    row = db.execute("SELECT amount,days,start FROM deps WHERE rowid=? AND uid=?", (i, u)).fetchone()
    if not row:
        return await c.answer("—")
    amount, days, start = row
    passed = int((time.time() - start) // 86400)
    percent = passed * RATES[0] if days == 0 else (RATES[days] if passed >= days else 0)
    total = amount + int(amount * percent / 100)
    db.execute("DELETE FROM deps WHERE rowid=?", (i,))
    add(u, total)
    await c.answer(t(u, "gift", total), show_alert=True)


@dp.message(F.chat.type == "private", F.text.regexp(r"^\d{1,9}$"), lambda m: m.from_user.id in asking)
async def amount_input(m: types.Message, bot: Bot):
    u = m.from_user.id
    act, n = asking.pop(u), int(m.text)
    if not 100 <= n <= 1_000_000:
        return await m.reply("100 - 1 000 000")
    cur = db.execute("UPDATE users SET bal=bal-? WHERE id=? AND bal>=?", (n, u, n))
    if not cur.rowcount:
        return await m.reply(t(u, "nomoney"))
    if act == "check":
        code = f"{random.SystemRandom().getrandbits(48):x}"
        db.execute("INSERT INTO checks VALUES(?,?,?,NULL)", (code, u, n))
        await m.reply(f"🧾 {num(n)}\nhttps://t.me/{(await bot.me()).username}?start=c_{code}")
    else:
        db.execute("INSERT INTO deps VALUES(?,?,?,?)", (u, n, int(act[3:]), time.time()))
        await m.reply(f"🏦 ✅ {num(n)}")
    db.commit()


def claim(code, uid):
    cur = db.execute("UPDATE checks SET used=? WHERE code=? AND used IS NULL AND owner<>?", (uid, code, uid))
    if not cur.rowcount:
        return 0
    amount = db.execute("SELECT amount FROM checks WHERE code=?", (code,)).fetchone()[0]
    add(uid, amount)
    return amount


# ---------- ADMIN ----------
waiting = {}


@dp.message(Command("id"))
async def my_id(m: types.Message):
    await m.answer(f"<code>{m.from_user.id}</code>")


@dp.message(Command("admin"), F.from_user.id == ADMIN_ID, F.chat.type == "private")
async def admin(m: types.Message):
    waiting.pop(ADMIN_ID, None)
    await m.answer("👑 Admin panel", reply_markup=kb(
        [("📊 Statistika", "a:stat"), ("🔎 Foydalanuvchi", "a:info")],
        [("➕ Balans qo'shish", "a:add"), ("➖ Ayirish", "a:sub")],
        [("🎁 Hammaga tanga", "a:all"), ("📢 Xabar yuborish", "a:send")],
        [("🚫 Bloklash", "a:ban"), ("✅ Blokdan chiqarish", "a:unban")]))


@dp.callback_query(F.data.startswith("a:"), F.from_user.id == ADMIN_ID)
async def admin_button(c: types.CallbackQuery):
    act = c.data[2:]
    if act == "stat":
        n, s, g, b = db.execute("SELECT COUNT(*),SUM(bal),SUM(games),SUM(banned) FROM users").fetchone()
        await c.message.answer(f"👥 {n}\n💰 {s or 0}\n🎮 {g or 0}\n🚫 {b or 0}")
    else:
        waiting[ADMIN_ID] = act
        hint = {"add": "ID va miqdor: 12345 500", "sub": "ID va miqdor: 12345 500",
                "all": "Miqdor: 100", "send": "Xabar matnini yozing"}.get(act, "ID yozing")
        await c.message.answer(hint + "\n(bekor qilish: /admin)")
    await c.answer()


@dp.message(F.from_user.id == ADMIN_ID, F.chat.type == "private", F.text,
            ~F.text.startswith("/"), lambda m: ADMIN_ID in waiting)
async def admin_input(m: types.Message, bot: Bot):
    act = waiting.pop(ADMIN_ID)
    if act == "send":
        ok = 0
        for (uid,) in db.execute("SELECT id FROM users").fetchall():
            try:
                await bot.send_message(uid, m.text, parse_mode=None)
                ok += 1
            except Exception:
                pass
            await asyncio.sleep(0.05)
        return await m.answer(f"✅ Yuborildi: {ok}")
    try:
        nums = [int(v) for v in m.text.split()]
        if act == "all":
            assert nums[0] > 0
            db.execute("UPDATE users SET bal=bal+?", (nums[0],))
            db.commit()
            return await m.answer("✅ Hammaga qo'shildi")
        uid = nums[0]
        bal = get(uid, "bal")
        if act == "add":
            assert nums[1] > 0
            add(uid, nums[1])
        elif act == "sub":
            assert nums[1] > 0
            add(uid, -min(nums[1], bal))
        elif act in ("ban", "unban"):
            put(uid, "banned", int(act == "ban"))
        await m.answer(f"✅ {escape(get(uid, 'name'))}\n💰 {get(uid, 'bal')}\n"
                       f"🎮 {get(uid, 'games')}\n🚫 {get(uid, 'banned')}")
    except Exception:
        await m.answer("❗ Xato yoki bunday ID yo'q. /admin")


async def block(handler, event, data):
    row = db.execute("SELECT banned FROM users WHERE id=?", (event.from_user.id,)).fetchone()
    if not row or not row[0]:
        return await handler(event, data)


dp.message.outer_middleware(block)
dp.callback_query.outer_middleware(block)


async def main():
    bot = Bot(TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
    names = [("play", "🕹 O'ynash"), ("balance", "💰 Balans"), ("bonus", "🎁 Bonus"),
             ("daily", "🏝 Kunlik bonus"), ("case", "📦 Keys"), ("lottery", "🍀 Lotereya"),
             ("history", "🕓 Tarix"), ("profile", "👤 Profil"), ("top", "🌐 Reyting"),
             ("ref", "🔗 Referal havola"), ("settings", "⚙️ Sozlamalar"), ("check", "🧾 Chek"), ("deposit", "🏦 Bank"), ("help", "❓ Yordam")]
    await bot.set_my_commands([BotCommand(command=c, description=d) for c, d in names])
    await dp.start_polling(bot)


asyncio.run(main())
