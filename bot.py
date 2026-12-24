import os
import asyncio
from html import escape
from datetime import datetime, timezone, timedelta
from aiohttp import web

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)

BOT_TOKEN = "8774311832:AAHP6dnxbpNQ9adRIWQu4g6kWH-YWxWmfoc"

ADMIN_ID = 6360246658
CHANNEL_ID = "@alamvv"

ADMIN_LIST = "@efuzgarand\n@m_azeezz"

DAILY_LIMIT = 4
DELAY_SECONDS = 0

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

ads = {}
user_limits = {}

UZ_TZ = timezone(timedelta(hours=5))


def today_str():
    return datetime.now(UZ_TZ).strftime("%Y-%m-%d")


def check_limit(uid):
    if uid == ADMIN_ID:
        return True, 999

    rec = user_limits.get(uid)

    if not rec or rec["date"] != today_str():
        user_limits[uid] = {
            "date": today_str(),
            "count": 0
        }
        rec = user_limits[uid]

    rem = DAILY_LIMIT - rec["count"]
    return rem > 0, rem


def add_limit(uid):
    if uid == ADMIN_ID:
        return

    check_limit(uid)
    user_limits[uid]["count"] += 1


def has_spam(text):
    text = (text or "").lower()
    words = ("http://", "https://", "t.me/", "telegram.me/", "www.", "@")
    return any(w in text for w in words)


# ========== HOLATLAR ==========

class Sell(StatesGroup):
    photo = State()
    price = State()
    exchange = State()
    google = State()
    info = State()


class Buy(StatesGroup):
    budget = State()
    google = State()
    requirements = State()


class Drop(StatesGroup):
    price = State()


class PostChan(StatesGroup):
    message = State()


# ========== MENYULAR ==========

def kb(rows):
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=x) for x in row]
            for row in rows
        ],
        resize_keyboard=True
    )


def menu(uid=0):
    rows = [
        ["➕ E'lon berish", "📁 E'lonlarim"],
        ["👨‍💻 Adminlar", "💰 Balans"],
        ["💰 E'lon narxlari"]
    ]

    if uid == ADMIN_ID:
        rows.append(["📢 Kanalga post yuborish", "⚙️ Avto-rejim"])

    return kb(rows)


def cancel_menu():
    return kb([["❌ Bekor qilish"]])


def price_menu():
    return kb([
        ["🔄 Faqat obmen"],
        ["❌ Bekor qilish"]
    ])


def exchange_menu():
    return kb([
        ["✅ Bor", "❌ Yo'q"],
        ["❌ Bekor qilish"]
    ])


def google_menu():
    return kb([
        ["🟢 Toza", "🔗 Ulangan"],
        ["❌ Bekor qilish"]
    ])


def buy_google_menu():
    return kb([
        ["Faqat toza"],
        ["Farqi yo'q"],
        ["❌ Bekor qilish"]
    ])


# ========== E'LON MATNLARI ==========

def cap_text(a):
    admins = (
        "\n\n<blockquote>"
        "Savdoni garant adminlar bilan qiling!\n\n"
        f"{escape(ADMIN_LIST)}\n\n"
        "E'lon berish: @alamvvshop_bot1"
        "</blockquote>"
    )

    if a["tp"] == "s":
        if a["sold"]:
            return (
                "<b>#SOTILDI ✅</b>\n\n"
                f"<s>💵 Narx: {a['pr']}</s>\n"
                f"<s>♻️ Obmen: {a['ob']}</s>\n"
                f"<s>⚠️ Google & Game Center: {a['sc']}</s>\n"
                "☎️ Murojaat: Sotildi\n\n"
                f"📋 Qo'shimcha ma'lumot:\n"
                f"<blockquote>{escape(a['inf'])}</blockquote>"
                + admins
            )

        tag = (
            "<b>#FAQAT_OBMEN</b>"
            if a["pr"] == "Faqat obmen"
            else "<b>#SOTILADI</b>"
        )

        return (
            f"{tag}\n\n"
            f"💵 Narx: {a['pr']}\n"
            f"♻️ Obmen: {a['ob']}\n"
            f"⚠️ Google & Game Center: {a['sc']}\n"
            f"☎️ Murojaat: {escape(a['ct'])}\n\n"
            f"📋 Qo'shimcha ma'lumot:\n"
            f"<blockquote>{escape(a['inf'])}</blockquote>"
            + admins
        )

    tag = "<b>#OLINDI ✅</b>" if a["sold"] else "<b>#OLINADI</b>"

    return (
        f"{tag}\n\n"
        f"💵 Byudjet: {a['bg']}\n"
        f"⚠️ Google & Game Center: {a['sc']}\n"
        f"☎️ Murojaat: {escape(a['ct'])}\n\n"
        f"📋 Talablar:\n"
        f"<blockquote>{escape(a['rq'])}</blockquote>"
        + admins
    )


def ad_kb(i, a):
    if a["sold"]:
        return None

    buttons = []

    if a["tp"] == "s" and a["pr"] != "Faqat obmen" and a["dr"] > 0:
        buttons.append(
            InlineKeyboardButton(
                text=f"📉 Narxni tushirish ({a['dr']})",
                callback_data=f"dr_{i}"
            )
        )

    text = (
        "🔴 Sotildi deb belgilash"
        if a["tp"] == "s"
        else "🟢 Olindi deb belgilash"
    )

    buttons.append(
        InlineKeyboardButton(
            text=text,
            callback_data=f"dn_{i}"
        )
    )

    return InlineKeyboardMarkup(inline_keyboard=[buttons])


# ========== KANALGA JOYLASH ==========

async def publish_ad(i, delay):
    if delay > 0:
        await asyncio.sleep(delay)

    a = ads.get(i)

    if not a or a["m"]:
        return

    try:
        caption = cap_text(a)

        if a["ip"]:
            msg = await bot.send_photo(
                CHANNEL_ID,
                a["p"],
                caption=caption,
                parse_mode="HTML"
            )
        else:
            msg = await bot.send_message(
                CHANNEL_ID,
                caption,
                parse_mode="HTML"
            )

        a["m"] = msg.message_id

        kb_ad = ad_kb(i, a)

        if a["ip"]:
            await bot.send_photo(
                a["u"],
                a["p"],
                caption="🎉 <b>E'loningiz kanalga chiqdi!</b>\n\n" + caption,
                reply_markup=kb_ad,
                parse_mode="HTML"
            )
        else:
            await bot.send_message(
                a["u"],
                "🎉 <b>E'loningiz kanalga chiqdi!</b>\n\n" + caption,
                reply_markup=kb_ad,
                parse_mode="HTML"
            )

    except Exception as e:
        print("Publish error:", e)
        try:
            await bot.send_message(
                ADMIN_ID,
                f"❌ <b>Kanalga joylashda xato:</b>\n<code>{escape(str(e))}</code>",
                parse_mode="HTML"
            )
        except Exception:
            pass


# ========== BOSHLASH VA BEKOR QILISH ==========

@dp.message(CommandStart())
@dp.message(F.text == "❌ Bekor qilish")
async def start(m: types.Message, state: FSMContext):
    await state.clear()

    text = (
        "❌ Bekor qilindi."
        if m.text == "❌ Bekor qilish"
        else "⚽ <b>eFootball™ Savdo Markazi</b>\n"
             "🎁 Hozircha e'lon berish BEPUL!"
    )

    await m.answer(
        text,
        reply_markup=menu(m.from_user.id),
        parse_mode="HTML"
    )


# ========== ADMIN AVTO-REJIM ==========

@dp.message(F.text == "⚙️ Avto-rejim")
async def mode_menu(m: types.Message):
    if m.from_user.id != ADMIN_ID:
        return

    buttons = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="⚡ Darhol",
            callback_data="md_0"
        )],
        [InlineKeyboardButton(
            text="⏳ 2 daqiqa",
            callback_data="md_120"
        )]
    ])

    await m.answer(
        f"⚙️ Avto-rejim: {DELAY_SECONDS} soniya",
        reply_markup=buttons
    )


@dp.callback_query(F.data.startswith("md_"))
async def set_mode(c: types.CallbackQuery):
    global DELAY_SECONDS

    if c.from_user.id != ADMIN_ID:
        return await c.answer("Ruxsat yo'q!", show_alert=True)

    DELAY_SECONDS = int(c.data[3:])

    await c.message.edit_text(
        f"✅ Saqlandi! {DELAY_SECONDS} soniya"
    )
    await c.answer()


# ========== KANALGA POST ==========

@dp.message(F.text == "📢 Kanalga post yuborish")
async def post_start(m: types.Message, state: FSMContext):
    if m.from_user.id != ADMIN_ID:
        return

    await state.set_state(PostChan.message)
    await m.answer(
        "📢 Kanalga yuboriladigan xabarni tashlang:",
        reply_markup=cancel_menu()
    )


@dp.message(PostChan.message)
async def post_send(m: types.Message, state: FSMContext):
    if m.from_user.id != ADMIN_ID:
        return

    try:
        await m.copy_to(chat_id=CHANNEL_ID)
        await state.clear()
        await m.answer(
            "✅ Xabar kanalga yuborildi!",
            reply_markup=menu(m.from_user.id)
        )
    except Exception as e:
        await state.clear()
        await m.answer(
            f"❌ Xatolik: <code>{escape(str(e))}</code>",
            reply_markup=menu(m.from_user.id),
            parse_mode="HTML"
        )


# ========== ADMINLAR VA BALANS ==========

@dp.message(F.text == "👨‍💻 Adminlar")
async def admins(m: types.Message, state: FSMContext):
    await state.clear()

    await m.answer(
        f"♻️ <b>GARANT ADMINLAR:</b>\n\n"
        f"<blockquote>{escape(ADMIN_LIST)}</blockquote>",
        reply_markup=menu(m.from_user.id),
        parse_mode="HTML"
    )


@dp.message(F.text == "💰 E'lon narxlari")
async def prices(m: types.Message, state: FSMContext):
    await state.clear()

    await m.answer(
        "📊 <b>Narxlar:</b>\n"
        "🔺 Sotish — 3 000 so'm\n"
        "🔻 Olish — 3 000 so'm\n\n"
        "🎁 Hozircha TEKIN!\n"
        f"📌 Kunlik limit: {DAILY_LIMIT} ta",
        reply_markup=menu(m.from_user.id),
        parse_mode="HTML"
    )


@dp.message(F.text == "💰 Balans")
async def balance(m: types.Message, state: FSMContext):
    await state.clear()

    _, rem = check_limit(m.from_user.id)

    left = (
        "Cheksiz"
        if m.from_user.id == ADMIN_ID
        else f"{rem} / {DAILY_LIMIT} ta qoldi"
    )

    await m.answer(
        f"💳 Balans: 0 so'm\n"
        f"📊 Bugungi limit: {left}",
        reply_markup=menu(m.from_user.id)
    )


# ========== MENING E'LONLARIM ==========

@dp.message(F.text == "📁 E'lonlarim")
