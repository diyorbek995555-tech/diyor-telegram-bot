import asyncio
import json
import logging
import os

from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command
from aiogram.fsm.context import asyncio
import json
import logging
import os

from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton as B,
    ReplyKeyboardMarkup, KeyboardButton as K,
)

logging.basicConfig(level=logging.INFO)

# Tokenni kodga yozmang: muhit o'zgaruvchisi BOT_TOKEN ga kiriting.
# Pydroid'da sinash uchun ikkinchi qator o'rniga vaqtincha yozishingiz mumkin,
# lekin GitHub'ga yuklashdan oldin uni o'chiring.
TOKEN = '9021755533:AAET2nXh_7jRQyVkSxfMMUX2iABhJDxSHxc'
ADMIN = 'boezl'
ADMIN_ID = 8853711771   # admin Telegram ID (cheklar shu akkauntga keladi)
KANAL = 'tengebankim'
ISBOT = 'otzivlarstaar'

# To'lov uchun karta ma'lumotlari
KARTA_RAQAM = "5614 6817 1503 8380"   # o'zingiz yozing
KARTA_EGASI = "O.H"

# Majburiy obuna kanallari (@ siz). Kerak bo'lsa yana qo'shing
MAJBURIY = ['tengebankim']

PROFIL = f"https://t.me/{ADMIN}"
KANAL_LINK = f"https://t.me/{KANAL}"
ISBOT_LINK = f"https://t.me/{ISBOT}"

# "Bot yasab berish" bo'limidagi har bir tugma uchun alohida kanal
BOT_KANALLAR = {
    "referal": "https://t.me/referalichunbot",
    "reklama": PROFIL,  # reklama kanali linkini shu yerga yozing
    "savdo": "https://t.me/savdobotyasash",
    "oyin": "https://t.me/igravoybotyasash",
}

DB_FILE = "db.json"

SALOM = (
    "Assalomu alaykum! 👋\n"
    "Arzon stars botiga xush kelibsiz!\n\n"
    "Bizda quyidagi xizmatlar bor:\n"
    "⭐ Telegram Stars\n"
    "💎 Telegram Premium\n"
    "🎮 PUBG UC\n"
    "🔥 PUBG Popularity\n"
    "🎬 Kinolar\n"
    "🤖 Bot yasab berish\n\n"
    "✅ Qulay narxlar\n"
    "✅ Tez va ishonchli xizmat\n\n"
    "Kerakli xizmatni quyidan tanlang 👇"
)

BOLIMLAR = {
    "stars": ("⭐ Stars", "⭐ Telegram Stars — paketni tanlang:", [
        ("50 Stars", "10 000"),
        ("100 Stars", "20 000"),
        ("150 Stars", "31 000"),
        ("200 Stars", "42 000"),
        ("500 Stars", "105 000"),
        ("1000 Stars", "210 000"),
    ]),
    "premium": ("💎 Premium", "💎 Telegram Premium — muddatni tanlang:", [
        ("3 oy", "159 000"),
        ("6 oy", "219 000"),
        ("12 oy", "390 000"),
    ]),
    "uc": ("🎮 PUBG UC", "🎮 PUBG Mobile UC — paketni tanlang:", [
        ("60 UC", "11 000"),
        ("120 UC", "22 000"),
        ("325 UC", "50 000"),
    ]),
}

MINI = [("3k", "2 000"), ("5k", "3 000"), ("10k", "7 000"), ("15k", "10 000")]
YIRIK = [("20k", "13 000"), ("30k", "21 000"), ("🔥 ULT 50k", "40 000"), ("100k", "80 000")]

bot = Bot(token=TOKEN)
dp = Dispatcher()


# ---------------- MA'LUMOTLAR BAZASI (db.json) ----------------
def load():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, encoding="utf-8") as f:
                d = json.load(f)
            d.setdefault("kinolar", {})
            d.setdefault("balans", {})
            d.setdefault("users", [])
            d.setdefault("admin_id", None)
            return d
        except Exception as e:
            logging.warning(f"db.json o'qib bo'lmadi: {e}")
    return {"kinolar": {}, "balans": {}, "users": [], "admin_id": None}


def save():
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(DB, f, ensure_ascii=False)


DB = load()


def is_admin(u):
    return u.id == ADMIN_ID


def som(n):
    return f"{n:,}".replace(",", " ")


# ---------------- HOLATLAR ----------------
class KinoS(StatesGroup):
    kod = State()


class TopupS(StatesGroup):
    chek = State()


class AdmS(StatesGroup):
    fayl = State()
    kod = State()
    del_kod = State()
    bal_id = State()
    bal_sum = State()


# ---------------- KLAVIATURALAR ----------------
def pastki_klaviatura():
    return ReplyKeyboardMarkup(
        keyboard=[
            [K(text="📋 Menyu")],
            [K(text="💰 Balans")],
            [K(text="👤 Owner"), K(text="✅ Isbot kanal")],
        ],
        resize_keyboard=True,
    )


def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [B(text="⭐ Stars", callback_data="stars"),
         B(text="💎 Premium", callback_data="premium")],
        [B(text="🎮 PUBG UC", callback_data="uc"),
         B(text="🔥 Popularity", callback_data="pop")],
        [B(text="🎬 Kino", callback_data="kino")],
        [B(text="🤖 Bot yasab berish", callback_data="botyasash")],
    ])


def pastki():
    return [
        [B(text="➕ Ko'proq", url=PROFIL)],
        [B(text="🛒 Sotib olish", url=PROFIL)],
        [B(text="⬅️ Orqaga", callback_data="back")],
    ]


def bolim_menu(key):
    rows = [[B(text=f"{nom} — {narx} so'm", url=KANAL_LINK)]
            for nom, narx in BOLIMLAR[key][2]]
    return InlineKeyboardMarkup(inline_keyboard=rows + pastki())


def pop_menu():
    rows = [[B(text="🟢 Mini", callback_data="noop"),
             B(text="🔵 Yirik", callback_data="noop")]]
    for (a, pa), (b, pb) in zip(MINI, YIRIK):
        rows.append([B(text=f"{a} — {pa}", url=KANAL_LINK),
                     B(text=f"{b} — {pb}", url=KANAL_LINK)])
    return InlineKeyboardMarkup(inline_keyboard=rows + pastki())


def bot_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [B(text="👥 Referal bot", url=BOT_KANALLAR["referal"]),
         B(text="📢 Reklama bot", url=BOT_KANALLAR["reklama"])],
        [B(text="🛒 Savdo bot", url=BOT_KANALLAR["savdo"]),
         B(text="🎮 O'yin bot", url=BOT_KANALLAR["oyin"])],
        [B(text="⬅️ Orqaga", callback_data="back")],
    ])


def obuna_menu(yoq):
    rows = [[B(text=f"📢 @{k}", url=f"https://t.me/{k}")] for k in yoq]
    rows.append([B(text="✅ Tekshirish", callback_data="check")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def adm_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [B(text="➕ Kino qo'shish", callback_data="a_add")],
        [B(text="🗑 Kino o'chirish", callback_data="a_del")],
        [B(text="💰 Balans qo'shish", callback_data="a_bal")],
        [B(text="📊 Statistika", callback_data="a_stat")],
    ])


# ---------------- OBUNA TEKSHIRUVI ----------------
async def obuna_yoq(user_id):
    yoq = []
    for k in MAJBURIY:
        try:
            a = await bot.get_chat_member(f"@{k}", user_id)
            if a.status in ("left", "kicked"):
                yoq.append(k)
        except Exception as e:
            logging.warning(f"Obuna tekshirib bo'lmadi ({k}): {e}")
    return yoq


async def asosiy(msg: types.Message, user_id: int):
    yoq = await obuna_yoq(user_id)
    if yoq:
        await msg.answer(
            "❗ Botdan foydalanish uchun avval quyidagi kanallarga obuna bo'ling, "
            "keyin «Tekshirish» tugmasini bosing:",
            reply_markup=obuna_menu(yoq),
        )
        return
    await msg.answer("Pastdagi tugmalardan ham foydalanishingiz mumkin 👇",
                     reply_markup=pastki_klaviatura())
    await msg.answer(SALOM, reply_markup=main_menu())


# ---------------- ASOSIY BUYRUQLAR ----------------
@dp.message(Command("start"))
async def start(m: types.Message, state: FSMContext):
    await state.clear()
    if m.from_user.id not in DB["users"]:
        DB["users"].append(m.from_user.id)
        save()
    await asosiy(m, m.from_user.id)


@dp.message(F.text == "📋 Menyu")
async def menyu(m: types.Message, state: FSMContext):
    await state.clear()
    await asosiy(m, m.from_user.id)


@dp.message(F.text == "👤 Owner")
async def owner(m: types.Message, state: FSMContext):
    await state.clear()
    kb = InlineKeyboardMarkup(inline_keyboard=[[B(text="👤 Owner profili", url=PROFIL)]])
    await m.answer("Owner bilan bog'lanish uchun bosing 👇", reply_markup=kb)


@dp.message(F.text == "✅ Isbot kanal")
async def isbot(m: types.Message, state: FSMContext):
    await state.clear()
    kb = InlineKeyboardMarkup(inline_keyboard=[[B(text="✅ Isbot kanalga o'tish", url=ISBOT_LINK)]])
    await m.answer("Mijozlarimiz fikrlari va isbotlar 👇", reply_markup=kb)


# ---------------- KINO ----------------
@dp.callback_query(F.data == "kino")
async def kino(c: types.CallbackQuery, state: FSMContext):
    yoq = await obuna_yoq(c.from_user.id)
    if yoq:
        await c.answer("Avval kanalga obuna bo'ling ❌", show_alert=True)
        return
    await state.set_state(KinoS.kod)
    await c.message.answer("🎬 Kino kodini yuboring:")
    await c.answer()


@dp.message(KinoS.kod, F.text)
async def kino_kod(m: types.Message, state: FSMContext):
    k = DB["kinolar"].get(m.text.strip())
    if not k:
        await m.answer("❌ Bunday kod topilmadi. Qayta yuboring:")
        return
    await state.clear()
    if k["type"] == "video":
        await m.answer_video(k["id"], caption=k.get("cap"))
    else:
        await m.answer_document(k["id"], caption=k.get("cap"))


# ---------------- BALANS ----------------
@dp.message(F.text == "💰 Balans")
async def balans(m: types.Message, state: FSMContext):
    await state.clear()
    b = DB["balans"].get(str(m.from_user.id), 0)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [B(text="➕ Balans to'ldirish", callback_data="topup")]])
    await m.answer(f"💰 Sizning balansingiz: {som(b)} so'm", reply_markup=kb)


@dp.callback_query(F.data == "topup")
async def topup(c: types.CallbackQuery, state: FSMContext):
    await state.set_state(TopupS.chek)
    await c.message.answer(
        f"💳 Karta: {KARTA_RAQAM}\n"
        f"👤 Karta egasi: {KARTA_EGASI}\n\n"
        "To'lov qilib, chekni (rasm) shu yerga yuboring 👇"
    )
    await c.answer()


@dp.message(TopupS.chek, F.photo)
async def chek(m: types.Message, state: FSMContext):
    try:
        await bot.send_photo(
            ADMIN_ID, m.photo[-1].file_id,
            caption=f"🧾 Yangi chek\nID: {m.from_user.id}\n@{m.from_user.username or '-'}",
        )
    except Exception as e:
        logging.warning(f"Chekni adminga yuborib bo'lmadi: {e}")
        await m.answer("❌ Chekni yuborib bo'lmadi. Keyinroq urinib ko'ring yoki owner bilan bog'laning.")
        return
    await state.clear()
    await m.answer("✅ Chek adminga yuborildi. Tez orada balansingiz to'ldiriladi.")


@dp.message(TopupS.chek)
async def chek_xato(m: types.Message):
    await m.answer("Iltimos, chekni rasm (screenshot) ko'rinishida yuboring 📷")


# ---------------- ADMIN PANEL ----------------
@dp.message(Command("admin"))
async def admin(m: types.Message, state: FSMContext):
    if not is_admin(m.from_user):
        return
    await state.clear()
    DB["admin_id"] = m.chat.id
    save()
    await m.answer("🛠 Admin panel", reply_markup=adm_menu())


@dp.callback_query(F.data.startswith("a_"))
async def adm_cb(c: types.CallbackQuery, state: FSMContext):
    if not is_admin(c.from_user):
        await c.answer("Ruxsat yo'q", show_alert=True)
        return
    d = c.data
    if d == "a_add":
        await state.set_state(AdmS.fayl)
        await c.message.answer("🎬 Kino faylini (video) yuboring:")
    elif d == "a_del":
        await state.set_state(AdmS.del_kod)
        await c.message.answer("O'chiriladigan kino kodini yuboring:")
    elif d == "a_bal":
        await state.set_state(AdmS.bal_id)
        await c.message.answer("Foydalanuvchi ID sini yuboring:")
    elif d == "a_stat":
        await c.message.answer(
            f"👥 Foydalanuvchilar: {len(DB['users'])}\n🎬 Kinolar: {len(DB['kinolar'])}")
    await c.answer()


@dp.message(AdmS.fayl, F.video | F.document)
async def adm_fayl(m: types.Message, state: FSMContext):
    if m.video:
        await state.update_data(id=m.video.file_id, type="video")
    else:
        await state.update_data(id=m.document.file_id, type="doc")
    await state.update_data(cap=m.caption)
    await state.set_state(AdmS.kod)
    await m.answer("Endi shu kino uchun kod yozing (masalan: 101):")


@dp.message(AdmS.kod, F.text)
async def adm_kod(m: types.Message, state: FSMContext):
    d = await state.get_data()
    kod = m.text.strip()
    DB["kinolar"][kod] = {"id": d["id"], "type": d["type"], "cap": d.get("cap")}
    save()
    await state.clear()
    await m.answer(f"✅ Kino qo'shildi. Kod: {kod}")


@dp.message(AdmS.del_kod, F.text)
async def adm_del(m: types.Message, state: FSMContext):
    if DB["kinolar"].pop(m.text.strip(), None):
        save()
        await m.answer("🗑 O'chirildi.")
    else:
        await m.answer("Bunday kod yo'q.")
    await state.clear()


@dp.message(AdmS.bal_id, F.text)
async def adm_bal_id(m: types.Message, state: FSMContext):
    if not m.text.strip().isdigit():
        await m.answer("Faqat raqam yuboring:")
        return
    await state.update_data(uid=m.text.strip())
    await state.set_state(AdmS.bal_sum)
    await m.answer("Summani yuboring (so'm):")


@dp.message(AdmS.bal_sum, F.text)
async def adm_bal_sum(m: types.Message, state: FSMContext):
    s = m.text.strip().replace(" ", "")
    if not s.lstrip("-").isdigit():
        await m.answer("Faqat raqam yuboring:")
        return
    uid = (await state.get_data())["uid"]
    DB["balans"][uid] = DB["balans"].get(uid, 0) + int(s)
    save()
    await state.clear()
    await m.answer(f"✅ Balans yangilandi: {som(DB['balans'][uid])} so'm")
    try:
        await bot.send_message(int(uid), f"✅ Balansingiz {som(int(s))} so'mga to'ldirildi!")
    except Exception:
        pass


# ---------------- INLINE TUGMALAR ----------------
@dp.callback_query(F.data == "check")
async def check(c: types.CallbackQuery):
    yoq = await obuna_yoq(c.from_user.id)
    if yoq:
        await c.answer("Hali hamma kanallarga obuna bo'lmadingiz ❌", show_alert=True)
        return
    await c.message.delete()
    await asosiy(c.message, c.from_user.id)
    await c.answer()


@dp.callback_query(F.data.in_(list(BOLIMLAR.keys())))
async def bolim(c: types.CallbackQuery):
    await c.message.edit_text(BOLIMLAR[c.data][1], reply_markup=bolim_menu(c.data))
    await c.answer()


@dp.callback_query(F.data == "pop")
async def pop(c: types.CallbackQuery):
    await c.message.edit_text("🔥 PUBG Popularity — paketni tanlang:", reply_markup=pop_menu())
    await c.answer()


@dp.callback_query(F.data == "botyasash")
async def botyasash(c: types.CallbackQuery):
    await c.message.edit_text(
        "🤖 Bot yasab berish\n\n"
        "💬 Narxlar bot turiga qarab ega bilan kelishiladi.\n\n"
        "Kerakli bot turini tanlang 👇",
        reply_markup=bot_menu(),
    )
    await c.answer()


@dp.callback_query(F.data == "noop")
async def noop(c: types.CallbackQuery):
    await c.answer()


@dp.callback_query(F.data == "back")
async def back(c: types.CallbackQuery):
    await c.message.edit_text(SALOM, reply_markup=main_menu())
    await c.answer()


async def main():
    await dp.start_polling(bot)


asyncio.run(main())port FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton as B,
    ReplyKeyboardMarkup, KeyboardButton as K,
)

logging.basicConfig(level=logging.INFO)

# Tokenni kodga yozmang: muhit o'zgaruvchisi BOT_TOKEN ga kiriting.
# Pydroid'da sinash uchun ikkinchi qator o'rniga vaqtincha yozishingiz mumkin,
# lekin GitHub'ga yuklashdan oldin uni o'chiring.
TOKEN = '9021755533:AAET2nXh_7jRQyVkSxfMMUX2iABhJDxSHxc'
ADMIN = 'boezl'
KANAL = 'tengebankim'
ISBOT = 'otzivlarstaar'

# To'lov uchun karta ma'lumotlari
KARTA_RAQAM = "5614 6817 1503 8380"   # o'zingiz yozing
KARTA_EGASI = "O.H cheksiz tolov qabul qilinmaydi"

# Majburiy obuna kanallari (@ siz). Kerak bo'lsa yana qo'shing
MAJBURIY = ['tengebankim']

PROFIL = f"https://t.me/{ADMIN}"
KANAL_LINK = f"https://t.me/{KANAL}"
ISBOT_LINK = f"https://t.me/{ISBOT}"

# "Bot yasab berish" bo'limidagi har bir tugma uchun alohida kanal
BOT_KANALLAR = {
    "referal": "https://t.me/referalichunbot",
    "reklama": PROFIL,  # reklama kanali linkini shu yerga yozing
    "savdo": "https://t.me/savdobotyasash",
    "oyin": "https://t.me/igravoybotyasash",
}

DB_FILE = "db.json"

SALOM = (
    "Assalomu alaykum! 👋\n"
    "Arzon stars botiga xush kelibsiz!\n\n"
    "Bizda quyidagi xizmatlar bor:\n"
    "⭐ Telegram Stars\n"
    "💎 Telegram Premium\n"
    "🎮 PUBG UC\n"
    "🔥 PUBG Popularity\n"
    "🎬 Kinolar\n"
    "🤖 Bot yasab berish\n\n"
    "✅ Qulay narxlar\n"
    "✅ Tez va ishonchli xizmat\n\n"
    "Kerakli xizmatni quyidan tanlang 👇"
)

BOLIMLAR = {
    "stars": ("⭐ Stars", "⭐ Telegram Stars — paketni tanlang:", [
        ("50 Stars", "10 000"),
        ("100 Stars", "20 000"),
        ("150 Stars", "31 000"),
        ("200 Stars", "42 000"),
        ("500 Stars", "105 000"),
        ("1000 Stars", "210 000"),
    ]),
    "premium": ("💎 Premium", "💎 Telegram Premium — muddatni tanlang:", [
        ("3 oy", "159 000"),
        ("6 oy", "219 000"),
        ("12 oy", "390 000"),
    ]),
    "uc": ("🎮 PUBG UC", "🎮 PUBG Mobile UC — paketni tanlang:", [
        ("60 UC", "11 000"),
        ("120 UC", "22 000"),
        ("325 UC", "50 000"),
    ]),
}

MINI = [("3k", "2 000"), ("5k", "3 000"), ("10k", "7 000"), ("15k", "10 000")]
YIRIK = [("20k", "13 000"), ("30k", "21 000"), ("🔥 ULT 50k", "40 000"), ("100k", "80 000")]

bot = Bot(token=TOKEN)
dp = Dispatcher()


# ---------------- MA'LUMOTLAR BAZASI (db.json) ----------------
def load():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, encoding="utf-8") as f:
                d = json.load(f)
            d.setdefault("kinolar", {})
            d.setdefault("balans", {})
            d.setdefault("users", [])
            d.setdefault("admin_id", None)
            return d
        except Exception as e:
            logging.warning(f"db.json o'qib bo'lmadi: {e}")
    return {"kinolar": {}, "balans": {}, "users": [], "admin_id": None}


def save():
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(DB, f, ensure_ascii=False)


DB = load()


def is_admin(u):
    return (u.username or "").lower() == ADMIN.lower()


def som(n):
    return f"{n:,}".replace(",", " ")


# ---------------- HOLATLAR ----------------
class KinoS(StatesGroup):
    kod = State()


class TopupS(StatesGroup):
    chek = State()


class AdmS(StatesGroup):
    fayl = State()
    kod = State()
    del_kod = State()
    bal_id = State()
    bal_sum = State()


# ---------------- KLAVIATURALAR ----------------
def pastki_klaviatura():
    return ReplyKeyboardMarkup(
        keyboard=[
            [K(text="📋 Menyu")],
            [K(text="💰 Balans")],
            [K(text="👤 Owner"), K(text="✅ Isbot kanal")],
        ],
        resize_keyboard=True,
    )


def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [B(text="⭐ Stars", callback_data="stars"),
         B(text="💎 Premium", callback_data="premium")],
        [B(text="🎮 PUBG UC", callback_data="uc"),
         B(text="🔥 Popularity", callback_data="pop")],
        [B(text="🎬 Kino", callback_data="kino")],
        [B(text="🤖 Bot yasab berish", callback_data="botyasash")],
    ])


def pastki():
    return [
        [B(text="➕ Ko'proq", url=PROFIL)],
        [B(text="🛒 Sotib olish", url=PROFIL)],
        [B(text="⬅️ Orqaga", callback_data="back")],
    ]


def bolim_menu(key):
    rows = [[B(text=f"{nom} — {narx} so'm", url=KANAL_LINK)]
            for nom, narx in BOLIMLAR[key][2]]
    return InlineKeyboardMarkup(inline_keyboard=rows + pastki())


def pop_menu():
    rows = [[B(text="🟢 Mini", callback_data="noop"),
             B(text="🔵 Yirik", callback_data="noop")]]
    for (a, pa), (b, pb) in zip(MINI, YIRIK):
        rows.append([B(text=f"{a} — {pa}", url=KANAL_LINK),
                     B(text=f"{b} — {pb}", url=KANAL_LINK)])
    return InlineKeyboardMarkup(inline_keyboard=rows + pastki())


def bot_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [B(text="👥 Referal bot", url=BOT_KANALLAR["referal"]),
         B(text="📢 Reklama bot", url=BOT_KANALLAR["reklama"])],
        [B(text="🛒 Savdo bot", url=BOT_KANALLAR["savdo"]),
         B(text="🎮 O'yin bot", url=BOT_KANALLAR["oyin"])],
        [B(text="⬅️ Orqaga", callback_data="back")],
    ])


def obuna_menu(yoq):
    rows = [[B(text=f"📢 @{k}", url=f"https://t.me/{k}")] for k in yoq]
    rows.append([B(text="✅ Tekshirish", callback_data="check")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def adm_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [B(text="➕ Kino qo'shish", callback_data="a_add")],
        [B(text="🗑 Kino o'chirish", callback_data="a_del")],
        [B(text="💰 Balans qo'shish", callback_data="a_bal")],
        [B(text="📊 Statistika", callback_data="a_stat")],
    ])


# ---------------- OBUNA TEKSHIRUVI ----------------
async def obuna_yoq(user_id):
    yoq = []
    for k in MAJBURIY:
        try:
            a = await bot.get_chat_member(f"@{k}", user_id)
            if a.status in ("left", "kicked"):
                yoq.append(k)
        except Exception as e:
            logging.warning(f"Obuna tekshirib bo'lmadi ({k}): {e}")
    return yoq


async def asosiy(msg: types.Message, user_id: int):
    yoq = await obuna_yoq(user_id)
    if yoq:
        await msg.answer(
            "❗ Botdan foydalanish uchun avval quyidagi kanallarga obuna bo'ling, "
            "keyin «Tekshirish» tugmasini bosing:",
            reply_markup=obuna_menu(yoq),
        )
        return
    await msg.answer("Pastdagi tugmalardan ham foydalanishingiz mumkin 👇",
                     reply_markup=pastki_klaviatura())
    await msg.answer(SALOM, reply_markup=main_menu())


# ---------------- ASOSIY BUYRUQLAR ----------------
@dp.message(Command("start"))
async def start(m: types.Message, state: FSMContext):
    await state.clear()
    if m.from_user.id not in DB["users"]:
        DB["users"].append(m.from_user.id)
        save()
    await asosiy(m, m.from_user.id)


@dp.message(F.text == "📋 Menyu")
async def menyu(m: types.Message, state: FSMContext):
    await state.clear()
    await asosiy(m, m.from_user.id)


@dp.message(F.text == "👤 Owner")
async def owner(m: types.Message, state: FSMContext):
    await state.clear()
    kb = InlineKeyboardMarkup(inline_keyboard=[[B(text="👤 Owner profili", url=PROFIL)]])
    await m.answer("Owner bilan bog'lanish uchun bosing 👇", reply_markup=kb)


@dp.message(F.text == "✅ Isbot kanal")
async def isbot(m: types.Message, state: FSMContext):
    await state.clear()
    kb = InlineKeyboardMarkup(inline_keyboard=[[B(text="✅ Isbot kanalga o'tish", url=ISBOT_LINK)]])
    await m.answer("Mijozlarimiz fikrlari va isbotlar 👇", reply_markup=kb)


# ---------------- KINO ----------------
@dp.callback_query(F.data == "kino")
async def kino(c: types.CallbackQuery, state: FSMContext):
    yoq = await obuna_yoq(c.from_user.id)
    if yoq:
        await c.answer("Avval kanalga obuna bo'ling ❌", show_alert=True)
        return
    await state.set_state(KinoS.kod)
    await c.message.answer("🎬 Kino kodini yuboring:")
    await c.answer()


@dp.message(KinoS.kod, F.text)
async def kino_kod(m: types.Message, state: FSMContext):
    k = DB["kinolar"].get(m.text.strip())
    if not k:
        await m.answer("❌ Bunday kod topilmadi. Qayta yuboring:")
        return
    await state.clear()
    if k["type"] == "video":
        await m.answer_video(k["id"], caption=k.get("cap"))
    else:
        await m.answer_document(k["id"], caption=k.get("cap"))


# ---------------- BALANS ----------------
@dp.message(F.text == "💰 Balans")
async def balans(m: types.Message, state: FSMContext):
    await state.clear()
    b = DB["balans"].get(str(m.from_user.id), 0)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [B(text="➕ Balans to'ldirish", callback_data="topup")]])
    await m.answer(f"💰 Sizning balansingiz: {som(b)} so'm", reply_markup=kb)


@dp.callback_query(F.data == "topup")
async def topup(c: types.CallbackQuery, state: FSMContext):
    await state.set_state(TopupS.chek)
    await c.message.answer(
        f"💳 Karta: {KARTA_RAQAM}\n"
        f"👤 Karta egasi: {KARTA_EGASI}\n\n"
        "To'lov qilib, chekni (rasm) shu yerga yuboring 👇"
    )
    await c.answer()


@dp.message(TopupS.chek, F.photo)
async def chek(m: types.Message, state: FSMContext):
    if not DB.get("admin_id"):
        await m.answer("Admin hozircha ulanmagan, keyinroq urinib ko'ring.")
        return
    await bot.send_photo(
        DB["admin_id"], m.photo[-1].file_id,
        caption=f"🧾 Yangi chek\nID: {m.from_user.id}\n@{m.from_user.username or '-'}",
    )
    await state.clear()
    await m.answer("✅ Chek adminga yuborildi. Tez orada balansingiz to'ldiriladi.")


@dp.message(TopupS.chek)
async def chek_xato(m: types.Message):
    await m.answer("Iltimos, chekni rasm (screenshot) ko'rinishida yuboring 📷")


# ---------------- ADMIN PANEL ----------------
@dp.message(Command("admin"))
async def admin(m: types.Message, state: FSMContext):
    if not is_admin(m.from_user):
        return
    await state.clear()
    DB["admin_id"] = m.chat.id
    save()
    await m.answer("🛠 Admin panel", reply_markup=adm_menu())


@dp.callback_query(F.data.startswith("a_"))
async def adm_cb(c: types.CallbackQuery, state: FSMContext):
    if not is_admin(c.from_user):
        await c.answer("Ruxsat yo'q", show_alert=True)
        return
    d = c.data
    if d == "a_add":
        await state.set_state(AdmS.fayl)
        await c.message.answer("🎬 Kino faylini (video) yuboring:")
    elif d == "a_del":
        await state.set_state(AdmS.del_kod)
        await c.message.answer("O'chiriladigan kino kodini yuboring:")
    elif d == "a_bal":
        await state.set_state(AdmS.bal_id)
        await c.message.answer("Foydalanuvchi ID sini yuboring:")
    elif d == "a_stat":
        await c.message.answer(
            f"👥 Foydalanuvchilar: {len(DB['users'])}\n🎬 Kinolar: {len(DB['kinolar'])}")
    await c.answer()


@dp.message(AdmS.fayl, F.video | F.document)
async def adm_fayl(m: types.Message, state: FSMContext):
    if m.video:
        await state.update_data(id=m.video.file_id, type="video")
    else:
        await state.update_data(id=m.document.file_id, type="doc")
    await state.update_data(cap=m.caption)
    await state.set_state(AdmS.kod)
    await m.answer("Endi shu kino uchun kod yozing (masalan: 101):")


@dp.message(AdmS.kod, F.text)
async def adm_kod(m: types.Message, state: FSMContext):
    d = await state.get_data()
    kod = m.text.strip()
    DB["kinolar"][kod] = {"id": d["id"], "type": d["type"], "cap": d.get("cap")}
    save()
    await state.clear()
    await m.answer(f"✅ Kino qo'shildi. Kod: {kod}")


@dp.message(AdmS.del_kod, F.text)
async def adm_del(m: types.Message, state: FSMContext):
    if DB["kinolar"].pop(m.text.strip(), None):
        save()
        await m.answer("🗑 O'chirildi.")
    else:
        await m.answer("Bunday kod yo'q.")
    await state.clear()


@dp.message(AdmS.bal_id, F.text)
async def adm_bal_id(m: types.Message, state: FSMContext):
    if not m.text.strip().isdigit():
        await m.answer("Faqat raqam yuboring:")
        return
    await state.update_data(uid=m.text.strip())
    await state.set_state(AdmS.bal_sum)
    await m.answer("Summani yuboring (so'm):")


@dp.message(AdmS.bal_sum, F.text)
async def adm_bal_sum(m: types.Message, state: FSMContext):
    s = m.text.strip().replace(" ", "")
    if not s.lstrip("-").isdigit():
        await m.answer("Faqat raqam yuboring:")
        return
    uid = (await state.get_data())["uid"]
    DB["balans"][uid] = DB["balans"].get(uid, 0) + int(s)
    save()
    await state.clear()
    await m.answer(f"✅ Balans yangilandi: {som(DB['balans'][uid])} so'm")
    try:
        await bot.send_message(int(uid), f"✅ Balansingiz {som(int(s))} so'mga to'ldirildi!")
    except Exception:
        pass


# ---------------- INLINE TUGMALAR ----------------
@dp.callback_query(F.data == "check")
async def check(c: types.CallbackQuery):
    yoq = await obuna_yoq(c.from_user.id)
    if yoq:
        await c.answer("Hali hamma kanallarga obuna bo'lmadingiz ❌", show_alert=True)
        return
    await c.message.delete()
    await asosiy(c.message, c.from_user.id)
    await c.answer()


@dp.callback_query(F.data.in_(list(BOLIMLAR.keys())))
async def bolim(c: types.CallbackQuery):
    await c.message.edit_text(BOLIMLAR[c.data][1], reply_markup=bolim_menu(c.data))
    await c.answer()


@dp.callback_query(F.data == "pop")
async def pop(c: types.CallbackQuery):
    await c.message.edit_text("🔥 PUBG Popularity — paketni tanlang:", reply_markup=pop_menu())
    await c.answer()


@dp.callback_query(F.data == "botyasash")
async def botyasash(c: types.CallbackQuery):
    await c.message.edit_text(
        "🤖 Bot yasab berish\n\n"
        "💬 Narxlar bot turiga qarab ega bilan kelishiladi.\n\n"
        "Kerakli bot turini tanlang 👇",
        reply_markup=bot_menu(),
    )
    await c.answer()


@dp.callback_query(F.data == "noop")
async def noop(c: types.CallbackQuery):
    await c.answer()


@dp.callback_query(F.data == "back")
async def back(c: types.CallbackQuery):
    await c.message.edit_text(SALOM, reply_markup=main_menu())
    await c.answer()


async def main():
    await dp.start_polling(bot)


asyncio.run(main())
