import os
import json
import logging
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes, ConversationHandler

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = os.getenv("BOT_TOKEN", "8903657809:AAE1J6CywvpFUYTShwiFv7Yoaq4WwO_A-d4")
DATA_FILE = "data.json"

# Conversation states
WAITING_AMOUNT, WAITING_DATE, WAITING_NOTE, WAITING_WALLET = range(4)
ADD_NAME, ADD_CAR, ADD_RATE, ADD_START, ADD_CARRY = range(4, 9)

WALLETS = ["Mbank", "Optima", "О!Деньги", "Элкарт", "Наличные"]

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"tenants": get_initial_data()}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_initial_data():
    def mkp(id, d, a): return {"id": id, "date": d, "amount": a, "wallet": "Mbank", "note": ""}
    def mkd(id, d, a, n=""): return {"id": id, "date": d, "amount": a, "note": n}
    return [
        {"id":"1","name":"Самат","car":"01 KG 645 BL","phone":"","dailyRate":1800,"startDate":"2026-05-01","carryOver":0,
         "deposits":[mkd("d1","2026-05-01",10000,"депозит"),mkd("d2","2026-05-05",1000)],
         "payments":[mkp("p1","2026-05-01",1800),mkp("p2","2026-05-02",3600),mkp("p3","2026-05-04",1800),mkp("p4","2026-05-05",1800),mkp("p5","2026-05-06",1800),mkp("p6","2026-05-07",1800),mkp("p7","2026-05-08",1800),mkp("p8","2026-05-10",1800),mkp("p9","2026-05-11",1800)],
         "offDays":["2026-05-09"]},
        {"id":"2","name":"Фаррух","car":"01 KG 458 BQ","phone":"","dailyRate":1800,"startDate":"2026-05-01","carryOver":0,
         "deposits":[mkd("d1","2026-05-01",20000,"депозит")],
         "payments":[mkp("p1","2026-05-03",4500),mkp("p2","2026-05-04",2000),mkp("p3","2026-05-05",1800),mkp("p4","2026-05-06",1800),mkp("p5","2026-05-07",3600),mkp("p6","2026-05-08",2000),mkp("p7","2026-05-09",2300),mkp("p8","2026-05-11",1800),mkp("p9","2026-05-12",1800)],
         "offDays":["2026-05-08","2026-05-09"]},
        {"id":"3","name":"Тахир","car":"01 KG 809 BI","phone":"","dailyRate":1700,"startDate":"2026-05-01","carryOver":0,
         "deposits":[mkd("d1","2026-05-01",10000,"депозит")],
         "payments":[mkp("p1","2026-05-01",1700),mkp("p2","2026-05-08",2475),mkp("p3","2026-05-09",2653),mkp("p4","2026-05-11",2700),mkp("p5","2026-05-12",1700),mkp("p6","2026-05-13",1700)],
         "offDays":["2026-05-09"]},
        {"id":"4","name":"Абдималик","car":"01 KG 015 BQ","phone":"","dailyRate":1800,"startDate":"2026-05-01","carryOver":0,
         "deposits":[mkd("d1","2026-05-01",25000,"депозит")],
         "payments":[mkp("p1","2026-05-01",2000),mkp("p2","2026-05-03",2000),mkp("p3","2026-05-04",3600),mkp("p4","2026-05-06",4000),mkp("p5","2026-05-08",2000),mkp("p6","2026-05-09",1800),mkp("p7","2026-05-11",2000),mkp("p8","2026-05-13",2000)],
         "offDays":["2026-05-09","2026-05-10","2026-05-11","2026-05-12"]},
        {"id":"5","name":"Адилет","car":"01 KG 975 BI","phone":"","dailyRate":1800,"startDate":"2026-05-01","carryOver":0,
         "deposits":[mkd("d1","2026-05-01",10000,"депозит"),mkd("d2","2026-05-10",500)],
         "payments":[mkp("p1","2026-05-01",1802),mkp("p2","2026-05-02",1802),mkp("p3","2026-05-03",1802),mkp("p4","2026-05-04",1802),mkp("p5","2026-05-05",1802),mkp("p6","2026-05-06",1802),mkp("p7","2026-05-08",1802),mkp("p8","2026-05-09",3604),mkp("p9","2026-05-12",1802)],
         "offDays":["2026-05-09"]},
        {"id":"6","name":"Темир","car":"01 KG 646 BL","phone":"","dailyRate":1800,"startDate":"2026-05-01","carryOver":0,
         "deposits":[mkd("d1","2026-05-01",15000,"депозит")],
         "payments":[mkp("p1","2026-05-01",1800),mkp("p2","2026-05-03",1800),mkp("p3","2026-05-04",1800),mkp("p4","2026-05-05",1800),mkp("p5","2026-05-06",1800),mkp("p6","2026-05-07",1800),mkp("p7","2026-05-10",1800),mkp("p8","2026-05-12",1800),mkp("p9","2026-05-13",1800)],
         "offDays":["2026-05-08","2026-05-09"]},
        {"id":"7","name":"Сейитбек","car":"01 KG 049 DH","phone":"","dailyRate":1800,"startDate":"2026-05-06","carryOver":0,
         "deposits":[mkd("d1","2026-05-06",9300,"депозит"),mkd("d2","2026-05-07",200),mkd("d3","2026-05-08",200),mkd("d4","2026-05-09",200),mkd("d5","2026-05-10",200),mkd("d6","2026-05-11",200),mkd("d7","2026-05-13",200)],
         "payments":[mkp("p1","2026-05-06",1782),mkp("p2","2026-05-08",1782),mkp("p3","2026-05-09",1782),mkp("p4","2026-05-11",1782),mkp("p5","2026-05-12",1782),mkp("p6","2026-05-13",1782)],
         "offDays":["2026-05-09"]},
        {"id":"8","name":"Эрмек","car":"01 KG 992 BI","phone":"","dailyRate":1800,"startDate":"2026-05-01","carryOver":0,
         "deposits":[mkd("d1","2026-05-01",10000,"депозит")],
         "payments":[mkp("p1","2026-05-01",3000),mkp("p2","2026-05-03",6400),mkp("p3","2026-05-04",2900),mkp("p4","2026-05-05",1800),mkp("p5","2026-05-07",1800),mkp("p6","2026-05-08",1800),mkp("p7","2026-05-09",1800),mkp("p8","2026-05-10",1800),mkp("p9","2026-05-11",1800),mkp("p10","2026-05-12",1800)],
         "offDays":["2026-05-09"]},
        {"id":"9","name":"Эркинбек","car":"01 KG 806 BI","phone":"","dailyRate":1800,"startDate":"2026-05-01","carryOver":0,
         "deposits":[mkd("d1","2026-05-01",20000,"депозит")],
         "payments":[mkp("p1","2026-05-03",3600),mkp("p2","2026-05-05",3600),mkp("p3","2026-05-06",3600),mkp("p4","2026-05-08",1800),mkp("p5","2026-05-10",1800),mkp("p6","2026-05-11",1800),mkp("p7","2026-05-13",1800)],
         "offDays":["2026-05-09"]},
        {"id":"10","name":"Нурсултан","car":"01 KG 642 BL","phone":"","dailyRate":1800,"startDate":"2026-05-06","carryOver":0,
         "deposits":[mkd("d1","2026-05-06",5000,"депозит"),mkd("d2","2026-05-07",500),mkd("d3","2026-05-08",500),mkd("d4","2026-05-09",1000),mkd("d5","2026-05-11",500),mkd("d6","2026-05-13",500)],
         "payments":[mkp("p1","2026-05-07",2800),mkp("p2","2026-05-08",800),mkp("p3","2026-05-09",3600),mkp("p4","2026-05-12",1800),mkp("p5","2026-05-13",1800)],
         "offDays":["2026-05-09"]},
        {"id":"11","name":"Ислам","car":"01 KG 804 BI","phone":"","dailyRate":1800,"startDate":"2026-05-01","carryOver":0,
         "deposits":[mkd("d1","2026-05-01",10000,"депозит"),mkd("d2","2026-05-04",1000)],
         "payments":[mkp("p1","2026-05-05",14256)],
         "offDays":["2026-05-09"]},
        {"id":"12","name":"Эгемберди","car":"01 KG 040 DH","phone":"","dailyRate":1800,"startDate":"2026-05-11","carryOver":0,
         "deposits":[mkd("d1","2026-05-11",5000,"депозит"),mkd("d2","2026-05-12",1800),mkd("d3","2026-05-13",1800)],
         "payments":[mkp("p1","2026-05-12",500),mkp("p2","2026-05-13",500)],
         "offDays":[]},
        {"id":"13","name":"Дмитрий","car":"01 KG 812 BI","phone":"","dailyRate":1600,"startDate":"2026-05-01","carryOver":30200,
         "deposits":[mkd("d1","2026-05-01",9000,"депозит")],
         "payments":[mkp("p1","2026-05-02",1600),mkp("p2","2026-05-06",3200),mkp("p3","2026-05-08",1600)],
         "offDays":["2026-05-09","2026-05-10","2026-05-11"]},
        {"id":"14","name":"Темирбек","car":"01 KG 643 BL","phone":"","dailyRate":1800,"startDate":"2026-05-01","carryOver":81824,
         "deposits":[mkd("d1","2026-05-01",17500,"депозит")],
         "payments":[mkp("p1","2026-05-03",2000),mkp("p2","2026-05-04",2000),mkp("p3","2026-05-06",2871),mkp("p4","2026-05-08",1800),mkp("p5","2026-05-09",4950),mkp("p6","2026-05-11",1485),mkp("p7","2026-05-13",1980)],
         "offDays":["2026-05-09"]},
    ]

def calc_balance(t):
    start = t["startDate"]
    end = datetime.now().strftime("%Y-%m-%d")
    if not start or start > end:
        return Number(t.get("carryOver", 0))
    off = set(t.get("offDays", []))
    pay_map = {}
    for p in t.get("payments", []):
        pay_map.setdefault(p["date"], []).append(p)
    dep_map = {}
    for d in t.get("deposits", []):
        dep_map.setdefault(d["date"], []).append(d)
    rate = float(t.get("dailyRate", 0))
    bal = float(t.get("carryOver", 0))
    cur = datetime.strptime(start, "%Y-%m-%d")
    end_dt = datetime.strptime(end, "%Y-%m-%d")
    while cur <= end_dt:
        ds = cur.strftime("%Y-%m-%d")
        is_off = ds in off
        paid = sum(float(p["amount"]) for p in pay_map.get(ds, []))
        dep = sum(float(d["amount"]) for d in dep_map.get(ds, []))
        bal = bal + (0 if is_off else rate) - paid - dep
        cur += timedelta(days=1)
    return bal

def fmt_num(n):
    n = float(n or 0)
    sign = "-" if n < 0 else ""
    return sign + f"{abs(n):,.0f}".replace(",", " ")

def fmt_date(s):
    if not s: return "—"
    p = s.split("-")
    return f"{p[2]}.{p[1]}.{p[0]}"

def get_tenant(data, tid):
    return next((t for t in data["tenants"] if t["id"] == tid), None)

# ── Keyboards ──────────────────────────────────────────────────────────────────
def main_menu_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📋 Все водители", callback_data="list")],
        [InlineKeyboardButton("💰 Суммарный долг", callback_data="total")],
        [InlineKeyboardButton("➕ Добавить водителя", callback_data="add_driver")],
    ])

def drivers_kb(data, page=0):
    tenants = sorted(data["tenants"], key=lambda t: calc_balance(t), reverse=True)
    buttons = []
    for t in tenants:
        bal = calc_balance(t)
        icon = "🔴" if bal > 0 else "✅"
        buttons.append([InlineKeyboardButton(
            f"{icon} {t['name']} — {fmt_num(bal)} KGS",
            callback_data=f"driver_{t['id']}"
        )])
    buttons.append([InlineKeyboardButton("🏠 Главная", callback_data="main")])
    return InlineKeyboardMarkup(buttons)

def driver_kb(tid):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💳 Добавить оплату", callback_data=f"pay_{tid}"),
         InlineKeyboardButton("🏦 Добавить депозит", callback_data=f"dep_{tid}")],
        [InlineKeyboardButton("🏖 Отметить выходной", callback_data=f"off_{tid}"),
         InlineKeyboardButton("📊 Детали по дням", callback_data=f"detail_{tid}")],
        [InlineKeyboardButton("◀️ Назад", callback_data="list")],
    ])

def wallet_kb(tid):
    buttons = [[InlineKeyboardButton(w, callback_data=f"wallet_{tid}_{w}")] for w in WALLETS]
    buttons.append([InlineKeyboardButton("❌ Отмена", callback_data=f"driver_{tid}")])
    return InlineKeyboardMarkup(buttons)

def cancel_kb(tid):
    return InlineKeyboardMarkup([[InlineKeyboardButton("❌ Отмена", callback_data=f"driver_{tid}")]])

# ── Handlers ───────────────────────────────────────────────────────────────────
async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    text = "🚙 *RENTCAR KG*\nУчёт аренды автомобилей\n\nВыбери действие:"
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=main_menu_kb())

async def button(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = load_data()
    cd = q.data

    # Main menu
    if cd == "main":
        await q.edit_message_text("🚙 *RENTCAR KG*\nВыбери действие:", parse_mode="Markdown", reply_markup=main_menu_kb())
        return

    # Total debt
    if cd == "total":
        total = sum(max(0, calc_balance(t)) for t in data["tenants"])
        debtors = sum(1 for t in data["tenants"] if calc_balance(t) > 0)
        text = f"💰 *Суммарный долг*\n\n`{fmt_num(total)} KGS`\n\nВодителей с долгом: {debtors} из {len(data['tenants'])}"
        await q.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ Назад", callback_data="main")]]))
        return

    # List drivers
    if cd == "list":
        tenants = sorted(data["tenants"], key=lambda t: calc_balance(t), reverse=True)
        total = sum(max(0, calc_balance(t)) for t in tenants)
        text = f"📋 *Все водители*\nСуммарный долг: `{fmt_num(total)} KGS`\n\nВыбери водителя:"
        await q.edit_message_text(text, parse_mode="Markdown", reply_markup=drivers_kb(data))
        return

    # Driver card
    if cd.startswith("driver_"):
        tid = cd.split("_", 1)[1]
        t = get_tenant(data, tid)
        if not t: return
        bal = calc_balance(t)
        icon = "🔴" if bal > 0 else "✅"
        work_days = 0
        start_dt = datetime.strptime(t["startDate"], "%Y-%m-%d")
        end_dt = datetime.now()
        off = set(t.get("offDays", []))
        cur = start_dt
        while cur <= end_dt:
            if cur.strftime("%Y-%m-%d") not in off:
                work_days += 1
            cur += timedelta(days=1)
        total_paid = sum(float(p["amount"]) for p in t.get("payments", []))
        total_dep = sum(float(d["amount"]) for d in t.get("deposits", []))
        text = (
            f"{icon} *{t['name']}*\n"
            f"🚗 {t['car']}\n\n"
            f"💸 *Долг на сегодня: `{fmt_num(bal)} KGS`*\n\n"
            f"📅 Ставка: {fmt_num(t['dailyRate'])} KGS/день\n"
            f"💚 Оплачено: {fmt_num(total_paid)} KGS\n"
            f"🏦 Депозит: {fmt_num(total_dep)} KGS\n"
            f"💼 Раб. дней: {work_days}\n"
            f"🏖 Выходных: {len(t.get('offDays', []))}\n"
            f"📆 С: {fmt_date(t['startDate'])}"
        )
        if t.get("carryOver", 0):
            text += f"\n📋 Перенос: {fmt_num(t['carryOver'])} KGS"
        await q.edit_message_text(text, parse_mode="Markdown", reply_markup=driver_kb(tid))
        return

    # Add payment - ask amount
    if cd.startswith("pay_"):
        tid = cd.split("_", 1)[1]
        t = get_tenant(data, tid)
        ctx.user_data["action"] = "pay"
        ctx.user_data["tid"] = tid
        ctx.user_data["step"] = "amount"
        await q.edit_message_text(
            f"💳 *Добавить оплату — {t['name']}*\n\nВведи сумму (KGS):",
            parse_mode="Markdown", reply_markup=cancel_kb(tid)
        )
        return

    # Add deposit - ask amount
    if cd.startswith("dep_"):
        tid = cd.split("_", 1)[1]
        t = get_tenant(data, tid)
        ctx.user_data["action"] = "dep"
        ctx.user_data["tid"] = tid
        ctx.user_data["step"] = "amount"
        await q.edit_message_text(
            f"🏦 *Добавить депозит — {t['name']}*\n\nВведи сумму (KGS):",
            parse_mode="Markdown", reply_markup=cancel_kb(tid)
        )
        return

    # Add off day - ask date
    if cd.startswith("off_"):
        tid = cd.split("_", 1)[1]
        t = get_tenant(data, tid)
        ctx.user_data["action"] = "off"
        ctx.user_data["tid"] = tid
        ctx.user_data["step"] = "date"
        today = datetime.now().strftime("%d.%m.%Y")
        await q.edit_message_text(
            f"🏖 *Выходной день — {t['name']}*\n\nВведи дату в формате ДД.ММ.ГГГГ\n(например: {today}):",
            parse_mode="Markdown", reply_markup=cancel_kb(tid)
        )
        return

    # Wallet selected
    if cd.startswith("wallet_"):
        parts = cd.split("_", 2)
        tid = parts[1]
        wallet = parts[2]
        ctx.user_data["wallet"] = wallet
        ctx.user_data["step"] = "note"
        t = get_tenant(data, tid)
        await q.edit_message_text(
            f"💳 *Оплата — {t['name']}*\nКошелёк: {wallet}\n\nВведи примечание (или напиши `-` чтобы пропустить):",
            parse_mode="Markdown", reply_markup=cancel_kb(tid)
        )
        return

    # Detail table
    if cd.startswith("detail_"):
        tid = cd.split("_", 1)[1]
        t = get_tenant(data, tid)
        if not t: return
        off = set(t.get("offDays", []))
        pay_map = {}
        for p in t.get("payments", []):
            pay_map.setdefault(p["date"], []).append(p)
        dep_map = {}
        for d in t.get("deposits", []):
            dep_map.setdefault(d["date"], []).append(d)
        rate = float(t.get("dailyRate", 0))
        bal = float(t.get("carryOver", 0))
        end = datetime.now().strftime("%Y-%m-%d")
        cur = datetime.strptime(t["startDate"], "%Y-%m-%d")
        end_dt = datetime.strptime(end, "%Y-%m-%d")
        lines = [f"📊 *{t['name']} — {t['car']}*\n"]
        if t.get("carryOver", 0):
            lines.append(f"📋 Перенос: {fmt_num(t['carryOver'])} KGS")
        row_count = 0
        while cur <= end_dt:
            ds = cur.strftime("%Y-%m-%d")
            fd = cur.strftime("%d.%m")
            is_off = ds in off
            paid = sum(float(p["amount"]) for p in pay_map.get(ds, []))
            dep = sum(float(d["amount"]) for d in dep_map.get(ds, []))
            bal = bal + (0 if is_off else rate) - paid - dep
            if is_off:
                lines.append(f"🏖 {fd} | вых | пл:{fmt_num(paid)} | *{fmt_num(bal)}*")
            elif paid > 0 or dep > 0:
                lines.append(f"✅ {fd} | +{fmt_num(rate)} | пл:{fmt_num(paid)} | *{fmt_num(bal)}*")
            row_count += 1
            cur += timedelta(days=1)
        # Show last 14 days only to fit in message
        recent = lines[:1] + lines[max(1, len(lines)-14):]
        text = "\n".join(recent)
        if len(lines) > 15:
            text = lines[0] + f"\n_(показаны последние 14 дней)_\n\n" + "\n".join(lines[max(1,len(lines)-14):])
        await q.edit_message_text(text, parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ Назад", callback_data=f"driver_{tid}")]]))
        return

    # Add driver
    if cd == "add_driver":
        ctx.user_data["action"] = "add"
        ctx.user_data["step"] = "name"
        await q.edit_message_text(
            "➕ *Новый водитель*\n\nВведи имя водителя:",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ Отмена", callback_data="main")]])
        )
        return

async def text_handler(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    action = ctx.user_data.get("action")
    step = ctx.user_data.get("step")
    tid = ctx.user_data.get("tid")
    text = update.message.text.strip()

    if not action:
        await update.message.reply_text("Используй /start чтобы начать.", reply_markup=main_menu_kb())
        return

    # ── ADD PAYMENT ──
    if action == "pay":
        if step == "amount":
            try:
                amount = float(text.replace(" ", "").replace(",", "."))
                ctx.user_data["amount"] = amount
                ctx.user_data["step"] = "date"
                today = datetime.now().strftime("%d.%m.%Y")
                t = get_tenant(data, tid)
                await update.message.reply_text(
                    f"💳 Сумма: *{fmt_num(amount)} KGS*\n\nВведи дату платежа (ДД.ММ.ГГГГ)\nили напиши `сегодня`:",
                    parse_mode="Markdown", reply_markup=cancel_kb(tid)
                )
            except:
                await update.message.reply_text("❌ Введи число, например: `1800`", parse_mode="Markdown")
            return

        if step == "date":
            try:
                if text.lower() in ["сегодня", "today", "-"]:
                    date_str = datetime.now().strftime("%Y-%m-%d")
                else:
                    d = datetime.strptime(text, "%d.%m.%Y")
                    date_str = d.strftime("%Y-%m-%d")
                ctx.user_data["date"] = date_str
                ctx.user_data["step"] = "wallet"
                t = get_tenant(data, tid)
                await update.message.reply_text(
                    f"💳 Выбери кошелёк:",
                    reply_markup=wallet_kb(tid)
                )
            except:
                await update.message.reply_text("❌ Формат даты: ДД.ММ.ГГГГ (например: 14.05.2026)")
            return

        if step == "note":
            note = "" if text == "-" else text
            amount = ctx.user_data.get("amount", 0)
            date_str = ctx.user_data.get("date", datetime.now().strftime("%Y-%m-%d"))
            wallet = ctx.user_data.get("wallet", "Mbank")
            t = get_tenant(data, tid)
            if t:
                new_pay = {"id": f"p{datetime.now().timestamp()}", "date": date_str, "amount": amount, "wallet": wallet, "note": note}
                t["payments"].append(new_pay)
                save_data(data)
                bal = calc_balance(t)
                icon = "🔴" if bal > 0 else "✅"
                await update.message.reply_text(
                    f"✅ *Оплата добавлена!*\n\n{t['name']} — {fmt_date(date_str)}\nСумма: *{fmt_num(amount)} KGS*\nКошелёк: {wallet}\n\n{icon} Долг сейчас: *{fmt_num(bal)} KGS*",
                    parse_mode="Markdown", reply_markup=driver_kb(tid)
                )
                ctx.user_data.clear()
            return

    # ── ADD DEPOSIT ──
    if action == "dep":
        if step == "amount":
            try:
                amount = float(text.replace(" ", "").replace(",", "."))
                ctx.user_data["amount"] = amount
                ctx.user_data["step"] = "date"
                await update.message.reply_text(
                    f"🏦 Сумма: *{fmt_num(amount)} KGS*\n\nВведи дату (ДД.ММ.ГГГГ) или напиши `сегодня`:",
                    parse_mode="Markdown"
                )
            except:
                await update.message.reply_text("❌ Введи число, например: `10000`", parse_mode="Markdown")
            return

        if step == "date":
            try:
                if text.lower() in ["сегодня", "today", "-"]:
                    date_str = datetime.now().strftime("%Y-%m-%d")
                else:
                    d = datetime.strptime(text, "%d.%m.%Y")
                    date_str = d.strftime("%Y-%m-%d")
                amount = ctx.user_data.get("amount", 0)
                t = get_tenant(data, tid)
                if t:
                    new_dep = {"id": f"d{datetime.now().timestamp()}", "date": date_str, "amount": amount, "note": ""}
                    t["deposits"].append(new_dep)
                    save_data(data)
                    bal = calc_balance(t)
                    await update.message.reply_text(
                        f"✅ *Депозит добавлен!*\n\n{t['name']} — {fmt_date(date_str)}\nСумма: *{fmt_num(amount)} KGS*\n\n💸 Долг сейчас: *{fmt_num(bal)} KGS*",
                        parse_mode="Markdown", reply_markup=driver_kb(tid)
                    )
                    ctx.user_data.clear()
            except:
                await update.message.reply_text("❌ Формат даты: ДД.ММ.ГГГГ")
            return

    # ── ADD OFF DAY ──
    if action == "off":
        if step == "date":
            try:
                if text.lower() in ["сегодня", "today"]:
                    date_str = datetime.now().strftime("%Y-%m-%d")
                else:
                    d = datetime.strptime(text, "%d.%m.%Y")
                    date_str = d.strftime("%Y-%m-%d")
                t = get_tenant(data, tid)
                if t:
                    if date_str not in t.get("offDays", []):
                        t.setdefault("offDays", []).append(date_str)
                        t["offDays"].sort()
                        save_data(data)
                        await update.message.reply_text(
                            f"✅ *Выходной добавлен!*\n\n{t['name']} — {fmt_date(date_str)}\nЭтот день не учитывается в начислениях.",
                            parse_mode="Markdown", reply_markup=driver_kb(tid)
                        )
                    else:
                        await update.message.reply_text(f"ℹ️ {fmt_date(date_str)} уже отмечен как выходной.", reply_markup=driver_kb(tid))
                    ctx.user_data.clear()
            except:
                await update.message.reply_text("❌ Формат даты: ДД.ММ.ГГГГ (например: 09.05.2026)")
            return

    # ── ADD DRIVER ──
    if action == "add":
        if step == "name":
            ctx.user_data["new_name"] = text
            ctx.user_data["step"] = "car"
            await update.message.reply_text(f"👤 Имя: *{text}*\n\nВведи гос. номер авто (например: 01 KG 645 BL):", parse_mode="Markdown")
            return
        if step == "car":
            ctx.user_data["new_car"] = text
            ctx.user_data["step"] = "rate"
            await update.message.reply_text(f"🚗 Авто: *{text}*\n\nВведи ставку в день (KGS):", parse_mode="Markdown")
            return
        if step == "rate":
            try:
                rate = float(text.replace(" ", ""))
                ctx.user_data["new_rate"] = rate
                ctx.user_data["step"] = "start"
                today_fmt = datetime.now().strftime("%d.%m.%Y")
                await update.message.reply_text(f"💰 Ставка: *{fmt_num(rate)} KGS/день*\n\nВведи дату начала (ДД.ММ.ГГГГ) или `сегодня`:", parse_mode="Markdown")
            except:
                await update.message.reply_text("❌ Введи число, например: `1800`", parse_mode="Markdown")
            return
        if step == "start":
            try:
                if text.lower() in ["сегодня", "today"]:
                    date_str = datetime.now().strftime("%Y-%m-%d")
                else:
                    d = datetime.strptime(text, "%d.%m.%Y")
                    date_str = d.strftime("%Y-%m-%d")
                ctx.user_data["new_start"] = date_str
                ctx.user_data["step"] = "carry"
                await update.message.reply_text(f"📅 Дата начала: *{fmt_date(date_str)}*\n\nЕсть долг с прошлого периода? Введи сумму или `0`:", parse_mode="Markdown")
            except:
                await update.message.reply_text("❌ Формат: ДД.ММ.ГГГГ")
            return
        if step == "carry":
            try:
                carry = float(text.replace(" ", "").replace(",", "."))
                new_t = {
                    "id": str(int(datetime.now().timestamp())),
                    "name": ctx.user_data.get("new_name", ""),
                    "car": ctx.user_data.get("new_car", ""),
                    "phone": "",
                    "dailyRate": ctx.user_data.get("new_rate", 1800),
                    "startDate": ctx.user_data.get("new_start", datetime.now().strftime("%Y-%m-%d")),
                    "carryOver": carry,
                    "payments": [],
                    "deposits": [],
                    "offDays": []
                }
                data["tenants"].append(new_t)
                save_data(data)
                bal = calc_balance(new_t)
                await update.message.reply_text(
                    f"✅ *Водитель добавлен!*\n\n👤 {new_t['name']}\n🚗 {new_t['car']}\n💰 {fmt_num(new_t['dailyRate'])} KGS/день\n📅 С {fmt_date(new_t['startDate'])}\n\n💸 Долг: *{fmt_num(bal)} KGS*",
                    parse_mode="Markdown", reply_markup=main_menu_kb()
                )
                ctx.user_data.clear()
            except:
                await update.message.reply_text("❌ Введи число, например: `0`", parse_mode="Markdown")
            return

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))
    logger.info("Бот запущен!")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
