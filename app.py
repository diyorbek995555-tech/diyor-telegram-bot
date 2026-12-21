import asyncio
import json
import logging
import html
import os

from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command, CommandObject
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
TOKEN = "9021755533:AAECkbCMr3QaGpZPwZ5LvY4X_eKrSE1Z99A"
ADMIN = 'boezl'
ADMIN_ID = 8853711771   # admin Telegram ID (cheklar shu akkauntga keladi)
KANAL = 'e_bolimining_marvaridi_3_fasl_2'
ISBOT = 'otzivlarstaar'

# To'lov uchun karta ma'lumotlari
KARTA_RAQAM = "5614 6817 1503 8380"   # o'zingiz yozing
KARTA_EGASI = "O.H"

# Majburiy obuna kanallari (@ siz). Kerak bo'lsa yana qo'shing
MAJBURIY = ['e_bolimining_marvaridi_3_fasl_2']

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

# VPN kodlari (Happ uchun). Yangi VPN qo'shish uchun shu yerga yana bir qator yozing
VPNLAR = {
    "1": {
        "nom": "VPN 1", "kun": 2, "narx": 4000,
        "kod": "happ://crypt4/hMOxpBaB+/Ic8DhP35QlhfrVLu30neWzGp2R9cRTtIJhyWqESnAqx0mbExEsnTRyaLCoR+73VdyFgdPe+TooFzoa36HYYfekaAezvmvdxiYFuMENaV0ZhFAN9zy9T6nOP1peaB0LHkIGSKa/FPyh5Y/y8huus+Qwa6Oh6IM+Nw0g3j5q2tlOB3jaxNBMuqtTTuJrByt7G5muZr6OQMs/K2VzG7Q+mhBdyfNcLGUqSQORDEaJjbID4RY8KCvcR3d4QfFrEdSb7HuA9mEVVVD8Y2d9Y5+bGSk22eARPjaeAl3Do1i+0lQZbWBkyHX2B+hzTJ8HSaNnF4cWvs8rcYmMXAkyXm7dxe5bXX6e8HTq/nK3q3LDZmwH4CNFCumMJXEGa5DElg1UU4E7ZkKGVkStMf0qUc75CHY4DUTVC63GrAR1TJVInV0T6IpQe6QcF/wSwBaBK4yNKOqGICMNULWCZ+bvyE2SFD7VPb6htYFLsh3zuOtdaxMYwVo/YMW2XlyCTQ3emvR7cqX6MwvdEHzsfmbCwMzDZMxMKboHjHoUF0Tp/pUtnNctL+tTIoIrvhwLQkrTT6ozx749O4ODVnLzyCtB1Mb34nqoUkp1UfV9bZ/Sv9+pucD8yw2wA2QFNm3c0w/B9WODNqVVYnmJ6jwr9D/GlNXGch7cOTur/huuEaY=",
    },
    "2": {
        "nom": "VPN 2", "kun": 2, "narx": 4000,
        "kod": "happ://crypt4/yHj30TvsX3slv9bXV0VxEVw0l7kVLckwi+qij46WOIVh5HZwZi1oPw/YovFRClihUH67XJIQLLQ4HMwp4V/pa7eMq/EWZwuGe+ZYBMnXDkDTb/pjvLxW0DcvSECQIZL4NL4gCfr4Xw3d/fMzleM7Ne0OgXSxY+yvQZnMQB32K0gigLE12I6o/Xi5TOcgIoDhE/rAEFzH9E9HCsfjqRM7P/7i3j7NAZltToiqAaz/7WQ9kn7kBgysxjs6ntyZ2AplVdjbNl82M2ZMgQhDXnOkJBYqUQIaUVPBla8kR5A8zs7WwwbeB6uDRrdfJtFxAt8W639hZSRbP8a9Tj0xtx50tVSygUB/7Rt+un/FANW/Dy/xwW10OlOBprxOXAsgwQkLuBRDuTCq8ivmukzVHk5pZ9BWndHxS7NpyS8bFOb3AbnIZUbqR34sV8RXBbh/pfJmcmQvNTnXDXKFp8oUkBUug+MJgTYcTkEdGUoFCDlazYoptbreWXouB/vtX81Lu2nFEeXMTn8UTH9Mqw8qIm0KT5HKfJt4MwJhIX2rdGDqzCtpuA3CO9Ext7WSJmOLATZ2IY/m+MrSizeHj5DaLvb04IYmD7jd7DBM7YqSGYvQblqKlhqdTHefYjkNmtlDgLe9cyfEcdqo12So4Nxn5R/EolOdIbCbWRrUj2RCZTAE7PU=",
    },
}

# Sotiladigan nomerlar. Yangi nomer qo'shish uchun ro'yxatga yana bir qator yozing
# (id har bir nomer uchun boshqacha bo'lsin). Har bir nomer faqat 1 marta sotiladi.
NOMERLAR = {
    "spam": [
        {"id": "bd1", "davlat": "Bangladesh", "bayroq": "🇧🇩", "raqam": "+8801622018233", "narx": 3000},
    ],
    "spamsiz": [
        {"id": "us1", "davlat": "AQSh", "bayroq": "🇺🇸", "raqam": "+17473803275", "narx": 7000},
    ],
}
NOMER_TUR = {"spam": "⚠️ Spamli nomerlar", "spamsiz": "✅ Spamsiz nomerlar"}

# Referal sozlamalari
REF_STARS = 2                      # har bir yangi odam uchun
YECH_VARIANTLAR = [15, 25, 50, 100]  # yechish miqdorlari (eng kichigi = minimal)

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
    "🎮 O'yin izla\n"
    "🤖 Bot yasab berish\n"
    "🌐 VPN\n"
    "📱 Nomer sotib olish\n"
    "👥 Referal (Stars ishlash)\n\n"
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
            d.setdefault("sotib", {})
            d.setdefault("ref_stars", {})
            d.setdefault("ref_soni", {})
            d.setdefault("nomer_sotilgan", [])
            d.setdefault("admin_id", None)
            d.setdefault("oyinlar", {})
            return d
        except Exception as e:
            logging.warning(f"db.json o'qib bo'lmadi: {e}")
    return {"kinolar": {}, "balans": {}, "users": [], "sotib": {}, "ref_stars": {}, "ref_soni": {},
            "nomer_sotilgan": [], "admin_id": None, "oyinlar": {}}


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


class OyinS(StatesGroup):
    kod = State()


class AdmS(StatesGroup):
    fayl = State()
    kod = State()
    narx = State()
    del_kod = State()
    bal_id = State()
    bal_sum = State()
    nk = State()
    ny = State()
    st_id = State()
    st_sum = State()
    info_id = State()
    xabar = State()
    oy_fayl = State()
    oy_kod = State()
    oy_del = State()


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
        [B(text="🎮 O'yin izla", callback_data="oyin_izla")],
        [B(text="🤖 Bot yasab berish", callback_data="botyasash")],
        [B(text="🌐 VPN olish", callback_data="vpn")],
        [B(text="📱 Nomer sotib olish", callback_data="nomer")],
        [B(text="👥 Referal", callback_data="ref")],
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


def vpn_menu():
    rows = [[B(text=f"🌐 {v['nom']} — {v['kun']} kun — {som(v['narx'])} so'm",
               callback_data=f"vpn_{k}")] for k, v in VPNLAR.items()]
    rows.append([B(text="⬅️ Orqaga", callback_data="back")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def obuna_menu(yoq):
    rows = [[B(text=f"📢 @{k}", url=f"https://t.me/{k}")] for k in yoq]
    rows.append([B(text="✅ Tekshirish", callback_data="check")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def adm_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [B(text="➕ Kino qo'shish", callback_data="a_add"),
         B(text="🗑 Kino o'chirish", callback_data="a_del")],
        [B(text="🎬 Kinolar ro'yxati", callback_data="a_list"),
         B(text="💵 Kino narxi", callback_data="a_narx")],
        [B(text="💰 Balans ±", callback_data="a_bal"),
         B(text="⭐ Stars ±", callback_data="a_stars")],
        [B(text="🔍 Foydalanuvchi ma'lumoti", callback_data="a_info")],
        [B(text="📣 Hammaga xabar yuborish", callback_data="a_xabar")],
        [B(text="🎮 O'yin qo'shish", callback_data="a_oadd"),
         B(text="🗑 O'yin o'chirish", callback_data="a_odel")],
        [B(text="🎮 O'yinlar ro'yxati", callback_data="a_olist")],
        [B(text="📱 Nomerlar", callback_data="a_nomer"),
         B(text="📊 Statistika", callback_data="a_stat")],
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
async def start(m: types.Message, state: FSMContext, command: CommandObject):
    await state.clear()
    uid = m.from_user.id
    if uid not in DB["users"]:
        DB["users"].append(uid)
        arg = command.args or ""
        if arg.startswith("ref_") and arg[4:].isdigit():
            ref = int(arg[4:])
            if ref != uid and ref in DB["users"]:
                r = str(ref)
                DB["ref_stars"][r] = DB["ref_stars"].get(r, 0) + REF_STARS
                DB["ref_soni"][r] = DB["ref_soni"].get(r, 0) + 1
                try:
                    await bot.send_message(
                        ref, f"🎉 Yangi odam sizning havolangiz orqali keldi!\n"
                             f"+{REF_STARS} ⭐ | Balans: {DB['ref_stars'][r]} ⭐")
                except Exception:
                    pass
        save()
    await asosiy(m, uid)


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


async def kino_yubor(msg: types.Message, k):
    if k["type"] == "video":
        await msg.answer_video(k["id"], caption=k.get("cap"))
    else:
        await msg.answer_document(k["id"], caption=k.get("cap"))


@dp.message(KinoS.kod, F.text)
async def kino_kod(m: types.Message, state: FSMContext):
    kod = m.text.strip()
    k = DB["kinolar"].get(kod)
    if not k:
        await m.answer("❌ Bunday kod topilmadi. Qayta yuboring:")
        return
    await state.clear()

    narx = k.get("narx", 0)
    uid = str(m.from_user.id)
    olingan = kod in DB["sotib"].get(uid, [])

    # Pullik kino: admin va avval sotib olganlar uchun bepul
    if narx > 0 and not olingan and not is_admin(m.from_user):
        bal = DB["balans"].get(uid, 0)
        if bal < narx:
            kb = InlineKeyboardMarkup(inline_keyboard=[
                [B(text="➕ Balans to'ldirish", callback_data="topup")]])
            await m.answer(
                f"🔒 Bu kino pullik: {som(narx)} so'm\n"
                f"💰 Balansingiz: {som(bal)} so'm — yetarli emas.",
                reply_markup=kb,
            )
        else:
            kb = InlineKeyboardMarkup(inline_keyboard=[
                [B(text=f"✅ Sotib olish — {som(narx)} so'm", callback_data=f"buy_{kod}")]])
            await m.answer(
                f"🔒 Bu kino pullik: {som(narx)} so'm\n"
                f"💰 Balansingiz: {som(bal)} so'm\n\n"
                "Sotib olasizmi?",
                reply_markup=kb,
            )
        return

    await kino_yubor(m, k)


@dp.callback_query(F.data.startswith("buy_"))
async def kino_sotib(c: types.CallbackQuery):
    kod = c.data[4:]
    k = DB["kinolar"].get(kod)
    if not k:
        await c.answer("Kino topilmadi", show_alert=True)
        return
    uid = str(c.from_user.id)
    narx = k.get("narx", 0)

    if kod in DB["sotib"].get(uid, []):
        await kino_yubor(c.message, k)
        await c.answer()
        return

    bal = DB["balans"].get(uid, 0)
    if bal < narx:
        await c.answer("Balansingiz yetarli emas ❌", show_alert=True)
        return

    DB["balans"][uid] = bal - narx
    DB["sotib"].setdefault(uid, []).append(kod)
    save()
    await c.message.edit_text(
        f"✅ {som(narx)} so'm yechildi. Qolgan balans: {som(DB['balans'][uid])} so'm")
    await kino_yubor(c.message, k)
    await c.answer()


# ---------------- O'YIN IZLA ----------------
@dp.callback_query(F.data == "oyin_izla")
async def oyin_izla(c: types.CallbackQuery, state: FSMContext):
    yoq = await obuna_yoq(c.from_user.id)
    if yoq:
        await c.answer("Avval kanalga obuna bo'ling ❌", show_alert=True)
        return
    await state.set_state(OyinS.kod)
    await c.message.answer("🎮 O'yin kodini yozing (masalan: 1):")
    await c.answer()


@dp.message(OyinS.kod, F.text)
async def oyin_kod(m: types.Message, state: FSMContext):
    o = DB["oyinlar"].get(m.text.strip())
    if not o:
        await m.answer("❌ Bunday kod topilmadi. Qayta yuboring:")
        return
    await state.clear()
    await m.answer_document(o["id"], caption=o.get("cap"))


@dp.message(AdmS.oy_fayl, F.document)
async def adm_oy_fayl(m: types.Message, state: FSMContext):
    await state.update_data(oid=m.document.file_id, ocap=m.caption)
    await state.set_state(AdmS.oy_kod)
    await m.answer("Endi shu o'yin uchun kod yozing (masalan: 1):")


@dp.message(AdmS.oy_fayl)
async def adm_oy_fayl_xato(m: types.Message):
    await m.answer("APK ni «Fayl» (document) sifatida yuboring 📎")


@dp.message(AdmS.oy_kod, F.text)
async def adm_oy_kod(m: types.Message, state: FSMContext):
    kod = m.text.strip()
    d = await state.get_data()
    DB["oyinlar"][kod] = {"id": d["oid"], "cap": d.get("ocap")}
    save()
    await state.clear()
    await m.answer(f"✅ O'yin qo'shildi. Kod: {kod}")


@dp.message(AdmS.oy_del, F.text)
async def adm_oy_del(m: types.Message, state: FSMContext):
    if DB["oyinlar"].pop(m.text.strip(), None):
        save()
        await m.answer("🗑 O'chirildi.")
    else:
        await m.answer("Bunday kod yo'q.")
    await state.clear()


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


@dp.message(TopupS.chek, F.photo | F.document)
async def chek(m: types.Message, state: FSMContext):
    cap = f"🧾 Yangi chek\nID: {m.from_user.id}\n@{m.from_user.username or '-'}"
    try:
        if m.photo:
            await bot.send_photo(ADMIN_ID, m.photo[-1].file_id, caption=cap)
        else:
            await bot.send_document(ADMIN_ID, m.document.file_id, caption=cap)
    except Exception as e:
        logging.error(f"CHEK ADMINGA YUBORILMADI (ADMIN_ID={ADMIN_ID}): {e}")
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


def kino_qatori(kod, k):
    narx = k.get("narx", 0)
    narx_t = f"🔒 {som(narx)} so'm" if narx > 0 else "🆓 bepul"
    tur = "🎞" if k["type"] == "video" else "📄"
    return f"{tur} {kod} — {narx_t}"


def statistika_matn():
    k = DB["kinolar"]
    pullik = sum(1 for x in k.values() if x.get("narx", 0) > 0)
    jami_nomer = sum(len(v) for v in NOMERLAR.values())
    return (
        "📊 Statistika\n\n"
        f"👥 Foydalanuvchilar: {len(DB['users'])}\n"
        f"🎬 Kinolar: {len(k)} (🔒 pullik: {pullik}, 🆓 bepul: {len(k) - pullik})\n"
        f"🎮 O'yinlar: {len(DB['oyinlar'])}\n"
        f"💰 Mijozlar balansi jami: {som(sum(DB['balans'].values()))} so'm\n"
        f"🌐 VPN sotilgan: {len(DB.get('vpn_sotuv', []))} ta\n"
        f"📱 Nomerlar: {len(DB['nomer_sotilgan'])}/{jami_nomer} sotilgan\n"
        f"👥 Taklif qilinganlar jami: {sum(DB['ref_soni'].values())}\n"
        f"⭐ Referal Stars (yechilmagan): {sum(DB['ref_stars'].values())}"
    )


def nomer_holat():
    qator = ["📱 Nomerlar holati\n"]
    rows = []
    for tur, lst in NOMERLAR.items():
        qator.append(f"\n{NOMER_TUR[tur]}:")
        for n in lst:
            sotilgan = n["id"] in DB["nomer_sotilgan"]
            holat = "❌ sotilgan" if sotilgan else "🟢 sotuvda"
            qator.append(f"{n['bayroq']} {n['raqam']} — {som(n['narx'])} so'm — {holat}")
            if sotilgan:
                rows.append([B(text=f"♻️ {n['raqam']} ni qayta sotuvga qo'yish",
                               callback_data=f"a_nq_{n['id']}")])
    rows.append([B(text="⬅️ Admin panel", callback_data="a_menu")])
    return "\n".join(qator), InlineKeyboardMarkup(inline_keyboard=rows)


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
        await c.message.answer("💰 Balans: foydalanuvchi ID sini yuboring:")
    elif d == "a_stars":
        await state.set_state(AdmS.st_id)
        await c.message.answer("⭐ Stars: foydalanuvchi ID sini yuboring:")
    elif d == "a_info":
        await state.set_state(AdmS.info_id)
        await c.message.answer("🔍 Foydalanuvchi ID sini yuboring:")
    elif d == "a_narx":
        await state.set_state(AdmS.nk)
        await c.message.answer("💵 Narxi o'zgaradigan kino kodini yuboring:")
    elif d == "a_xabar":
        await state.set_state(AdmS.xabar)
        await c.message.answer(
            "📣 Yuboriladigan xabarni yozing (matn, rasm yoki video bo'lishi mumkin).\n"
            "⚠️ U darhol hamma foydalanuvchiga yuboriladi.\n"
            "Bekor qilish uchun /admin bosing.")
    elif d == "a_oadd":
        await state.set_state(AdmS.oy_fayl)
        await c.message.answer("🎮 APK faylni «Fayl» sifatida yuboring:")
    elif d == "a_odel":
        await state.set_state(AdmS.oy_del)
        await c.message.answer("O'chiriladigan o'yin kodini yuboring:")
    elif d == "a_olist":
        if not DB["oyinlar"]:
            await c.message.answer("Hozircha o'yin yo'q.")
        else:
            q = [f"🎮 {kod} — {o.get('cap') or 'nomsiz'}"
                 for kod, o in DB["oyinlar"].items()]
            await c.message.answer(f"🎮 O'yinlar ({len(q)} ta):\n\n" + "\n".join(q[:60]))
    elif d == "a_list":
        if not DB["kinolar"]:
            await c.message.answer("Hozircha kino yo'q.")
        else:
            qatorlar = [kino_qatori(kod, k) for kod, k in DB["kinolar"].items()]
            await c.message.answer(
                f"🎬 Kinolar ({len(qatorlar)} ta):\n\n" + "\n".join(qatorlar[:60])
                + ("\n..." if len(qatorlar) > 60 else ""))
    elif d == "a_nomer":
        text, kb = nomer_holat()
        await c.message.answer(text, reply_markup=kb)
    elif d.startswith("a_nq_"):
        nid = d[5:]
        if nid in DB["nomer_sotilgan"]:
            DB["nomer_sotilgan"].remove(nid)
            save()
        text, kb = nomer_holat()
        await c.message.edit_text(text, reply_markup=kb)
    elif d == "a_menu":
        await c.message.edit_text("🛠 Admin panel", reply_markup=adm_menu())
    elif d == "a_stat":
        await c.message.answer(statistika_matn())
    await c.answer()


@dp.message(AdmS.nk, F.text)
async def adm_nk(m: types.Message, state: FSMContext):
    kod = m.text.strip()
    k = DB["kinolar"].get(kod)
    if not k:
        await m.answer("❌ Bunday kod yo'q. Qayta yuboring:")
        return
    await state.update_data(kod=kod)
    await state.set_state(AdmS.ny)
    await m.answer(f"{kino_qatori(kod, k)}\n\nYangi narxni yozing (so'm). Bepul uchun 0:")


@dp.message(AdmS.ny, F.text)
async def adm_ny(m: types.Message, state: FSMContext):
    t = m.text.strip().replace(" ", "")
    if not t.isdigit():
        await m.answer("Faqat raqam yuboring (masalan 5000 yoki 0):")
        return
    kod = (await state.get_data())["kod"]
    DB["kinolar"][kod]["narx"] = int(t)
    save()
    await state.clear()
    await m.answer(f"✅ Yangilandi: {kino_qatori(kod, DB['kinolar'][kod])}")


@dp.message(AdmS.st_id, F.text)
async def adm_st_id(m: types.Message, state: FSMContext):
    if not m.text.strip().isdigit():
        await m.answer("Faqat raqam yuboring:")
        return
    await state.update_data(uid=m.text.strip())
    await state.set_state(AdmS.st_sum)
    await m.answer("Necha ⭐ qo'shamiz? Ayirish uchun minus bilan yozing (masalan -15):")


@dp.message(AdmS.st_sum, F.text)
async def adm_st_sum(m: types.Message, state: FSMContext):
    t = m.text.strip().replace(" ", "")
    if not t.lstrip("-").isdigit():
        await m.answer("Faqat raqam yuboring:")
        return
    uid = (await state.get_data())["uid"]
    DB["ref_stars"][uid] = DB["ref_stars"].get(uid, 0) + int(t)
    save()
    await state.clear()
    await m.answer(f"✅ Stars balansi: {DB['ref_stars'][uid]} ⭐")
    try:
        await bot.send_message(int(uid), f"⭐ Stars balansingiz yangilandi: {DB['ref_stars'][uid]} ⭐")
    except Exception:
        pass


@dp.message(AdmS.info_id, F.text)
async def adm_info(m: types.Message, state: FSMContext):
    t = m.text.strip()
    if not t.isdigit():
        await m.answer("Faqat raqam yuboring:")
        return
    await state.clear()
    vpn_soni = sum(1 for x in DB.get("vpn_sotuv", []) if str(x["uid"]) == t)
    await m.answer(
        f"🔍 Foydalanuvchi: {t}\n\n"
        f"Botda: {'✅ bor' if int(t) in DB['users'] else '❌ yo`q'}\n"
        f"💰 Balans: {som(DB['balans'].get(t, 0))} so'm\n"
        f"⭐ Referal Stars: {DB['ref_stars'].get(t, 0)} ⭐\n"
        f"👥 Taklif qilgan: {DB['ref_soni'].get(t, 0)} ta\n"
        f"🎬 Sotib olgan pullik kinolar: {len(DB['sotib'].get(t, []))} ta\n"
        f"🌐 Sotib olgan VPN: {vpn_soni} ta")


@dp.message(AdmS.xabar)
async def adm_xabar(m: types.Message, state: FSMContext):
    await state.clear()
    users = list(DB["users"])
    await m.answer(f"📣 Yuborilmoqda... ({len(users)} ta foydalanuvchi)")
    ok = xato = 0
    for u in users:
        try:
            await bot.copy_message(u, m.chat.id, m.message_id)
            ok += 1
        except Exception:
            xato += 1
        await asyncio.sleep(0.05)
    await m.answer(f"✅ Yuborildi: {ok}\n❌ Yetib bormadi: {xato}")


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
    await state.update_data(kod=m.text.strip())
    await state.set_state(AdmS.narx)
    await m.answer(
        "💵 Kino narxini yozing (so'm).\n"
        "Pullik bo'lsa: 5000\n"
        "Bepul bo'lsa: 0"
    )


@dp.message(AdmS.narx, F.text)
async def adm_narx(m: types.Message, state: FSMContext):
    t = m.text.strip().replace(" ", "")
    if not t.isdigit():
        await m.answer("Faqat raqam yuboring (masalan 5000 yoki 0):")
        return
    narx = int(t)
    d = await state.get_data()
    kod = d["kod"]
    DB["kinolar"][kod] = {"id": d["id"], "type": d["type"], "cap": d.get("cap"), "narx": narx}
    save()
    await state.clear()
    holat = f"🔒 Pullik — {som(narx)} so'm" if narx > 0 else "🆓 Bepul"
    await m.answer(f"✅ Kino qo'shildi.\nKod: {kod}\n{holat}")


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
    await m.answer("Summani yuboring (so'm). Ayirish uchun minus bilan yozing, masalan -5000:")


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


@dp.callback_query(F.data == "vpn")
async def vpn(c: types.CallbackQuery):
    await c.message.edit_text(
        "🌐 VPN olish\n\n"
        "📱 Happ uchun\n\n"
        "Kerakli VPN ni tanlang 👇",
        reply_markup=vpn_menu(),
    )
    await c.answer()


@dp.callback_query(F.data.startswith("vpn_"))
async def vpn_tanla(c: types.CallbackQuery):
    v = VPNLAR.get(c.data[4:])
    if not v:
        await c.answer("VPN topilmadi", show_alert=True)
        return
    bal = DB["balans"].get(str(c.from_user.id), 0)
    nom = f"{v['nom']} — {v['kun']} kun — {som(v['narx'])} so'm"
    if bal < v["narx"]:
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [B(text="➕ Balans to'ldirish", callback_data="topup")],
            [B(text="⬅️ Orqaga", callback_data="vpn")],
        ])
        text = (f"🌐 {nom}\n\n💰 Balansingiz: {som(bal)} so'm\n"
                "❌ Balans yetarli emas. Avval balansni to'ldiring.")
    else:
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [B(text=f"✅ Tasdiqlash — {som(v['narx'])} so'm", callback_data=f"vpnok_{c.data[4:]}")],
            [B(text="❌ Bekor qilish", callback_data="vpn")],
        ])
        text = (f"🌐 {nom}\n\n💰 Balansingiz: {som(bal)} so'm\n\n"
                f"Balansdan {som(v['narx'])} so'm yechiladi. Tasdiqlaysizmi?")
    await c.message.edit_text(text, reply_markup=kb)
    await c.answer()


@dp.callback_query(F.data.startswith("vpnok_"))
async def vpn_tasdiq(c: types.CallbackQuery):
    k = c.data[6:]
    v = VPNLAR.get(k)
    if not v:
        await c.answer("VPN topilmadi", show_alert=True)
        return
    uid = str(c.from_user.id)
    bal = DB["balans"].get(uid, 0)
    if bal < v["narx"]:
        await c.answer("Balans yetarli emas ❌", show_alert=True)
        return

    DB["balans"][uid] = bal - v["narx"]
    DB.setdefault("vpn_sotuv", []).append({"uid": c.from_user.id, "vpn": k})
    save()

    await c.message.edit_text(
        f"✅ To'lov qabul qilindi: {som(v['narx'])} so'm yechildi.\n"
        f"💰 Qolgan balans: {som(DB['balans'][uid])} so'm")
    await c.message.answer(
        f"🌐 <b>{v['nom']}</b> — {v['kun']} kun\n\n"
        f"<code>{html.escape(v['kod'])}</code>\n\n"
        "Kodni bosib nusxalang va Happ ilovasiga qo'shing.",
        parse_mode="HTML",
    )
    try:
        await bot.send_message(
            ADMIN_ID,
            f"🌐 VPN sotildi: {v['nom']} — {som(v['narx'])} so'm\n"
            f"ID: {c.from_user.id}\n@{c.from_user.username or '-'}")
    except Exception:
        pass
    await c.answer()


# ---------------- NOMER SOTIB OLISH ----------------
def nomer_topish(nid):
    for lst in NOMERLAR.values():
        for n in lst:
            if n["id"] == nid:
                return n
    return None


@dp.callback_query(F.data == "nomer")
async def nomer(c: types.CallbackQuery):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [B(text=NOMER_TUR["spam"], callback_data="nm_spam")],
        [B(text=NOMER_TUR["spamsiz"], callback_data="nm_spamsiz")],
        [B(text="⬅️ Orqaga", callback_data="back")],
    ])
    await c.message.edit_text("📱 Nomer sotib olish\n\nTurini tanlang 👇", reply_markup=kb)
    await c.answer()


@dp.callback_query(F.data.in_(["nm_spam", "nm_spamsiz"]))
async def nomer_royxat(c: types.CallbackQuery):
    tur = c.data[3:]
    rows = []
    for n in NOMERLAR[tur]:
        if n["id"] in DB["nomer_sotilgan"]:
            rows.append([B(text=f"{n['bayroq']} {n['davlat']} — ❌ Sotilgan", callback_data="noop")])
        else:
            rows.append([B(text=f"{n['bayroq']} {n['davlat']} — {som(n['narx'])} so'm",
                           callback_data=f"nb_{n['id']}")])
    rows.append([B(text="⬅️ Orqaga", callback_data="nomer")])
    await c.message.edit_text(f"{NOMER_TUR[tur]}\n\nDavlatni tanlang 👇",
                              reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
    await c.answer()


@dp.callback_query(F.data.startswith("nb_"))
async def nomer_tanla(c: types.CallbackQuery):
    nid = c.data[3:]
    n = nomer_topish(nid)
    if not n or nid in DB["nomer_sotilgan"]:
        await c.answer("Bu nomer sotilgan ❌", show_alert=True)
        return
    bal = DB["balans"].get(str(c.from_user.id), 0)
    nom = f"{n['bayroq']} {n['davlat']} — {som(n['narx'])} so'm"
    if bal < n["narx"]:
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [B(text="➕ Balans to'ldirish", callback_data="topup")],
            [B(text="⬅️ Orqaga", callback_data="nomer")],
        ])
        text = (f"📱 {nom}\n\n💰 Balansingiz: {som(bal)} so'm\n"
                "❌ Balans yetarli emas. Avval balansni to'ldiring.")
    else:
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [B(text=f"✅ Tasdiqlash — {som(n['narx'])} so'm", callback_data=f"nbok_{nid}")],
            [B(text="❌ Bekor qilish", callback_data="nomer")],
        ])
        text = (f"📱 {nom}\n\n💰 Balansingiz: {som(bal)} so'm\n\n"
                f"Balansdan {som(n['narx'])} so'm yechiladi. Tasdiqlaysizmi?")
    await c.message.edit_text(text, reply_markup=kb)
    await c.answer()


@dp.callback_query(F.data.startswith("nbok_"))
async def nomer_tasdiq(c: types.CallbackQuery):
    nid = c.data[5:]
    n = nomer_topish(nid)
    if not n or nid in DB["nomer_sotilgan"]:
        await c.answer("Bu nomer sotilgan ❌", show_alert=True)
        return
    uid = str(c.from_user.id)
    bal = DB["balans"].get(uid, 0)
    if bal < n["narx"]:
        await c.answer("Balans yetarli emas ❌", show_alert=True)
        return

    DB["balans"][uid] = bal - n["narx"]
    DB["nomer_sotilgan"].append(nid)
    save()

    await c.message.edit_text(
        f"✅ To'lov qabul qilindi: {som(n['narx'])} so'm yechildi.\n"
        f"💰 Qolgan balans: {som(DB['balans'][uid])} so'm")
    kb = InlineKeyboardMarkup(inline_keyboard=[[B(text="👤 Owner", url=PROFIL)]])
    await c.message.answer(
        f"📱 <b>Sizning nomeringiz</b>\n{n['bayroq']} {n['davlat']}\n\n"
        f"<code>{html.escape(n['raqam'])}</code>\n\n"
        "SMS kodni olish uchun egaga yozing 👇",
        parse_mode="HTML", reply_markup=kb,
    )
    try:
        await bot.send_message(
            ADMIN_ID,
            f"📱 Nomer sotildi: {n['bayroq']} {n['raqam']} — {som(n['narx'])} so'm\n"
            f"ID: {c.from_user.id}\n@{c.from_user.username or '-'}")
    except Exception:
        pass
    await c.answer()


# ---------------- REFERAL ----------------
def ref_matn(user_id, username):
    r = str(user_id)
    stars = DB["ref_stars"].get(r, 0)
    soni = DB["ref_soni"].get(r, 0)
    minimal = YECH_VARIANTLAR[0]
    text = (
        "👥 Referal dasturi\n\n"
        "Do'stlaringizni botga taklif qiling va bepul ⭐ Stars ishlang!\n\n"
        f"🎁 Har bir yangi odam uchun balansingizga {REF_STARS} ⭐ qo'shiladi.\n"
        f"💸 Minimal yechib olish: {minimal} ⭐\n\n"
        f"🔗 Sizning havolangiz:\nhttps://t.me/{username}?start=ref_{user_id}\n\n"
        "Havolani do'stlaringizga yuboring. Ular shu havola orqali botga birinchi marta "
        "kirsa, sizga ⭐ qo'shiladi.\n\n"
        f"👥 Taklif qilganlar: {soni} ta\n"
        f"⭐ Sizning balansingiz: {stars} ⭐"
    )
    rows = []
    if stars >= minimal:
        rows.append([B(text="💸 Yechib olish", callback_data="ref_yech")])
    rows.append([B(text="⬅️ Orqaga", callback_data="back")])
    return text, InlineKeyboardMarkup(inline_keyboard=rows)


@dp.callback_query(F.data == "ref")
async def ref(c: types.CallbackQuery):
    me = await bot.get_me()
    text, kb = ref_matn(c.from_user.id, me.username)
    await c.message.edit_text(text, reply_markup=kb)
    await c.answer()


@dp.callback_query(F.data == "ref_yech")
async def ref_yech(c: types.CallbackQuery):
    stars = DB["ref_stars"].get(str(c.from_user.id), 0)
    rows = [[B(text=f"💸 {n} ⭐", callback_data=f"rw_{n}") for n in YECH_VARIANTLAR[:2]],
            [B(text=f"💸 {n} ⭐", callback_data=f"rw_{n}") for n in YECH_VARIANTLAR[2:]],
            [B(text="⬅️ Orqaga", callback_data="ref")]]
    await c.message.edit_text(
        f"💸 Yechib olish\n\n⭐ Balansingiz: {stars} ⭐\n\nNecha ⭐ yechmoqchisiz?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
    await c.answer()


@dp.callback_query(F.data.startswith("rw_"))
async def ref_yech_tanla(c: types.CallbackQuery):
    n = int(c.data[3:])
    if n not in YECH_VARIANTLAR:
        await c.answer()
        return
    r = str(c.from_user.id)
    stars = DB["ref_stars"].get(r, 0)
    if stars < n:
        await c.answer(f"Sizda {stars} ⭐ bor. {n} ⭐ uchun yetarli emas ❌", show_alert=True)
        return
    DB["ref_stars"][r] = stars - n
    save()
    kb = InlineKeyboardMarkup(inline_keyboard=[[B(text="👤 Owner", url=PROFIL)]])
    await c.message.edit_text(
        f"✅ {n} ⭐ yechish so'rovi qabul qilindi.\n\n"
        "✍️ ⭐ Stars ni olish uchun egaga yozing 👇",
        reply_markup=kb)
    try:
        await bot.send_message(
            ADMIN_ID,
            f"💸 Stars yechish so'rovi: {n} ⭐\n"
            f"ID: {c.from_user.id}\n@{c.from_user.username or '-'}")
    except Exception:
        pass
    await c.answer()


@dp.message(Command("stars"))
async def adm_stars(m: types.Message, command: CommandObject):
    # Admin: /stars ID SON  (SON manfiy bo'lsa ayiradi)
    if not is_admin(m.from_user):
        return
    p = (command.args or "").split()
    if len(p) != 2 or not p[0].isdigit() or not p[1].lstrip("-").isdigit():
        await m.answer("Ishlatish: /stars ID SON\nMasalan: /stars 123456789 15")
        return
    DB["ref_stars"][p[0]] = DB["ref_stars"].get(p[0], 0) + int(p[1])
    save()
    await m.answer(f"✅ Stars balansi: {DB['ref_stars'][p[0]]} ⭐")


@dp.callback_query(F.data == "noop")
async def noop(c: types.CallbackQuery):
    await c.answer()


@dp.callback_query(F.data == "back")
async def back(c: types.CallbackQuery):
    await c.message.edit_text(SALOM, reply_markup=main_menu())
    await c.answer()


@dp.message(Command("id"))
async def my_id(m: types.Message):
    await m.answer(f"Sizning Telegram ID: {m.from_user.id}")


@dp.message(F.photo | F.document)
async def holatsiz_fayl(m: types.Message):
    await m.answer(
        "Chek yuborish uchun avval «💰 Balans» → «➕ Balans to'ldirish» tugmasini bosing, "
        "keyin chekni yuboring.")


async def main():
    await dp.start_polling(bot)


asyncio.run(main())
