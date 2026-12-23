import os, asyncio, html, base64
from datetime import datetime, timedelta, timezone
from aiohttp import web
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

BOT_TOKEN = "8774311832:AAHP6dnxbpNQ9adRIWQu4g6kWH-YWxWmfoc"
ADMIN_ID = 6360246658
CHANNEL_ID = "@insiderefootball"
BUY_BANNER_PHOTO = "AgACAgIAAxkBAAOyax6VsxKIZpzm6CB4qbXu8UrsuhUAAj4maxvbrPlIsX19mSPY-dkBAAMCAAN5AAM9BA"
ADMIN_LIST = "@efuzgarand\n@m_azeezz"
OWNER_LINK = "https://t.me/alamvv"
BOT_USERNAME = "@alamvvshop_bot"
WEBAPP_URL = "https://" + "efodballakkuntsavdobot-2." + "onrender.com"


DAILY_LIMIT = 4
DELAY_SECONDS = 0

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
ads = dict()
user_limits = dict()
UZ_TZ = timezone(timedelta(hours=5))

PAGE_TPL = base64.b64decode(
    "PCFET0NUWVBFIGh0bWw+PGh0bWwgbGFuZz0idXoiPjxoZWFkPjxtZXRhIGNoYXJzZXQ9IlVURi04Ij48bWV0YSBuYW1lPSJ2aWV3cG9ydCIgY29udGVudD0id2lkdGg9ZGV2aWNlLXdpZHRoLCBpbml0aWFsLXNjYWxlPTEuMCI+PHRpdGxlPmVGb290YmFsbCBLYXRhbG9nPC90aXRsZT48c3R5bGU+"
    "Ym9keXtmb250LWZhbWlseTotYXBwbGUtc3lzdGVtLEJsaW5rTWFjU3lzdGVtRm9udCxzYW5zLXNlcmlmO2JhY2tncm91bmQ6IzBmMTcyYTtjb2xvcjojZjhmYWZjO21hcmdpbjowO3BhZGRpbmc6MTJweH0="
    "aDJ7dGV4dC1hbGlnbjpjZW50ZXI7bWFyZ2luOjZweCAwIDEwcHg7Zm9udC1zaXplOjE5cHg7Y29sb3I6IzM4YmRmOH0="
    "LnNib3h7ZGlzcGxheTpmbGV4O2dhcDo2cHg7bWFyZ2luLWJvdHRvbToxMHB4fQ=="
    "LnNib3ggaW5wdXR7ZmxleDoxO3BhZGRpbmc6MTBweCAxMnB4O2JvcmRlci1yYWRpdXM6MTBweDtib3JkZXI6MXB4IHNvbGlkICMzMzQxNTU7YmFja2dyb3VuZDojMWUyOTNiO2NvbG9yOiNmZmY7Zm9udC1zaXplOjE0cHg7b3V0bGluZTpub25lfQ=="
    "LnNib3ggYnV0dG9ue3BhZGRpbmc6MTBweCAxNHB4O2JvcmRlci1yYWRpdXM6MTBweDtib3JkZXI6bm9uZTtiYWNrZ3JvdW5kOiMwMjg0Yzc7Y29sb3I6I2ZmZjtmb250LXdlaWdodDpib2xkfQ=="
    "LmZpbHRlcnN7ZGlzcGxheTpmbGV4O2dhcDo2cHg7b3ZlcmZsb3cteDphdXRvO3BhZGRpbmctYm90dG9tOjEwcHg7bWFyZ2luLWJvdHRvbToxMHB4fQ=="
    "LmZidG57YmFja2dyb3VuZDojMWUyOTNiO2NvbG9yOiNjYmQ1ZTE7cGFkZGluZzo3cHggMTJweDtib3JkZXItcmFkaXVzOjIwcHg7dGV4dC1kZWNvcmF0aW9uOm5vbmU7Zm9udC1zaXplOjEzcHg7d2hpdGUtc3BhY2U6bm93cmFwO2JvcmRlcjoxcHggc29saWQgIzMzNDE1NX0="
    "LmZidG4uYWN0aXZle2JhY2tncm91bmQ6IzAyODRjNztjb2xvcjojZmZmO2JvcmRlci1jb2xvcjojMzhiZGY4O2ZvbnQtd2VpZ2h0OmJvbGR9"
    "LmNhcmR7YmFja2dyb3VuZDojMWUyOTNiO2JvcmRlci1yYWRpdXM6MTRweDtvdmVyZmxvdzpoaWRkZW47bWFyZ2luLWJvdHRvbToxNHB4O2JvcmRlcjoxcHggc29saWQgIzMzNDE1NX0="
    "LmNhcmQgaW1ne3dpZHRoOjEwMCU7bWF4LWhlaWdodDoyNDBweDtvYmplY3QtZml0OmNvdmVyO2Rpc3BsYXk6YmxvY2t9"
    "LmJvZHl7cGFkZGluZzoxMnB4fQ=="
    "LnByaWNle2ZvbnQtc2l6ZToxOHB4O2ZvbnQtd2VpZ2h0OmJvbGQ7Y29sb3I6IzRhZGU4MDttYXJnaW4tYm90dG9tOjZweH0="
    "Lm1ldGF7Zm9udC1zaXplOjEzcHg7Y29sb3I6Izk0YTNiODttYXJnaW4tYm90dG9tOjhweH0="
    "LmRlc2N7Zm9udC1zaXplOjE0cHg7bGluZS1oZWlnaHQ6MS40O2NvbG9yOiNlMmU4ZjA7bWFyZ2luLWJvdHRvbToxMnB4O3doaXRlLXNwYWNlOnByZS1saW5lfQ=="
    "LmJ0bntkaXNwbGF5OmJsb2NrO3RleHQtYWxpZ246Y2VudGVyO2JhY2tncm91bmQ6IzAyODRjNztjb2xvcjp3aGl0ZTt0ZXh0LWRlY29yYXRpb246bm9uZTtwYWRkaW5nOjEwcHg7Ym9yZGVyLXJhZGl1czoxMHB4O2ZvbnQtd2VpZ2h0OmJvbGR9"
    "LmdhcmFudHtiYWNrZ3JvdW5kOiMxZTI5M2I7cGFkZGluZzoxMnB4O2JvcmRlci1yYWRpdXM6MTJweDttYXJnaW4tdG9wOjE2cHg7Ym9yZGVyOjFweCBzb2xpZCAjZjVlMDViO2ZvbnQtc2l6ZToxM3B4O3RleHQtYWxpZ246Y2VudGVyfQ=="
    "LmdhcmFudCBhe2NvbG9yOiNmYmJmMjQ7dGV4dC1kZWNvcmF0aW9uOm5vbmU7Zm9udC13ZWlnaHQ6Ym9sZH0="
    "LmVtcHR5e3RleHQtYWxpZ246Y2VudGVyO3BhZGRpbmc6NDBweCAxMHB4O2NvbG9yOiM5NGEzYjh9"
    "PC9zdHlsZT48L2hlYWQ+PGJvZHk+PGgyPuKavSBTb3R1dmRhZ2kgQWtrYXVudGxhciAoQ09VTlRfVkFMIHRhKTwvaDI+"
    "PGZvcm0gY2xhc3M9InNib3giIG1ldGhvZD0iZ2V0IiBhY3Rpb249Ii9zaG9wIj48aW5wdXQgdHlwZT0iaGlkZGVuIiBuYW1lPSJmIiB2YWx1ZT0iRlZBTF9WQUwiPjxpbnB1dCB0eXBlPSJ0ZXh0IiBuYW1lPSJxIiB2YWx1ZT0iUVZBTF9WQUwiIHBsYWNlaG9sZGVyPSJPJ3lpbmNoaSB5b2tpIG1hJ2x1bW90IHlvemluZy4uLiI+PGJ1dHRvbiB0eXBlPSJzdWJtaXQiPlFpZGlyaXNoPC9idXR0b24+PC9mb3JtPg=="
    "PGRpdiBjbGFzcz0iZmlsdGVycyI+RklMVEVSX1ZBTDwvZGl2PkNBUkRTX1ZBTA=="
    "PGRpdiBjbGFzcz0iZ2FyYW50Ij7imqDvuI8gPGI+U2F2ZG9uaSBmYXFhdCBHYXJhbnQgQWRtaW5sYXIgYmlsYW4gcWlsaW5nOjwvYj48YnI+PGJyPjxhIGhyZWY9Imh0dHBzOi8vdC5tZS9lZnV6Z2FyYW5kIj5AZWZ1emdhcmFuZDwvYT4gICZuYnNwO3wmbmJzcDsgPGEgahyZWY9Imh0dHBzOi8vdC5tZS9tX2F6ZWV6eiI+QG1fYXplZXp6PC9hPjwvZGl2PjwvYm9keT48L2h0bWw+"
).decode("utf-8")

def today_str():
    return datetime.now(UZ_TZ).strftime("%Y-%m-%d")

def check_limit(uid):
    if uid == ADMIN_ID:
        return True, 999
    td = today_str()
    rec = user_limits.get(uid)
    if not rec or rec["date"] != td:
        user_limits[uid] = {"date": td, "count": 0}
        return True, DAILY_LIMIT
    rem = DAILY_LIMIT - rec["count"]
    return rem > 0, rem

def add_limit(uid):
    if uid == ADMIN_ID:
        return
    td = today_str()
    rec = user_limits.get(uid)
    if not rec or rec["date"] != td:
        user_limits[uid] = {"date": td, "count": 1}
    else:
        rec["count"] += 1

def has_spam(t):
    low = (t or "").lower()
    for w in ("http://", "https://", "t.me/", "telegram.me/", "www.", "@"):
        if w in low:
            return True
    return False

class Sell(StatesGroup):
    p, pr, ob, sc, inf = State(), State(), State(), State(), State()

class Buy(StatesGroup):
    bg, sc, rq = State(), State(), State()

class Drop(StatesGroup):
    pr = State()

class PostChan(StatesGroup):
    msg = State()

def kb_m(rows):
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)

def menu(uid=0):
    rows = [
        [KeyboardButton(text="🔍 Akkaunt qidirish", web_app=WebAppInfo(url=f"{WEBAPP_URL}/shop"))],
        [KeyboardButton(text="➕ E'lon berish"), KeyboardButton(text="📁 E'lonlarim")],
        [KeyboardButton(text="👨‍💻 Adminlar"), KeyboardButton(text="💰 Balans")],
        [KeyboardButton(text="💰 E'lon narxlari")]
    ]
    if uid == ADMIN_ID:
        rows.append([KeyboardButton(text="📢 Kanalga post yuborish"), KeyboardButton(text="⚙️ Avto-rejim")])
    return kb_m(rows)

def c_menu():
    return kb_m([[KeyboardButton(text="❌ Bekor qilish")]])

def pr_menu():
    return kb_m([[KeyboardButton(text="🔄 Faqat obmen")], [KeyboardButton(text="❌ Bekor qilish")]])

def ob_menu():
    return kb_m([[KeyboardButton(text="✅ Bor"), KeyboardButton(text="❌ Yo'q")], [KeyboardButton(text="❌ Bekor qilish")]])

def gc_menu():
    return kb_m([[KeyboardButton(text="🟢 Toza"), KeyboardButton(text="🔗 Ulangan")], [KeyboardButton(text="❌ Bekor qilish")]])

def buy_gc_menu():
    return kb_m([[KeyboardButton(text="Faqat toza")], [KeyboardButton(text="Farqi yo'q")], [KeyboardButton(text="❌ Bekor qilish")]])

def cap_text(a):
    ft = f"\n\n<blockquote>Savdoni garant adminlar bilan qiling !</blockquote>\n\n<blockquote>Oldi sotdi Garant Adminlar:\n{ADMIN_LIST}</blockquote>\n\n<blockquote>E'lon berish uchun {BOT_USERNAME}</blockquote>"
    if a["tp"] == "s":
        if a["sold"]:
            return f"<b>#SOTILDI ✅</b>\n\n<s>💵 <b>Narx:</b> {a['pr']}</s>\n<s>♻️ <b>Obmen:</b> {a['ob']}</s>\n<s>⚠️ <b>Google & Game Center:</b> {a['sc']}</s>\n☎️ <b>Murojaat:</b> Sotildi\n\n📋 <b>Qo'shimcha ma'lumot:</b>\n<blockquote>{a['inf']}</blockquote>{ft}"
        st = "<b>#FAQAT_OBMEN</b>" if a["pr"] == "Faqat obmen" else "<b>#SOTILADI</b>"
        return f"{st}\n\n💵 <b>Narx:</b> {a['pr']}\n♻️ <b>Obmen:</b> {a['ob']}\n⚠️ <b>Google & Game Center:</b> {a['sc']}\n☎️ <b>Murojaat:</b> {a['ct']}\n\n📋 <b>Qo'shimcha ma'lumot:</b>\n<blockquote>{a['inf']}</blockquote>{ft}"
    sc_txt = a.get("sc", "Farqi yo'q")
    if a["sold"]:
        return f"<b>#OLINDI ✅</b>\n\n<s>💵 <b>Byudjet:</b> {a['bg']}</s>\n<s>⚠️ <b>Google & Game Center:</b> {sc_txt}</s>\n☎️ <b>Murojaat:</b> Olindi\n\n📋 <b>Talablar:</b>\n<blockquote>{a['rq']}</blockquote>\n\n<blockquote>Oldi sotdi Garant Adminlar:\n{ADMIN_LIST}</blockquote>"
    return f"<b>#OLINADI</b>\n\n💵 <b>Byudjet:</b> {a['bg']}\n⚠️ <b>Google & Game Center:</b> {sc_txt}\n☎️ <b>Murojaat:</b> {a['ct']}\n\n📋 <b>Talablar:</b>\n<blockquote>{a['rq']}</blockquote>{ft}"

def ad_kb(i, a):
    if a["sold"]:
        return None
    btns = list()
    if a["tp"] == "s" and a["pr"] != "Faqat obmen" and a["dr"] > 0:
        btns.append(InlineKeyboardButton(text=f"📉 Narxni tushirish ({a['dr']})", callback_data=f"dr_{i}"))
    bt = "🔴 Sotildi deb belgilash" if a["tp"] == "s" else "🟢 Olindi deb belgilash"
    btns.append(InlineKeyboardButton(text=bt, callback_data=f"dn_{i}"))
    return InlineKeyboardMarkup(inline_keyboard=[btns])

async def publish_ad(i, delay):
    if delay > 0:
        await asyncio.sleep(delay)
    a = ads.get(i)
    if not a or a["m"]:
        return
    cap = cap_text(a)
    try:
        if a["ip"]:
            m = await bot.send_photo(CHANNEL_ID, a["p"], caption=cap, parse_mode="HTML")
        else:
            m = await bot.send_message(CHANNEL_ID, cap, parse_mode="HTML")
        a["m"] = m.message_id
        kb = ad_kb(i, a)
        if a["ip"]:
            await bot.send_photo(a["u"], a["p"], caption=f"🎉 <b>E'loningiz kanalga chiqdi!</b>\n\n{cap}", reply_markup=kb, parse_mode="HTML")
        else:
            await bot.send_message(a["u"], f"🎉 <b>E'loningiz kanalga chiqdi!</b>\n\n{cap}", reply_markup=kb, parse_mode="HTML")
    except Exception as e:
        print("Err:", e)

@dp.message(F.text == "❌ Bekor qilish")
@dp.message(CommandStart())
async def st(m: types.Message, state: FSMContext):
    await state.clear()
    t = "❌ Bekor qilindi." if m.text == "❌ Bekor qilish" else "⚽ <b>eFootball™ Savdo Markazi</b>\n🎁 Hozircha e'lon berish <b>BEPUL</b>!"
    await m.answer(t, reply_markup=menu(m.from_user.id), parse_mode="HTML")

@dp.message(F.text == "⚙️ Avto-rejim")
async def mode_menu(m: types.Message, state: FSMContext):
    if m.from_user.id != ADMIN_ID:
        return
    await state.clear()
    cur = "⚡ Darhol (0 soniya)" if DELAY_SECONDS == 0 else "⏳ 2 daqiqa kutish (120 soniya)"
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="⚡ Darhol (0 soniya)", callback_data="md_0")], [InlineKeyboardButton(text="⏳ 2 daqiqa (120 soniya)", callback_data="md_120")]])
    await m.answer(f"⚙️ <b>Avto-joylash:</b> <b>{cur}</b>\n📊 Kunlik limit: <b>{DAILY_LIMIT} ta</b>", reply_markup=kb, parse_mode="HTML")

@dp.callback_query(F.data.startswith("md_"))
async def set_mode(c: types.CallbackQuery):
    if c.from_user.id != ADMIN_ID:
        return
    global DELAY_SECONDS
    DELAY_SECONDS = int(c.data[3:])
    cur = "⚡ Darhol (0 soniya)" if DELAY_SECONDS == 0 else "⏳ 2 daqiqa kutish (120 soniya)"
    await c.message.edit_text(f"✅ <b>Saqlandi!</b> Yangi holat: <b>{cur}</b>", parse_mode="HTML")
    await c.answer()

@dp.message(F.text == "📢 Kanalga post yuborish")
async def pc1(m: types.Message, state: FSMContext):
    if m.from_user.id != ADMIN_ID:
        return
    await state.set_state(PostChan.msg)
    await m.answer("📢 <b>Kanalga yubormoqchi bo'lgan xabaringizni tashlang:</b>", reply_markup=c_menu(), parse_mode="HTML")

@dp.message(PostChan.msg)
async def pc2(m: types.Message, state: FSMContext):
    if m.from_user.id != ADMIN_ID:
        return
    await m.copy_to(chat_id=CHANNEL_ID)
    await state.clear()
    await m.answer("✅ <b>Xabar kanalga yuborildi!</b>", reply_markup=menu(m.from_user.id), parse_mode="HTML")

@dp.message(F.text == "👨‍💻 Adminlar")
async def adm(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer(f"♻️ <b>GARANT ADMINLAR:</b>\n\n<blockquote>{ADMIN_LIST}</blockquote>\n\n👑 <b>Egasining profili:</b> {OWNER_LINK}", reply_markup=menu(m.from_user.id), parse_mode="HTML")

@dp.message(F.text == "💰 E'lon narxlari")
async def prc(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer(f"📊 <b>Narxlar:</b>\n🔺 Sotish — 3 000 so'm\n🔻 Olish — 3 000 so'm\n\n🎁 <b>Hozircha TEKIN!</b>\n📌 Limit: kuniga <b>{DAILY_LIMIT} ta</b>", reply_markup=menu(m.from_user.id), parse_mode="HTML")

@dp.message(F.text == "💰 Balans")
async def bal(m: types.Message, state: FSMContext):
    await state.clear()
    _, rem = check_limit(m.from_user.id)
    lt = "Cheksiz" if m.from_user.id == ADMIN_ID else f"{rem} / {DAILY_LIMIT} ta qoldi"
    await m.answer(f"💳 Balans: <b>0 so'm</b>\n📊 Bugungi limit: <b>{lt}</b>", reply_markup=menu(m.from_user.id), parse_mode="HTML")

@dp.message(F.text == "📁 E'lonlarim")
async def mya(m: types.Message, state: FSMContext):
    await state.clear()
    ua = [(i, a) for i, a in ads.items() if a["u"] == m.from_user.id]
    if not ua:
        return await m.answer("📁 Sizda hozircha e'lonlar yo'q.", reply_markup=menu(m.from_user.id))
    await m.answer(f"📁 E'lonlaringiz: <b>{len(ua)} ta</b>", reply_markup=menu(m.from_user.id), parse_mode="HTML")
    for i, a in ua:
        cap = cap_text(a)
        kb = ad_kb(i, a) if a["m"] else None
        st_t = "" if a["m"] else "\n\n⏳ <i>Navbatda...</i>"
        if a["ip"]:
            await m.answer_photo(a["p"], caption=cap + st_t, reply_markup=kb, parse_mode="HTML")
        else:
            await m.answer(cap + st_t, reply_markup=kb, parse_mode="HTML")

@dp.message(F.text == "➕ E'lon berish")
async def add(m: types.Message, state: FSMContext):
    await state.clear()
    if not m.from_user.username:
        return await m.answer("⚠️ <b>Telegram username o'rnating!</b>", parse_mode="HTML")
    ok, rem = check_limit(m.from_user.id)
    if not ok:
        return await m.answer(f"⛔ <b>Bugungi limitingiz ({DAILY_LIMIT} ta) tugadi!</b>", reply_markup=menu(m.from_user.id), parse_mode="HTML")
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔺 Sotish e'loni", callback_data="ts"), InlineKeyboardButton(text="🔻 Olish e'loni", callback_data="tb")]])
    await m.answer(f"❓ <b>Qanday e'lon joylamoqchisiz?</b>\n<i>(Bugun yana {rem} ta qoldi)</i>", reply_markup=kb, parse_mode="HTML")

@dp.callback_query(F.data == "ts")
async def s1(c: types.CallbackQuery, state: FSMContext):
    await state.set_state(Sell.p)
    await c.message.delete()
    await c.message.answer("📸 <b>1. Akkaunt rasmini yuboring:</b>", reply_markup=c_menu(), parse_mode="HTML")

@dp.message(Sell.p, F.photo)
async def s2(m: types.Message, state: FSMContext):
    await state.update_data(p=m.photo.pop().file_id)
    await state.set_state(Sell.pr)
    await m.answer("💵 <b>2. Narxini raqamlarda yozing</b> (masalan: 150000):", reply_markup=pr_menu(), parse_mode="HTML")

@dp.message(Sell.pr)
async def s3(m: types.Message, state: FSMContext):
    if m.text == "🔄 Faqat obmen":
        await state.update_data(pr="Faqat obmen", ob="Bor", rp=0)
        await state.set_state(Sell.sc)
        return await m.answer("⚠️ <b>3. Google & Game Center holati:</b>", reply_markup=gc_menu(), parse_mode="HTML")
    num = (m.text or "").replace(" ", "").replace(".", "").replace(",", "")
    if not num.isdigit():
        return await m.answer("❌ Faqat raqam yozing (masalan: 150000):")
    await state.update_data(pr=f"{int(num):,}".replace(",", " ") + " so'm", rp=int(num))
    await state.set_state(Sell.ob)
    await m.answer("♻️ <b>3. Obmen bormi?</b>", reply_markup=ob_menu(), parse_mode="HTML")

@dp.message(Sell.ob)
async def s4(m: types.Message, state: FSMContext):
    await state.update_data(ob=(m.text or "").replace("✅ ", "").replace("❌ ", ""))
    await state.set_state(Sell.sc)
    await m.answer("⚠️ <b>4. Google & Game Center holati:</b>", reply_markup=gc_menu(), parse_mode="HTML")

@dp.message(Sell.sc)
async def s5(m: types.Message, state: FSMContext):
    await state.update_data(sc=(m.text or "").replace("🟢 ", "").replace("🔗 ", ""))
    await state.set_state(Sell.inf)
    await m.answer("📝 <b>5. Qo'shimcha ma'lumot yozing</b> (masalan: Messi, Neymar, 3150 kuch):", reply_markup=c_menu(), parse_mode="HTML")

@dp.message(Sell.inf)
async def s6(m: types.Message, state: FSMContext):
    if has_spam(m.text):
        return await m.answer("⚠️ <b>Ssilka yoki @username mumkin emas!</b> Qaytadan yozing:", parse_mode="HTML")
    ok, _ = check_limit(m.from_user.id)
    if not ok:
        await state.clear()
        return await m.answer(f"⛔ Bugungi limitingiz ({DAILY_LIMIT} ta) tugagan!", reply_markup=menu(m.from_user.id))
    d = await state.get_data()
    await state.clear()
    add_limit(m.from_user.id)
    i = str(m.message_id)
    ads[i] = {"u": m.from_user.id, "p": d["p"], "pr": d["pr"], "rp": d.get("rp", 0), "ob": d["ob"], "sc": d["sc"], "inf": m.text, "ct": f"@{m.from_user.username}", "ip": True, "tp": "s", "m": None, "dr": 2, "sold": False}
    delay = DELAY_SECONDS
    mt = "✅ <b>E'lon qabul qilindi!</b>\n⏳ <b>2 daqiqadan</b> so'ng kanalga joylanadi." if delay > 0 else "✅ <b>E'lon kanalga joylanmoqda...</b>"
    await m.answer(mt, reply_markup=menu(m.from_user.id), parse_mode="HTML")
    asyncio.create_task(publish_ad(i, delay))

@dp.callback_query(F.data == "tb")
async def b1(c: types.CallbackQuery, state: FSMContext):
    await state.set_state(Buy.bg)
    await c.message.delete()
    await c.message.answer("💵 <b>1. Qanday narxdagi akkaunt qidiryapsiz</b> (Byudjetingizni faqat raqamlarda kiriting, masalan: 200000):", reply_markup=c_menu(), parse_mode="HTML")

@dp.message(Buy.bg)
async def b2(m: types.Message, state: FSMContext):
    num = (m.text or "").replace(" ", "").replace(".", "").replace(",", "")
    if not num.isdigit():
        return await m.answer("❌ Faqat raqamlarda kiriting (masalan: 200000):")
    await state.update_data(bg=f"{int(num):,}".replace(",", " ") + " so'm")
    await state.set_state(Buy.sc)
    await m.answer("⚠️ <b>2. Google & Game Center holati qanday bo'lishi kerak?</b>", reply_markup=buy_gc_menu(), parse_mode="HTML")

@dp.message(Buy.sc)
async def b_sc(m: types.Message, state: FSMContext):
    if m.text not in ("Faqat toza", "Farqi yo'q"):
        return await m.answer("⚠️ Pastdagi tugmalardan birini tanlang:", reply_markup=buy_gc_menu())
    await state.update_data(sc=m.text)
    await state.set_state(Buy.rq)
    await m.answer("📋 <b>3. Qanday akkaunt kerak?</b> (Talablaringizni yozing):", reply_markup=c_menu(), parse_mode="HTML")

@dp.message(Buy.rq)
async def b3(m: types.Message, state: FSMContext):
    if has_spam(m.text):
        return await m.answer("⚠️ <b>Ssilka yoki @username mumkin emas!</b> Qaytadan yozing:", parse_mode="HTML")
    ok, _ = check_limit(m.from_user.id)
    if not ok:
        await state.clear()
        return await m.answer(f"⛔ Bugungi limitingiz ({DAILY_LIMIT} ta) tugagan!", reply_markup=menu(m.from_user.id))
    d = await state.get_data()
    await state.clear()
    add_limit(m.from_user.id)
    i = str(m.message_id)
    bn = BUY_BANNER_PHOTO.strip()
    hp = len(bn) > 5
    ads[i] = {"u": m.from_user.id, "p": bn if hp else None, "bg": d["bg"], "sc": d["sc"], "rq": m.text, "ct": f"@{m.from_user.username}", "ip": hp, "tp": "b", "m": None, "dr": 0, "sold": False}
    delay = DELAY_SECONDS
    mt = "✅ <b>E'lon qabul qilindi!</b>\n⏳ <b>2 daqiqadan</b> so'ng kanalga joylanadi." if delay > 0 else "✅ <b>E'lon kanalga joylanmoqda...</b>"
    await m.answer(mt, reply_markup=menu(m.from_user.id), parse_mode="HTML")
    asyncio.create_task(publish_ad(i, delay))

@dp.message(F.photo)
async def fid(m: types.Message):
    if m.from_user.id == ADMIN_ID:
        await m.answer(f"🖼 <code>{m.photo.pop().file_id}</code>", parse_mode="HTML")

@dp.callback_query(F.data.startswith("dr_"))
async def dr1(c: types.CallbackQuery, state: FSMContext):
    i = c.data[3:]
    a = ads.get(i)
    if not a or not a["m"] or a["sold"] or a["dr"] <= 0:
        return await c.answer("Mumkin emas!", show_alert=True)
    await state.set_state(Drop.pr)
    await state.update_data(aid=i)
    await c.message.answer(f"📉 <b>Yangi pastroq narxni kiriting</b> ({a['dr']} marta qoldi):", reply_markup=c_menu(), parse_mode="HTML")
    await c.answer()

@dp.message(Drop.pr)
async def dr2(m: types.Message, state: FSMContext):
    d = await state.get_data()
    i = d["aid"]
    a = ads.get(i)
    if not a:
        await state.clear()
        return await m.answer("❌ Topilmadi.", reply_markup=menu(m.from_user.id))
    num = (m.text or "").replace(" ", "").replace(".", "").replace(",", "")
    if not num.isdigit():
        return await m.answer("❌ Faqat raqam yozing:")
    nv = int(num)
    if a["rp"] > 0 and nv >= a["rp"]:
        return await m.answer("❌ Yangi narx hozirgisidan pastroq bo'lishi kerak!")
    old = f"{a['rp']:,}".replace(",", " ") if a["rp"] > 0 else a["pr"]
    new = f"{nv:,}".replace(",", " ") + " so'm"
    a["pr"], a["rp"], a["dr"] = f"<s>{old}</s> ➡️ <b>{new}</b>", nv, a["dr"] - 1
    await state.clear()
    cap = cap_text(a)
    if a["ip"]:
        await bot.edit_message_caption(chat_id=CHANNEL_ID, message_id=a["m"], caption=cap, parse_mode="HTML")
        await bot.send_message(chat_id=CHANNEL_ID, text=f"<b>#FAST</b> {new}", reply_to_message_id=a["m"], parse_mode="HTML")
        await m.answer("✅ <b>Narx tushirildi va kanalda #FAST e'lon berildi!</b>", reply_markup=menu(m.from_user.id), parse_mode="HTML")
        await m.answer_photo(a["p"], caption=cap, reply_markup=ad_kb(i, a), parse_mode="HTML")
    else:
        await bot.edit_message_text(chat_id=CHANNEL_ID, message_id=a["m"], text=cap, parse_mode="HTML")
        await bot.send_message(chat_id=CHANNEL_ID, text=f"<b>#FAST</b> {new}", reply_to_message_id=a["m"], parse_mode="HTML")
        await m.answer("✅ <b>Narx tushirildi va kanalda #FAST e'lon berildi!</b>", reply_markup=menu(m.from_user.id), parse_mode="HTML")
        await m.answer(cap, reply_markup=ad_kb(i, a), parse_mode="HTML")

@dp.callback_query(F.data.startswith("dn_"))
async def dn(c: types.CallbackQuery):
    i = c.data[3:]
    a = ads.get(i)
    if not a or not a["m"]:
        return await c.answer("Xato!", show_alert=True)
    a["sold"] = True
    nt = cap_text(a)
    rep_t = "<b>#SOTILDI ✅</b>" if a["tp"] == "s" else "<b>#OLINDI ✅</b>"
    if a["ip"]:
        await bot.edit_message_caption(chat_id=CHANNEL_ID, message_id=a["m"], caption=nt, parse_mode="HTML")
        await bot.send_message(chat_id=CHANNEL_ID, text=rep_t, reply_to_message_id=a["m"], parse_mode="HTML")
        await c.message.edit_caption(caption=nt, reply_markup=None, parse_mode="HTML")
    else:
        await bot.edit_message_text(chat_id=CHANNEL_ID, message_id=a["m"], text=nt, parse_mode="HTML")
        await bot.send_message(chat_id=CHANNEL_ID, text=rep_t, reply_to_message_id=a["m"], parse_mode="HTML")
        await c.message.edit_text(text=nt, reply_markup=None, parse_mode="HTML")
    await c.answer("✅ Yopildi!", show_alert=True)

async def img_proxy(r):
    fid = r.match_info.get("fid")
    try:
        f = await bot.get_file(fid)
        data = await bot.download_file(f.file_path)
        return web.Response(body=data.read(), content_type="image/jpeg")
    except Exception:
        return web.Response(status=404)

async def shop_page(r):
    f_val = r.query.get("f", "all")
    q_val = (r.query.get("q") or "").strip().lower()
    cards = ""
    count = 0
    for i, a in reversed(list(ads.items())):
        if a["tp"] != "s" or a["sold"] or not a["m"]:
            continue
        rp = a.get("rp", 0)
        if f_val == "50" and (rp == 0 or rp > 50000):
            continue
        elif f_val == "150" and (rp <= 50000 or rp > 150000):
            continue
        elif f_val == "300" and (rp <= 150000 or rp > 300000):
            continue
        elif f_val == "300p" and rp <= 300000:
            continue
        elif f_val == "obmen" and rp != 0:
            continue
        if q_val and q_val not in (a.get("inf") or "").lower() and q_val not in (a.get("sc") or "").lower():
            continue
        count += 1
        uname = a["ct"].lstrip("@")
        tg_link = f"https://t.me/{uname}"
        price_display = "🔄 Faqat obmen" if rp == 0 else f"{rp:,}".replace(",", " ") + " so'm"
        cards += f"<div class='card'><img src='/img/{a['p']}' loading='lazy'><div class='body'><div class='price'>{price_display}</div><div class='meta'>♻️ Obmen: {html.escape(a['ob'])} | 🔐 {html.escape(a['sc'])}</div><div class='desc'>{html.escape(a['inf'])}</div><a href='{OWNER_LINK}' class='btn'>📩 Aloqa (Ega): {html.escape(a['ct'])}</a></div></div>"
    if not cards:
        cards = "<div class='empty'>😕 Bunday narx yoki o'yinchi bo'yicha akkauntlar topilmadi.</div>"
    btns = [("all", "Barchasi"), ("50", "50 minggacha"), ("150", "50 - 150 ming"), ("300", "150 - 300 ming"), ("300p", "300 ming+"), ("obmen", "Faqat obmen")]
    filter_html = "".join([f"<a href='/shop?f={k}&q={html.escape(q_val)}' class='fbtn {'active' if f_val == k else ''}'>{v}</a>" for k, v in btns])
    page = PAGE_TPL.replace("COUNT_VAL", str(count)).replace("FVAL_VAL", html.escape(f_val)).replace("QVAL_VAL", html.escape(q_val)).replace("FILTER_VAL", filter_html).replace("CARDS_VAL", cards)
    return web.Response(text=page, content_type="text/html")

async def wh(r):
    return web.Response(text="OK")

async def main():
    app = web.Application()
    app.router.add_get("/", wh)
    app.router.add_get("/shop", shop_page)
    app.router.add_get("/img/{fid}", img_proxy)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", int(os.environ.get("PORT", 8080))).start()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
