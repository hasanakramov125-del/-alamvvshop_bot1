
import os 
import asyncio
from datetime import datetime, timedelta, timezone
from html import escape

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)

BOT_TOKEN = "8774311832:AAHP6dnxbpNQ9adRIWQu4g6kWH-YWxWmfoc"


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
        "E'lon berish: @alamvvshop_bot"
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

    await m.copy_to(chat_id=CHANNEL_ID)
    await state.clear()

    await m.answer(
        "✅ Xabar kanalga yuborildi!",
        reply_markup=menu(m.from_user.id)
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
async def my_ads(m: types.Message, state: FSMContext):
    await state.clear()

    user_ads = [
        (i, a) for i, a in ads.items()
        if a["u"] == m.from_user.id
    ]

    if not user_ads:
        return await m.answer(
            "📁 Sizda hozircha e'lonlar yo'q.",
            reply_markup=menu(m.from_user.id)
        )

    await m.answer(
        f"📁 E'lonlaringiz: {len(user_ads)} ta",
        reply_markup=menu(m.from_user.id)
    )

    for i, a in user_ads:
        caption = cap_text(a)
        keyboard = ad_kb(i, a) if a["m"] else None

        if a["ip"]:
            await m.answer_photo(
                a["p"],
                caption=caption,
                reply_markup=keyboard,
                parse_mode="HTML"
            )
        else:
            await m.answer(
                caption,
                reply_markup=keyboard,
                parse_mode="HTML"
            )


# ========== E'LON BOSHLASH ==========

@dp.message(F.text == "➕ E'lon berish")
async def add_ad(m: types.Message, state: FSMContext):
    await state.clear()

    if not m.from_user.username:
        return await m.answer(
            "⚠️ Telegram username o'rnating!"
        )

    ok, rem = check_limit(m.from_user.id)

    if not ok:
        return await m.answer(
            f"⛔ Bugungi limitingiz tugadi! ({DAILY_LIMIT} ta)"
        )

    buttons = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🔺 Sotish e'loni",
                callback_data="ts"
            ),
            InlineKeyboardButton(
                text="🔻 Olish e'loni",
                callback_data="tb"
            )
        ]
    ])

    await m.answer(
        f"❓ Qanday e'lon joylamoqchisiz?\n"
        f"Bugun yana {rem} ta qoldi.",
        reply_markup=buttons
    )


# ========== SOTISH E'LONI ==========

@dp.callback_query(F.data == "ts")
async def sell_start(c: types.CallbackQuery, state: FSMContext):
    await state.set_state(Sell.photo)
    await c.message.delete()

    await c.message.answer(
        "📸 1. Akkaunt rasmini yuboring:",
        reply_markup=cancel_menu()
    )
    await c.answer()


@dp.message(Sell.photo, F.photo)
async def sell_photo(m: types.Message, state: FSMContext):
    await state.update_data(p=m.photo[-1].file_id)

    await state.set_state(Sell.price)

    await m.answer(
        "💵 2. Narxini raqamlarda yozing (150000):",
        reply_markup=price_menu()
    )


@dp.message(Sell.photo)
async def sell_photo_error(m: types.Message):
    await m.answer("📸 Iltimos, rasm yuboring!")


@dp.message(Sell.price)
async def sell_price(m: types.Message, state: FSMContext):
    if m.text == "🔄 Faqat obmen":
        await state.update_data(
            pr="Faqat obmen",
            rp=0,
            ob="Bor"
        )
        await state.set_state(Sell.google)

        return await m.answer(
            "⚠️ 3. Google & Game Center holati:",
            reply_markup=google_menu()
        )

    num = (m.text or "").replace(" ", "").replace(".", "").replace(",", "")

    if not num.isdigit() or int(num) <= 0:
        return await m.answer("❌ Faqat to'g'ri raqam kiriting!")

    await state.update_data(
        pr=f"{int(num):,}".replace(",", " ") + " so'm",
        rp=int(num)
    )

    await state.set_state(Sell.exchange)

    await m.answer(
        "♻️ 3. Obmen bormi?",
        reply_markup=exchange_menu()
    )


@dp.message(Sell.exchange)
async def sell_exchange(m: types.Message, state: FSMContext):
    if m.text not in ("✅ Bor", "❌ Yo'q"):
        return await m.answer("Tugmalardan birini tanlang!")

    await state.update_data(ob=m.text.replace("✅ ", "").replace("❌ ", ""))

    await state.set_state(Sell.google)

    await m.answer(
        "⚠️ 4. Google & Game Center holati:",
        reply_markup=google_menu()
    )


@dp.message(Sell.google)
async def sell_google(m: types.Message, state: FSMContext):
    if m.text not in ("🟢 Toza", "🔗 Ulangan"):
        return await m.answer("Tugmalardan birini tanlang!")

    await state.update_data(
        sc=m.text.replace("🟢 ", "").replace("🔗 ", "")
    )

    await state.set_state(Sell.info)

    await m.answer(
        "📝 5. Qo'shimcha ma'lumot yozing:",
        reply_markup=cancel_menu()
    )


@dp.message(Sell.info)
async def sell_info(m: types.Message, state: FSMContext):
    if not m.text:
        return await m.answer("Matn yuboring!")

    if has_spam(m.text):
        return await m.answer("⚠️ Ssilka yoki @username mumkin emas!")

    ok, _ = check_limit(m.from_user.id)

    if not ok:
        await state.clear()
        return await m.answer("⛔ Kunlik limit tugadi!")

    d = await state.get_data()
    await state.clear()
    add_limit(m.from_user.id)

    i = str(m.message_id)

    ads[i] = {
        "u": m.from_user.id,
        "p": d["p"],
        "pr": d["pr"],
        "rp": d["rp"],
        "ob": d["ob"],
        "sc": d["sc"],
        "inf": m.text,
        "ct": f"@{m.from_user.username}",
        "ip": True,
        "tp": "s",
        "m": None,
        "dr": 2,
        "sold": False
    }

    delay = DELAY_SECONDS

    await m.answer(
        "✅ E'lon qabul qilindi!\n"
        + (
            "⏳ 2 daqiqadan so'ng joylanadi."
            if delay else
            "⚡ Kanalga joylanmoqda..."
        ),
        reply_markup=menu(m.from_user.id)
    )

    asyncio.create_task(publish_ad(i, delay))


# ========== OLIB E'LONI ==========

@dp.callback_query(F.data == "tb")
async def buy_start(c: types.CallbackQuery, state: FSMContext):
    await state.set_state(Buy.budget)
    await c.message.delete()

    await c.message.answer(
        "💵 1. Byudjetingizni raqamlarda yozing:",
        reply_markup=cancel_menu()
    )
    await c.answer()


@dp.message(Buy.budget)
async def buy_budget(m: types.Message, state: FSMContext):
    num = (m.text or "").replace(" ", "").replace(".", "").replace(",", "")

    if not num.isdigit() or int(num) <= 0:
        return await m.answer("❌ Faqat to'g'ri raqam kiriting!")

    await state.update_data(
        bg=f"{int(num):,}".replace(",", " ") + " so'm"
    )

    await state.set_state(Buy.google)

    await m.answer(
        "⚠️ 2. Google & Game Center holati:",
        reply_markup=buy_google_menu()
    )


@dp.message(Buy.google)
async def buy_google(m: types.Message, state: FSMContext):
    if m.text not in ("Faqat toza", "Farqi yo'q"):
        return await m.answer(
            "Tugmalardan birini tanlang!",
            reply_markup=buy_google_menu()
        )

    await state.update_data(sc=m.text)

    await state.set_state(Buy.requirements)

    await m.answer(
        "📋 3. Qanday akkaunt kerak?",
        reply_markup=cancel_menu()
    )


@dp.message(Buy.requirements)
async def buy_requirements(m: types.Message, state: FSMContext):
    if not m.text:
        return await m.answer("Matn yuboring!")

    if has_spam(m.text):
        return await m.answer("⚠️ Ssilka yoki @username mumkin emas!")

    ok, _ = check_limit(m.from_user.id)

    if not ok:
        await state.clear()
        return await m.answer("⛔ Kunlik limit tugadi!")

    d = await state.get_data()
    await state.clear()
    add_limit(m.from_user.id)

    i = str(m.message_id)

    ads[i] = {
        "u": m.from_user.id,
        "bg": d["bg"],
        "sc": d["sc"],
        "rq": m.text,
        "ct": f"@{m.from_user.username}",
        "ip": False,
        "tp": "b",
        "m": None,
        "dr": 0,
        "sold": False
    }

    await m.answer(
        "✅ E'lon qabul qilindi!\n"
        + (
            "⏳ 2 daqiqadan so'ng joylanadi."
            if DELAY_SECONDS else
            "⚡ Kanalga joylanmoqda..."
        ),
        reply_markup=menu(m.from_user.id)
    )

    asyncio.create_task(publish_ad(i, DELAY_SECONDS))


# ========== NARX TUSHIRISH ==========

@dp.callback_query(F.data.startswith("dr_"))
async def drop_start(c: types.CallbackQuery, state: FSMContext):
    i = c.data[3:]
    a = ads.get(i)

    if (
        not a or not a["m"] or a["sold"]
        or a["dr"] <= 0 or a["u"] != c.from_user.id
    ):
        return await c.answer("Mumkin emas!", show_alert=True)

    await state.set_state(Drop.price)
    await state.update_data(aid=i)

    await c.message.answer(
        f"📉 Yangi narxni kiriting. {a['dr']} marta qoldi:",
        reply_markup=cancel_menu()
    )

    await c.answer()


@dp.message(Drop.price)
async def drop_price(m: types.Message, state: FSMContext):
    d = await state.get_data()
    i = d.get("aid")
    a = ads.get(i)

    if not a or a["u"] != m.from_user.id or a["sold"]:
        await state.clear()
        return await m.answer("❌ E'lon topilmadi!")

    num = (m.text or "").replace(" ", "").replace(".", "").replace(",", "")

    if not num.isdigit() or int(num) <= 0:
        return await m.answer("❌ To'g'ri raqam kiriting!")

    nv = int(num)

    if nv >= a["rp"]:
        return await m.answer("❌ Yangi narx eski narxdan past bo'lishi kerak!")

    old = f"{a['rp']:,}".replace(",", " ")
    new = f"{nv:,}".replace(",", " ") + " so'm"

    a["pr"] = f"<s>{old} so'm</s> ➡️ <b>{new}</b>"
    a["rp"] = nv
    a["dr"] -= 1

    await state.clear()

    caption = cap_text(a)

    await bot.edit_message_caption(
        chat_id=CHANNEL_ID,
        message_id=a["m"],
        caption=caption,
        parse_mode="HTML"
    )

    await bot.send_message(
        CHANNEL_ID,
        f"<b>#FAST</b> {new}",
        reply_to_message_id=a["m"],
        parse_mode="HTML"
    )

    await m.answer(
        "✅ Narx tushirildi!",
        reply_markup=menu(m.from_user.id)
    )


# ========== SOTILDI / OLINI BELGILASH ==========

@dp.callback_query(F.data.startswith("dn_"))
async def done(c: types.CallbackQuery):
    i = c.data[3:]
    a = ads.get(i)

    if not a or not a["m"] or a["u"] != c.from_user.id:
        return await c.answer("Xato!", show_alert=True)

    if a["sold"]:
        return await c.answer("Bu e'lon yopilgan!", show_alert=True)

    a["sold"] = True
    caption = cap_text(a)

    if a["ip"]:
        await bot.edit_message_caption(
            chat_id=CHANNEL_ID,
            message_id=a["m"],
            caption=caption,
            parse_mode="HTML"
        )

        await c.message.edit_caption(
            caption=caption,
            reply_markup=None,
            parse_mode="HTML"
        )
    else:
        await bot.edit_message_text(
            chat_id=CHANNEL_ID,
            message_id=a["m"],
            text=caption,
            parse_mode="HTML"
        )

        await c.message.edit_text(
            text=caption,
            reply_markup=None,
            parse_mode="HTML"
        )

    await c.answer("✅ E'lon yopildi!", show_alert=True)


# ========== BOTNI ISHGA TUSHIRISH ==========

async def main():
    if BOT_TOKEN == "BU_YERGA_YANGI_TOKEN":
        raise RuntimeError("BOT_TOKEN ni kiriting!")

    await bot.delete_webhook(drop_pending_updates=True)

    print("BOT ISHGA TUSHDI!")

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
