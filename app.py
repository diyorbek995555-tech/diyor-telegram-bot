
import asyncio
import logging
import json
import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton as B,
    ReplyKeyboardMarkup, KeyboardButton as K
)

logging.basicConfig(level=logging.INFO)

TOKEN = '9021755533:AAET2nXh_7jRQyVkSxfMMUX2iABhJDxSHxc'
ADMIN = "boezl"
KANAL = "tengebankim"
ISBOT = "otzivlarstaar"

# To'lov rekvizitlarini faqat o'zing xavfsiz sozla.
PAYMENT_INFO = "To'lov rekvizitlarini admin bilan aniqlashtiring."

DB = "database.json"
MAJBURIY = ["tengebankim"]

def load_db():
    default = {
        "users": [],
        "kinolar": {},
        "balances": {},
        "topups": {},
        "orders": {}
    }
    if os.path.exists(DB):
        try:
            with open(DB, encoding="utf-8") as f:
                d = json.load(f)
                for k, v in default.items():
                    d.setdefault(k, v)
                return d
        except Exception:
            pass
    return default

data = load_db()
states = {}

def save_db():
    with open(DB, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

bot = Bot(TOKEN)
dp = Dispatcher()

def adminmi(user):
    return bool(user.username and user.username.lower() == ADMIN.lower())

def bal(uid):
    return int(data["balances"].get(str(uid), 0))

def kb(rows):
    return InlineKeyboardMarkup(inline_keyboard=rows)

def main_menu():
    return kb([
        [B(text="⭐ Stars", callback_data="stars")],
        [B(text="💎 Premium", callback_data="premium")],
        [B(text="🎮 PUBG UC", callback_data="uc")],
        [B(text="🔥 PUBG Popularity", callback_data="pop")],
        [B(text="🎬 Kino kodlari", callback_data="kino")],
        [B(text="💰 Balansim", callback_data="balance")],
        [B(text="💳 Balans to'ldirish", callback_data="topup")],
        [B(text="🚀 Nakrutka", callback_data="nakrutka")]
    ])

def admin_menu():
    return kb([
        [B(text="📊 Statistika", callback_data="stat")],
        [B(text="💳 To'lov so'rovlari", callback_data="topups")],
        [B(text="➕ Balans qo'shish", callback_data="addbal")],
        [B(text="➖ Balans ayirish", callback_data="subbal")],
        [B(text="📋 Buyurtmalar", callback_data="orders")],
        [B(text="🎬 Kino qo'shish", callback_data="addkino")],
        [B(text="🗑 Kino o'chirish", callback_data="delkino")],
        [B(text="📢 Xabar yuborish", callback_data="broadcast")]
    ])

async def obuna_yoq(uid):
    yoq = []
    for kanal in MAJBURIY:
        try:
            member = await bot.get_chat_member("@" + kanal, uid)
            if member.status in ("left", "kicked"):
                yoq.append(kanal)
        except Exception:
            yoq.append(kanal)
    return yoq

@dp.message(Command("start"))
async def start(m: types.Message):
    uid = m.from_user.id
    if uid not in data["users"]:
        data["users"].append(uid)
        save_db()

    yoq = await obuna_yoq(uid)
    if yoq:
        await m.answer(
            "Avval kanalga obuna bo'l:",
            reply_markup=kb([
                [B(text="📢 Kanal", url="https://t.me/" + x)]
                for x in yoq
            ] + [[B(text="✅ Tekshirish", callback_data="check")]])
        )
        return

    await m.answer("Xush kelibsiz! Kerakli bo'limni tanlang:",
                   reply_markup=main_menu())

@dp.message(Command("admin"))
async def admin(m: types.Message):
    if adminmi(m.from_user):
        await m.answer("👑 Admin panel", reply_markup=admin_menu())

@dp.callback_query(lambda c: c.data == "check")
async def check(c: types.CallbackQuery):
    yoq = await obuna_yoq(c.from_user.id)
    if yoq:
        await c.answer("Hali obuna bo'lmagansan.", show_alert=True)
        return
    await c.message.answer("Menyu:", reply_markup=main_menu())
    await c.answer()

@dp.callback_query(lambda c: c.data == "balance")
async def balance(c: types.CallbackQuery):
    await c.message.answer(f"💰 Balansing: {bal(c.from_user.id):,} so'm")
    await c.answer()

# BALANS TO'LDIRISH

@dp.callback_query(lambda c: c.data == "topup")
async def topup(c: types.CallbackQuery):
    states[c.from_user.id] = "topup_amount"
    await c.message.answer(
        "💳 Qancha balans to'ldirmoqchisan?\n"
        "Summani so'mda yubor. Masalan: 20000"
    )
    await c.answer()

# NAKRUTKA MENYUSI

@dp.callback_query(lambda c: c.data == "nakrutka")
async def nakrutka(c: types.CallbackQuery):
    await c.message.answer(
        "🚀 Reklama xizmatlari\n\n"
        "Instagram xizmatlari uchun reklama kampaniyasi haqida "
        "ma'lumot olish uchun owner bilan bog'lan.",
        reply_markup=kb([
            [B(text="👤 Owner", url=f"https://t.me/{ADMIN}")],
            [B(text="⬅️ Menyu", callback_data="menu")]
        ])
    )
    await c.answer()

@dp.callback_query(lambda c: c.data == "menu")
async def menu(c: types.CallbackQuery):
    await c.message.answer("Asosiy menyu:", reply_markup=main_menu())
    await c.answer()

# KINO

@dp.callback_query(lambda c: c.data == "kino")
async def kino(c: types.CallbackQuery):
    states[c.from_user.id] = "findkino"
    await c.message.answer("🎬 Kino kodini yubor:")
    await c.answer()

@dp.callback_query(lambda c: c.data == "addkino")
async def addkino(c: types.CallbackQuery):
    if not adminmi(c.from_user):
        return
    states[c.from_user.id] = "addcode"
    await c.message.answer("Kino kodini yubor:")
    await c.answer()

@dp.callback_query(lambda c: c.data == "delkino")
async def delkino(c: types.CallbackQuery):
    if not adminmi(c.from_user):
        return
    states[c.from_user.id] = "delcode"
    await c.message.answer("O'chiriladigan kodni yubor:")
    await c.answer()

# ADMIN BALANS

@dp.callback_query(lambda c: c.data in ("addbal", "subbal"))
async def balance_admin(c: types.CallbackQuery):
    if not adminmi(c.from_user):
        return
    states[c.from_user.id] = c.data
    await c.message.answer("Foydalanuvchi ID va summani yubor:\n123456789 5000")
    await c.answer()

@dp.callback_query(lambda c: c.data == "topups")
async def topups(c: types.CallbackQuery):
    if not adminmi(c.from_user):
        return
    pending = [
        (k, v) for k, v in data["topups"].items()
        if v["status"] == "pending"
    ]
    if not pending:
        await c.message.answer("Yangi to'lov so'rovi yo'q.")
    for key, item in pending:
        await c.message.answer(
            f"💳 So'rov #{key}\n"
            f"ID: {item['uid']}\n"
            f"Summa: {item['amount']:,} so'm",
            reply_markup=kb([
                [B(text="✅ Tasdiqlash", callback_data=f"approve_{key}")],
                [B(text="❌ Rad etish", callback_data=f"reject_{key}")]
            ])
        )
    await c.answer()

@dp.callback_query(lambda c: c.data.startswith("approve_"))
async def approve(c: types.CallbackQuery):
    if not adminmi(c.from_user):
        return
    key = c.data.split("_", 1)[1]
    item = data["topups"].get(key)
    if not item or item["status"] != "pending":
        await c.answer("So'rov topilmadi yoki ko'rib chiqilgan.", show_alert=True)
        return
    uid = item["uid"]
    data["balances"][str(uid)] = bal(uid) + item["amount"]
    item["status"] = "approved"
    save_db()
    await bot.send_message(uid, f"✅ To'lov tasdiqlandi. Balansing: {bal(uid):,} so'm")
    await c.message.edit_text(f"✅ #{key} tasdiqlandi.")
    await c.answer()

@dp.callback_query(lambda c: c.data.startswith("reject_"))
async def reject(c: types.CallbackQuery):
    if not adminmi(c.from_user):
        return
    key = c.data.split("_", 1)[1]
    item = data["topups"].get(key)
    if not item or item["status"] != "pending":
        await c.answer("So'rov topilmadi.", show_alert=True)
        return
    item["status"] = "rejected"
    save_db()
    await bot.send_message(item["uid"], "❌ To'lov so'roving rad etildi. Owner bilan bog'lan.")
    await c.message.edit_text(f"❌ #{key} rad etildi.")
    await c.answer()

# ADMIN BUYURTMALARI

@dp.callback_query(lambda c: c.data == "orders")
async def orders(c: types.CallbackQuery):
    if not adminmi(c.from_user):
        return
    if not data["orders"]:
        await c.message.answer("Buyurtmalar yo'q.")
    else:
        for k, v in data["orders"].items():
            await c.message.answer(
                f"Buyurtma #{k}\nID: {v['uid']}\n{v['text']}\nHolati: {v['status']}"
            )
    await c.answer()

@dp.callback_query(lambda c: c.data == "stat")
async def stat(c: types.CallbackQuery):
    if not adminmi(c.from_user):
        return
    await c.message.answer(
        f"Foydalanuvchilar: {len(data['users'])}\n"
        f"Kinolar: {len(data['kinolar'])}\n"
        f"To'lovlar: {len(data['topups'])}\n"
        f"Buyurtmalar: {len(data['orders'])}"
    )
    await c.answer()

# XABARLARNI QABUL QILISH

@dp.message()
async def messages(m: types.Message):
    uid = m.from_user.id
    state = states.get(uid)

    if state == "findkino":
        code = (m.text or "").strip()
        item = data["kinolar"].get(code)
        states.pop(uid, None)
        if not item:
            await m.answer("❌ Kino topilmadi.")
        elif item["type"] == "video":
            await bot.send_video(uid, item["file_id"])
        else:
            await bot.send_document(uid, item["file_id"])
        return

    if state == "topup_amount":
        try:
            amount = int(m.text)
            if amount < 1000 or amount > 10000000:
                raise ValueError
        except (ValueError, TypeError):
            await m.answer("Summani 1000 dan 10000000 gacha yubor.")
            return

        key = str(max([int(x) for x in data["topups"]] or [0]) + 1)
        data["topups"][key] = {
            "uid": uid,
            "amount": amount,
            "status": "pending"
        }
        states[uid] = "topup_receipt"
        save_db()
        await m.answer(
            f"💳 To'lov summasi: {amount:,} so'm\n\n"
            f"{PAYMENT_INFO}\n\n"
            "To'lov chekini rasm qilib yubor."
        )
        return

    if state == "topup_receipt":
        if not m.photo:
            await m.answer("Chek rasmini yubor.")
            return

        pending = [
            (k, v) for k, v in data["topups"].items()
            if v["uid"] == uid and v["status"] == "pending"
        ]
        if not pending:
            states.pop(uid, None)
            await m.answer("To'lov so'rovi topilmadi. Qayta urin.")
            return

        key, item = pending[-1]
        item["receipt"] = m.photo[-1].file_id
        save_db()
        states.pop(uid, None)

        await bot.send_photo(
            f"@{ADMIN}",
            m.photo[-1].file_id,
            caption=f"💳 Chek #{key}\nID: {uid}\nSumma: {item['amount']:,} so'm",
            reply_markup=kb([
                [B(text="✅ Tasdiqlash", callback_data=f"approve_{key}")],
                [B(text="❌ Rad etish", callback_data=f"reject_{key}")]
            ])
        )
        await m.answer("✅ Chek adminga yuborildi. Tekshiruvdan keyin balans tushadi.")
        return

    if not adminmi(m.from_user):
        return

    if state in ("addbal", "subbal"):
        try:
            user_id, amount = map(int, m.text.split())
            if user_id <= 0 or amount <= 0:
                raise ValueError
        except Exception:
            await m.answer("Format: 123456789 5000")
            return

        old = bal(user_id)
        if state == "subbal" and amount > old:
            await m.answer("Balansda buncha pul yo'q.")
            return

        data["balances"][str(user_id)] = (
            old + amount if state == "addbal" else old - amount
        )
        save_db()
        states.pop(uid, None)
        await m.answer(f"Yangi balans: {bal(user_id):,} so'm")
        try:
            await bot.send_message(user_id, f"Balansing yangilandi: {bal(user_id):,} so'm")
        except Exception:
            pass
        return

    if state == "addcode":
        if not m.text:
            await m.answer("Kod matn bo'lishi kerak.")
            return
        data["_new_code"] = m.text.strip()
        states[uid] = "addvideo"
        await m.answer("Endi video yoki video fayl yubor.")
        return

    if state == "addvideo":
        code = data.get("_new_code")
        if m.video:
            item = {"file_id": m.video.file_id, "type": "video"}
        elif m.document:
            item = {"file_id": m.document.file_id, "type": "document"}
        else:
            await m.answer("Video yoki video fayl yubor.")
            return
        data["kinolar"][code] = item
        data.pop("_new_code", None)
        states.pop(uid, None)
        save_db()
        await m.answer("✅ Kino saqlandi.")
        return

    if state == "delcode":
        code = (m.text or "").strip()
        if code in data["kinolar"]:
            del data["kinolar"][code]
            save_db()
            await m.answer("Kino o'chirildi.")
        else:
            await m.answer("Kod topilmadi.")
        states.pop(uid, None)
        return

    if state == "broadcast":
        states.pop(uid, None)
        sent = 0
        for user_id in data["users"]:
            try:
                await bot.copy_message(user_id, m.chat.id, m.message_id)
                sent += 1
            except Exception:
                pass
        await m.answer(f"Xabar {sent} kishiga yuborildi.")
        return

    if state == "ad_order":
        order_id = str(len(data["orders"]) + 1)
        data["orders"][order_id] = {
            "uid": uid,
            "text": m.text or "Media buyurtma",
            "status": "Yangi"
        }
        save_db()
        states.pop(uid, None)
        await m.answer("Buyurtmang adminga yuborildi.")
        try:
            await bot.send_message(
                f"@{ADMIN}",
                f"Yangi buyurtma #{order_id}\nID: {uid}\n{m.text}"
            )
        except Exception:
            pass
        return

@dp.callback_query(lambda c: c.data == "stars")
async def stars(c: types.CallbackQuery):
    await c.message.answer("⭐ Stars paketlari uchun owner bilan bog'lan.",
                           reply_markup=kb([[B(text="Owner", url=PROFIL)]]))
    await c.answer()

@dp.callback_query(lambda c: c.data == "premium")
async def premium(c: types.CallbackQuery):
    await c.message.answer("💎 Premium uchun owner bilan bog'lan.",
                           reply_markup=kb([[B(text="Owner", url=PROFIL)]]))
    await c.answer()

@dp.callback_query(lambda c: c.data == "uc")
async def uc(c: types.CallbackQuery):
    await c.message.answer("🎮 PUBG UC uchun owner bilan bog'lan.",
                           reply_markup=kb([[B(text="Owner", url=PROFIL)]]))
    await c.answer()

@dp.callback_query(lambda c: c.data == "pop")
async def pop(c: types.CallbackQuery):
    await c.message.answer("🔥 PUBG Popularity uchun owner bilan bog'lan.",
                           reply_markup=kb([[B(text="Owner", url=PROFIL)]]))
    await c.answer()

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
