import asyncio
import logging
import json
import os

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton as B,
    ReplyKeyboardMarkup, KeyboardButton as K,
)

logging.basicConfig(level=logging.INFO)

TOKEN = '9021755533:AAET2nXh_7jRQyVkSxfMMUX2iABhJDxSHxc'
ADMIN = "boezl"
KANAL = "tengebankim"
ISBOT = "otzivlarstaar"

MAJBURIY = ["tengebankim"]

PROFIL = f"https://t.me/{ADMIN}"
KANAL_LINK = f"https://t.me/{KANAL}"
ISBOT_LINK = f"https://t.me/{ISBOT}"

DB = "database.json"

def load_db():
    if os.path.exists(DB):
        try:
            with open(DB, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {"users": [], "kinolar": {}}

data = load_db()
states = {}

def save_db():
    with open(DB, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

bot = Bot(token=TOKEN)
dp = Dispatcher()

SALOM = (
    "Assalomu alaykum! 👋\n"
    "Arzon stars botiga xush kelibsiz!\n\n"
    "⭐ Telegram Stars\n"
    "💎 Telegram Premium\n"
    "🎮 PUBG UC\n"
    "🔥 PUBG Popularity\n"
    "🎬 Kino kodlari\n"
    "🚀 Nakrutka\n\n"
    "Kerakli bo'limni tanlang 👇"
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
    "premium": ("💎 Premium", "💎 Telegram Premium:", [
        ("3 oy", "159 000"),
        ("6 oy", "219 000"),
        ("12 oy", "390 000"),
    ]),
    "uc": ("🎮 PUBG UC", "🎮 PUBG Mobile UC:", [
        ("60 UC", "11 000"),
        ("120 UC", "22 000"),
        ("325 UC", "50 000"),
    ]),
}

MINI = [("3k", "2 000"), ("5k", "3 000"),
        ("10k", "7 000"), ("15k", "10 000")]
YIRIK = [("20k", "13 000"), ("30k", "21 000"),
         ("🔥 ULT 50k", "40 000"), ("100k", "80 000")]


def adminmi(user):
    return user.username and user.username.lower() == ADMIN.lower()


def add_user(user_id):
    if user_id not in data["users"]:
        data["users"].append(user_id)
        save_db()


def pastki_klaviatura():
    return ReplyKeyboardMarkup(
        keyboard=[
            [K(text="📋 Menyu")],
            [K(text="👤 Owner"), K(text="✅ Isbot kanal")],
        ],
        resize_keyboard=True,
    )


def main_menu():
    rows = [[B(text=v[0], callback_data=k)]
            for k, v in BOLIMLAR.items()]
    rows += [
        [B(text="🔥 PUBG Popularity", callback_data="pop")],
        [B(text="🎬 Kino kodlari", callback_data="kino")],
        [B(text="🚀 Nakrutka", callback_data="nakrutka")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def pastki():
    return [
        [B(text="➕ Ko'proq", url=PROFIL)],
        [B(text="🛒 Sotib olish", url=PROFIL)],
        [B(text="⬅️ Orqaga", callback_data="back")],
    ]


def bolim_menu(key):
    rows = [[B(text=f"{n} — {p} so'm", url=KANAL_LINK)]
            for n, p in BOLIMLAR[key][2]]
    return InlineKeyboardMarkup(inline_keyboard=rows + pastki())


def pop_menu():
    rows = []
    for (a, pa), (b, pb) in zip(MINI, YIRIK):
        rows.append([
            B(text=f"{a} — {pa}", url=KANAL_LINK),
            B(text=f"{b} — {pb}", url=KANAL_LINK)
        ])
    return InlineKeyboardMarkup(inline_keyboard=rows + pastki())


def admin_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [B(text="📊 Statistika", callback_data="stat")],
        [B(text="🎬 Kino qo'shish", callback_data="addkino")],
        [B(text="🗑 Kino o'chirish", callback_data="delkino")],
        [B(text="📢 Xabar yuborish", callback_data="broadcast")],
        [B(text="📋 Kinolar ro'yxati", callback_data="listkino")],
    ])


def obuna_menu(yoq):
    rows = [[B(text=f"📢 @{k}", url=f"https://t.me/{k}")]
            for k in yoq]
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
            logging.warning(f"Obuna tekshirish xatosi: {e}")
    return yoq


async def asosiy(msg, user_id):
    yoq = await obuna_yoq(user_id)
    if yoq:
        await msg.answer(
            "❗ Avval kanallarga obuna bo'ling:",
            reply_markup=obuna_menu(yoq)
        )
        return

    await msg.answer(
        "Pastdagi tugmalardan foydalaning 👇",
        reply_markup=pastki_klaviatura()
    )
    await msg.answer(SALOM, reply_markup=main_menu())


@dp.message(Command("start"))
async def start(m: types.Message):
    add_user(m.from_user.id)
    states.pop(m.from_user.id, None)
    await asosiy(m, m.from_user.id)


@dp.message(Command("admin"))
async def admin(m: types.Message):
    if not adminmi(m.from_user):
        return
    states.pop(m.from_user.id, None)
    await m.answer("👑 Admin panel", reply_markup=admin_menu())


@dp.message(lambda m: m.text == "📋 Menyu")
async def menyu(m: types.Message):
    states.pop(m.from_user.id, None)
    await asosiy(m, m.from_user.id)


@dp.message(lambda m: m.text == "👤 Owner")
async def owner(m: types.Message):
    await m.answer(
        "Owner bilan bog'lanish:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [B(text="👤 Owner profili", url=PROFIL)]
        ])
    )


@dp.message(lambda m: m.text == "✅ Isbot kanal")
async def isbot(m: types.Message):
    await m.answer(
        "Mijozlar fikrlari:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [B(text="✅ Isbot kanal", url=f"https://t.me/{ISBOT}")]
        ])
    )


@dp.callback_query(lambda c: c.data == "check")
async def check(c: types.CallbackQuery):
    yoq = await obuna_yoq(c.from_user.id)
    if yoq:
        await c.answer("Hali obuna bo'lmagansiz ❌", show_alert=True)
        return
    await c.message.delete()
    await asosiy(c.message, c.from_user.id)
    await c.answer()


@dp.callback_query(lambda c: c.data in BOLIMLAR)
async def bolim(c: types.CallbackQuery):
    await c.message.edit_text(
        BOLIMLAR[c.data][1],
        reply_markup=bolim_menu(c.data)
    )
    await c.answer()


@dp.callback_query(lambda c: c.data == "pop")
async def pop(c: types.CallbackQuery):
    await c.message.edit_text(
        "🔥 PUBG Popularity — paketni tanlang:",
        reply_markup=pop_menu()
    )
    await c.answer()


@dp.callback_query(lambda c: c.data == "back")
async def back(c: types.CallbackQuery):
    await c.message.edit_text(SALOM, reply_markup=main_menu())
    await c.answer()


# KINO BO'LIMI

@dp.callback_query(lambda c: c.data == "kino")
async def kino(c: types.CallbackQuery):
    states[c.from_user.id] = "find_kino"
    await c.message.answer("🎬 Kino kodini kiriting:")
    await c.answer()


# NAKRUTKA BO'LIMI

@dp.callback_query(lambda c: c.data == "nakrutka")
async def nakrutka(c: types.CallbackQuery):
    await c.message.answer(
        "🚀 Nakrutka xizmatlari\n\n"
        "Xizmatlar tez orada ulanadi.\n"
        "Buyurtma uchun owner bilan bog'laning:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [B(text="👤 Bog'lanish", url=PROFIL)]
        ])
    )
    await c.answer()


# ADMIN STATISTIKA

@dp.callback_query(lambda c: c.data == "stat")
async def stat(c: types.CallbackQuery):
    if not adminmi(c.from_user):
        return
    await c.message.answer(
        f"📊 Statistika\n\n"
        f"👥 Foydalanuvchilar: {len(data['users'])}\n"
        f"🎬 Kinolar: {len(data['kinolar'])}"
    )
    await c.answer()


# KINO QO'SHISH

@dp.callback_query(lambda c: c.data == "addkino")
async def addkino(c: types.CallbackQuery):
    if not adminmi(c.from_user):
        return
    states[c.from_user.id] = "add_code"
    await c.message.answer("🎬 Yangi kino uchun kod yubor:")
    await c.answer()


# KINO O'CHIRISH

@dp.callback_query(lambda c: c.data == "delkino")
async def delkino(c: types.CallbackQuery):
    if not adminmi(c.from_user):
        return
    states[c.from_user.id] = "delete_code"
    await c.message.answer("O'chirmoqchi bo'lgan kino kodini yubor:")
    await c.answer()


@dp.callback_query(lambda c: c.data == "listkino")
async def listkino(c: types.CallbackQuery):
    if not adminmi(c.from_user):
        return
    kinolar = data["kinolar"]
    if not kinolar:
        await c.message.answer("Hozircha kinolar yo'q.")
    else:
        await c.message.answer(
            "🎬 Kino kodlari:\n" +
            "\n".join(kinolar.keys())
        )
    await c.answer()


# XABAR TARQATISH

@dp.callback_query(lambda c: c.data == "broadcast")
async def broadcast(c: types.CallbackQuery):
    if not adminmi(c.from_user):
        return
    states[c.from_user.id] = "broadcast"
    await c.message.answer("📢 Hammaga yuboriladigan xabarni yoz:")
    await c.answer()


# ADMIN VA FOYDALANUVCHI XABARLARI

@dp.message()
async def messages(m: types.Message):
    uid = m.from_user.id
    state = states.get(uid)

    if not m.text and not m.video and not m.document:
        return

    if state == "find_kino":
        code = m.text.strip()
        item = data["kinolar"].get(code)
        states.pop(uid, None)

        if not item:
            await m.answer("❌ Bunday kino kodi topilmadi.")
            return

        if item["type"] == "video":
            await bot.send_video(uid, item["file_id"])
        else:
            await bot.send_document(uid, item["file_id"])
        return

    if not adminmi(m.from_user):
        return

    if state == "add_code":
        if not m.text:
            await m.answer("Avval kino kodini matn qilib yubor.")
            return

        code = m.text.strip()
        states[uid] = "add_video"
        data["_new_code"] = code
        save_db()
        await m.answer(
            f"✅ Kod: {code}\n"
            "Endi kino videosini yoki Telegram kanaldan forward qilingan videoni yubor."
        )
        return

    if state == "add_video":
        code = data.get("_new_code")

        if m.video:
            file_id = m.video.file_id
            file_type = "video"
        elif m.document:
            file_id = m.document.file_id
            file_type = "document"
        else:
            await m.answer("❌ Video yoki video fayl yubor.")
            return

        data["kinolar"][code] = {
            "file_id": file_id,
            "type": file_type
        }
        data.pop("_new_code", None)
        save_db()
        states.pop(uid, None)
        await m.answer(f"✅ {code} kodli kino saqlandi!")
        return

    if state == "delete_code":
        code = m.text.strip()
        if code in data["kinolar"]:
            del data["kinolar"][code]
            save_db()
            await m.answer("🗑 Kino o'chirildi.")
        else:
            await m.answer("Bunday kod topilmadi.")
        states.pop(uid, None)
        return

    if state == "broadcast":
        states.pop(uid, None)
        count = 0
        for user_id in data["users"]:
            try:
                await bot.copy_message(
                    chat_id=user_id,
                    from_chat_id=m.chat.id,
                    message_id=m.message_id
                )
                count += 1
            except Exception:
                pass
        await m.answer(f"✅ Xabar {count} kishiga yuborildi.")
        return


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
