import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton as B,
    ReplyKeyboardMarkup, KeyboardButton as K,
)

logging.basicConfig(level=logging.INFO)

TOKEN = '9021755533:AAET2nXh_7jRQyVkSxfMMUX2iABhJDxSHxc'
ADMIN = 'boezl'
KANAL = 'tengebankim'
ISBOT = 'otzivlarstaar'

# Majburiy obuna kanallari (@ siz). Kerak bo'lsa yana qo'shing
MAJBURIY = ['tengebankim']

PROFIL = f"https://t.me/{ADMIN}"
KANAL_LINK = f"https://t.me/{KANAL}"
ISBOT_LINK = f"https://t.me/{ISBOT}"

SALOM = (
    "Assalomu alaykum! 👋\n"
    "Arzon stars botiga xush kelibsiz!\n\n"
    "Bizda quyidagi xizmatlar bor:\n"
    "⭐ Telegram Stars\n"
    "💎 Telegram Premium\n"
    "🎮 PUBG UC\n"
    "🔥 PUBG Popularity\n\n"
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

def pastki_klaviatura():
    return ReplyKeyboardMarkup(
        keyboard=[
            [K(text="📋 Menyu")],
            [K(text="👤 Owner"), K(text="✅ Isbot kanal")],
        ],
        resize_keyboard=True,
    )

def main_menu():
    rows = [[B(text=v[0], callback_data=k)] for k, v in BOLIMLAR.items()]
    rows.append([B(text="🔥 PUBG Popularity", callback_data="pop")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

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

def obuna_menu(yoq):
    rows = [[B(text=f"📢 @{k}", url=f"https://t.me/{k}")] for k in yoq]
    rows.append([B(text="✅ Tekshirish", callback_data="check")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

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

@dp.message(Command("start"))
async def start(m: types.Message):
    await asosiy(m, m.from_user.id)

@dp.message(lambda m: m.text == "📋 Menyu")
async def menyu(m: types.Message):
    await asosiy(m, m.from_user.id)

@dp.message(lambda m: m.text == "👤 Owner")
async def owner(m: types.Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[[B(text="👤 Owner profili", url=PROFIL)]])
    await m.answer("Owner bilan bog'lanish uchun bosing 👇", reply_markup=kb)

@dp.message(lambda m: m.text == "✅ Isbot kanal")
async def isbot(m: types.Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[[B(text="✅ Isbot kanalga o'tish", url=ISBOT_LINK)]])
    await m.answer("Mijozlarimiz fikrlari va isbotlar 👇", reply_markup=kb)

@dp.callback_query(lambda c: c.data == "check")
async def check(c: types.CallbackQuery):
    yoq = await obuna_yoq(c.from_user.id)
    if yoq:
        await c.answer("Hali hamma kanallarga obuna bo'lmadingiz ❌", show_alert=True)
        return
    await c.message.delete()
    await asosiy(c.message, c.from_user.id)
    await c.answer()

@dp.callback_query(lambda c: c.data in BOLIMLAR)
async def bolim(c: types.CallbackQuery):
    await c.message.edit_text(BOLIMLAR[c.data][1], reply_markup=bolim_menu(c.data))
    await c.answer()

@dp.callback_query(lambda c: c.data == "pop")
async def pop(c: types.CallbackQuery):
    await c.message.edit_text("🔥 PUBG Popularity — paketni tanlang:", reply_markup=pop_menu())
    await c.answer()

@dp.callback_query(lambda c: c.data == "noop")
async def noop(c: types.CallbackQuery):
    await c.answer()

@dp.callback_query(lambda c: c.data == "back")
async def back(c: types.CallbackQuery):
    await c.message.edit_text(SALOM, reply_markup=main_menu())
    await c.answer()

async def main():
    await dp.start_polling(bot)

asyncio.run(main())
