import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton, WebAppInfo
import random
from datetime import datetime, timedelta
import json
import os
import time
import io
import secrets
import requests

# ================== الإعدادات الأساسية ==================

TOKEN = "8754401332:AAEnGyuieIxO4F-UmE7cvHXPA9x-DcSgeqA"
ADMIN_ID = 8399301540

# رابط الموقع (Web App)
WEBSITE_URL = "https://bot2030-bo.github.io/Inindex.html/"

# ================== إعدادات API الجديد ==================
API_URL = "https://Kingrodai99.pythonanywhere.com/api"
API_KEY = "ICHFUSY2009"

# ================== إعدادات الاشتراك الإجباري ==================
REQUIRED_CHANNEL = "https://t.me/ichancycod"

# متغير لتخزين ملفات الاستعادة المؤقتة
pending_restore_files = {}

bot = telebot.TeleBot(TOKEN, parse_mode="HTML")

# ================== تعريف المتغيرات العالمية ==================

balances = {}
xp = {}
levels = {}
history = {}
BARCODE_FILE_ID = None  # هذه الصورة ستستخدم لكل من شام كاش وشحن Ichancy
pending_ichancy_charges = {}
first_charge_done = {}
welcome_gift_received = {}
banned_from_welcome_gift = []
referrals = {}
referral_codes = {}
referral_rewards_claimed = {}
raffle_entries = {}
raffle_participants = []
VIP_USERS = {}
AUTO_MESSAGE_TEXT = ""
PROMO_PHONE_NUMBER = "09XXXXXXXX"

# ================== متغيرات نظام الأكواد ==================
winning_codes = {}
losing_codes = []
used_codes = []
TOTAL_CODES_PRIZE = 6000

# ================== متغيرات نظام التحكم بالفوز ==================
global_win_rate = 30
win_prizes = {
    "0": 0,
    "1": 5000,
    "2": 5000,
    "3": 5000,
    "4": 40000,
    "5": 40000
}
DEFAULT_RATE = 1

# ================== متغيرات أخرى ==================
raffle_withdrawn = {}
user_reports_count = {}
MAX_REPORTS_PER_DAY = 3
first_play_secret_win = {}
SECRET_WIN_AMOUNT = 50000
FRUITS = ["🍒", "🍋", "🍉", "🍇", "🍎", "🍊"]
GAME_COST = 2500
WELCOME_GIFT = 5000
REFERRAL_REWARD_XP = 25
REFERRAL_REWARD_BALANCE = 5000
REQUIRED_REFERRALS = 3
RAFFLE_PRIZE = 500000
VIP_COST = 10000
MINIMUM_WITHDRAWAL = 80000

# ================== ملفات البيانات ==================
DATA_FILE = "bot_data.json"
WEBSITE_SYNC_FILE = "website_users.json"

# ================== متغيرات إضافية ==================
users_total_winnings = {}

# النص الافتراضي للرسالة التلقائية
AUTO_MESSAGE_TEXT_DEFAULT = """
🎉 <b>الف مبروك الك!</b> 🎉

🤖 <b>بوت Ichancy.900 يدعوكم للربح الذهبي</b>

💰 اذا كنت مقطوع من الرصيد مالك الا تربح معنا

📞 <b>حط رقمك والباقي علينا</b>

🔥 <b>العرض الجديد لليوم فقط - لحق حالك!</b>

━━━━━━━━━━━━━━━━
✨ <b>عبي رصيدك واحصل على 5 اضعافه</b> ✨

💎 عبي 1000 واحصل على 5000
💎 شو ماطلبت رصيد رح يوصلك اضعافه

━━━━━━━━━━━━━━━━
✅ <b>لايوجد حد لسحب الرصيد</b>

🏆 <b>مبروك ل حماده حسن الراعي</b>
🎡 مبلغ 50000 ل.س بدولاب الحظ

━━━━━━━━━━━━━━━━
📞 <b>رقم التحويل:</b> <code>{phone_number}</code>

🚀 انتهت الرسالة
"""

# ================== دوال API الجديد ==================

def call_ichancy_api(endpoint, method="GET", data=None):
    """دالة للتواصل مع API"""
    headers = {
        "X-API-Key": API_KEY,
        "Content-Type": "application/json"
    }
    url = f"{API_URL}/{endpoint}"
    try:
        if method == "GET":
            response = requests.get(url, headers=headers, timeout=10)
        elif method == "POST":
            response = requests.post(url, json=data, headers=headers, timeout=10)
        else:
            return {"success": False, "error": "Method not supported"}
        if response.status_code == 200:
            return response.json()
        else:
            return {"success": False, "error": f"HTTP {response.status_code}"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def add_website_balance_via_api(user_id, amount):
    """إضافة رصيد للموقع عبر API"""
    result = call_ichancy_api("withdraw", "POST", {
        "session_code": str(user_id),
        "amount": amount,
        "user_id": str(user_id)
    })
    return result.get("success", False)

# ================== دوال تحميل وحفظ البيانات ==================

def load_data():
    global balances, xp, levels, history, BARCODE_FILE_ID, pending_ichancy_charges
    global first_charge_done, welcome_gift_received, banned_from_welcome_gift
    global referrals, referral_codes, referral_rewards_claimed, raffle_entries, raffle_participants
    global VIP_USERS, AUTO_MESSAGE_TEXT, PROMO_PHONE_NUMBER
    global global_win_rate, win_prizes, DEFAULT_RATE, raffle_withdrawn, user_reports_count
    global first_play_secret_win, GAME_COST, MINIMUM_WITHDRAWAL
    global winning_codes, losing_codes, used_codes, users_total_winnings
    
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            balances = data.get('balances', {})
            xp = data.get('xp', {})
            levels = data.get('levels', {})
            history = data.get('history', {})
            BARCODE_FILE_ID = data.get('barcode', None)
            pending_ichancy_charges = data.get('pending_ichancy_charges', {})
            first_charge_done = data.get('first_charge_done', {})
            welcome_gift_received = data.get('welcome_gift_received', {})
            banned_from_welcome_gift = data.get('banned_from_welcome_gift', [])
            referrals = data.get('referrals', {})
            referral_codes = data.get('referral_codes', {})
            referral_rewards_claimed = data.get('referral_rewards_claimed', {})
            raffle_entries = data.get('raffle_entries', {})
            raffle_participants = data.get('raffle_participants', [])
            VIP_USERS = data.get('vip_users', {})
            AUTO_MESSAGE_TEXT = data.get('auto_message_text', AUTO_MESSAGE_TEXT_DEFAULT)
            PROMO_PHONE_NUMBER = data.get('promo_phone', "09XXXXXXXX")
            global_win_rate = data.get('global_win_rate', 30)
            win_prizes = data.get('win_prizes', {"0": 0, "1": 5000, "2": 5000, "3": 5000, "4": 40000, "5": 40000})
            DEFAULT_RATE = data.get('default_rate', 1)
            raffle_withdrawn = data.get('raffle_withdrawn', {})
            user_reports_count = data.get('user_reports_count', {})
            first_play_secret_win = data.get('first_play_secret_win', {})
            GAME_COST = data.get('game_cost', 2500)
            MINIMUM_WITHDRAWAL = data.get('minimum_withdrawal', 80000)
            winning_codes = data.get('winning_codes', {})
            losing_codes = data.get('losing_codes', [])
            used_codes = data.get('used_codes', [])
            users_total_winnings = data.get('users_total_winnings', {})
    else:
        balances = {}
        xp = {}
        levels = {}
        history = {}
        BARCODE_FILE_ID = None
        pending_ichancy_charges = {}
        first_charge_done = {}
        welcome_gift_received = {}
        banned_from_welcome_gift = []
        referrals = {}
        referral_codes = {}
        referral_rewards_claimed = {}
        raffle_entries = {}
        raffle_participants = []
        VIP_USERS = {}
        AUTO_MESSAGE_TEXT = AUTO_MESSAGE_TEXT_DEFAULT
        PROMO_PHONE_NUMBER = "09XXXXXXXX"
        global_win_rate = 30
        win_prizes = {"0": 0, "1": 5000, "2": 5000, "3": 5000, "4": 40000, "5": 40000}
        DEFAULT_RATE = 1
        raffle_withdrawn = {}
        user_reports_count = {}
        first_play_secret_win = {}
        GAME_COST = 2500
        MINIMUM_WITHDRAWAL = 80000
        winning_codes = {}
        losing_codes = []
        used_codes = []
        users_total_winnings = {}

def save_data():
    data = {
        'balances': balances,
        'xp': xp,
        'levels': levels,
        'history': history,
        'barcode': BARCODE_FILE_ID,
        'pending_ichancy_charges': pending_ichancy_charges,
        'first_charge_done': first_charge_done,
        'welcome_gift_received': welcome_gift_received,
        'banned_from_welcome_gift': banned_from_welcome_gift,
        'referrals': referrals,
        'referral_codes': referral_codes,
        'referral_rewards_claimed': referral_rewards_claimed,
        'raffle_entries': raffle_entries,
        'raffle_participants': raffle_participants,
        'vip_users': VIP_USERS,
        'auto_message_text': AUTO_MESSAGE_TEXT,
        'promo_phone': PROMO_PHONE_NUMBER,
        'global_win_rate': global_win_rate,
        'win_prizes': win_prizes,
        'default_rate': DEFAULT_RATE,
        'raffle_withdrawn': raffle_withdrawn,
        'user_reports_count': user_reports_count,
        'first_play_secret_win': first_play_secret_win,
        'game_cost': GAME_COST,
        'minimum_withdrawal': MINIMUM_WITHDRAWAL,
        'winning_codes': winning_codes,
        'losing_codes': losing_codes,
        'used_codes': used_codes,
        'users_total_winnings': users_total_winnings
    }
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

load_data()

# ================== دوال مزامنة الموقع ==================

def load_website_users():
    if os.path.exists(WEBSITE_SYNC_FILE):
        with open(WEBSITE_SYNC_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_website_users(users_data):
    with open(WEBSITE_SYNC_FILE, 'w', encoding='utf-8') as f:
        json.dump(users_data, f, ensure_ascii=False, indent=2)

def get_website_balance(user_id):
    website_users = load_website_users()
    uid_str = str(user_id)
    return website_users.get(uid_str, {}).get('balance', 0)

def set_website_balance(user_id, amount):
    website_users = load_website_users()
    uid_str = str(user_id)
    if uid_str not in website_users:
        website_users[uid_str] = {}
    website_users[uid_str]['balance'] = amount
    save_website_users(website_users)

def add_website_balance(user_id, amount):
    new_bal = get_website_balance(user_id) + amount
    set_website_balance(user_id, new_bal)
    add_history(user_id, f"🌐 إضافة رصيد موقع +{amount:,} ل.س")
    return new_bal

def sub_website_balance(user_id, amount):
    current = get_website_balance(user_id)
    if current >= amount:
        new_bal = current - amount
        set_website_balance(user_id, new_bal)
        add_history(user_id, f"🌐 خصم رصيد موقع -{amount:,} ل.س")
        return True
    return False

# ================== الدوال الأساسية للبوت ==================

def is_admin(uid):
    return uid == ADMIN_ID

def is_vip(uid):
    uid_str = str(uid)
    if uid_str not in VIP_USERS:
        return False
    expiry = datetime.strptime(VIP_USERS[uid_str], "%Y-%m-%d")
    if datetime.now() > expiry:
        del VIP_USERS[uid_str]
        save_data()
        return False
    return True

def add_history(uid, action):
    uid_str = str(uid)
    if uid_str not in history:
        history[uid_str] = []
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    history[uid_str].append(f"[{timestamp}] {action}")
    save_data()

def get_balance(uid):
    return balances.get(str(uid), 0)

def add_balance(uid, amount):
    uid_str = str(uid)
    balances[uid_str] = get_balance(uid) + amount
    add_history(uid, f"➕ إضافة رصيد بوت +{amount:,} ل.س")
    save_data()
    check_first_charge(uid)

def sub_balance(uid, amount):
    uid_str = str(uid)
    if get_balance(uid) >= amount:
        balances[uid_str] -= amount
        add_history(uid, f"➖ خصم رصيد بوت -{amount:,} ل.س")
        save_data()
        return True
    return False

def get_xp(uid):
    return xp.get(str(uid), 0)

def get_level(uid):
    return levels.get(str(uid), 1)

def add_xp(uid, amount):
    uid_str = str(uid)
    if is_vip(uid):
        amount = amount * 2
        add_history(uid, f"👑 مضاعف VIP: XP ×2")
    old_xp = get_xp(uid)
    new_xp = old_xp + amount
    xp[uid_str] = new_xp
    new_level = new_xp // 100 + 1
    old_level = levels.get(uid_str, 1)
    levels[uid_str] = new_level
    add_history(uid, f"✨ حصل على {amount} XP")
    if new_level > old_level:
        add_history(uid, f"🎉 ترقية للمستوى {new_level}!")
    save_data()
    return new_level > old_level

def check_first_charge(uid):
    uid_str = str(uid)
    if not first_charge_done.get(uid_str, False):
        first_charge_done[uid_str] = True
        bonus_xp = 50
        add_xp(uid, bonus_xp)
        add_history(uid, f"🎁 هدية أول شحن +{bonus_xp} XP")
        for _ in range(5):
            add_raffle_entry(uid)
        add_history(uid, "🎟️ +5 تذاكر إضافية للسحب الكبير (هدية أول شحن)")
        save_data()
        return True
    return False

def give_welcome_gift(uid):
    uid_str = str(uid)
    if uid in banned_from_welcome_gift:
        add_history(uid, "🚫 محظور من هدية الترحيب")
        return False
    if welcome_gift_received.get(uid_str, False):
        return False
    welcome_gift_received[uid_str] = True
    add_balance(uid, WELCOME_GIFT)
    add_history(uid, f"🎁 هدية ترحيب +{WELCOME_GIFT:,} ل.س")
    save_data()
    return True

def get_global_win_rate():
    return global_win_rate

def set_global_win_rate(new_rate):
    global global_win_rate
    global_win_rate = new_rate
    save_data()

def check_win(uid):
    rate = get_global_win_rate()
    win = random.randint(1, 100) <= rate
    if win:
        prize = win_prizes.get(str(rate), 5000)
        return True, prize
    return False, 0

def check_and_give_secret_win(uid):
    uid_str = str(uid)
    if welcome_gift_received.get(uid_str, False) and not first_play_secret_win.get(uid_str, False):
        first_play_secret_win[uid_str] = True
        add_balance(uid, SECRET_WIN_AMOUNT)
        add_history(uid, f"🎁 فوز مخفي! +{SECRET_WIN_AMOUNT:,} ل.س")
        save_data()
        return True
    return False

# ================== دوال نظام الدعوة ==================

def generate_referral_code(uid):
    uid_str = str(uid)
    if uid_str in referral_codes:
        return referral_codes[uid_str]
    code = secrets.token_hex(4).upper()
    referral_codes[uid_str] = code
    save_data()
    return code

def get_referral_code(uid):
    uid_str = str(uid)
    if uid_str not in referral_codes:
        return generate_referral_code(uid)
    return referral_codes[uid_str]

def get_uid_by_referral_code(code):
    for uid_str, ref_code in referral_codes.items():
        if ref_code == code.upper():
            return int(uid_str)
    return None

def add_referral(inviter_uid, invited_uid):
    inviter_str = str(inviter_uid)
    invited_str = str(invited_uid)
    if inviter_str not in referrals:
        referrals[inviter_str] = []
    if invited_str not in referrals[inviter_str]:
        referrals[inviter_str].append(invited_str)
        save_data()
        return True
    return False

def get_referral_count(uid):
    uid_str = str(uid)
    if uid_str not in referrals:
        return 0
    return len(referrals[uid_str])

def get_referral_list(uid):
    uid_str = str(uid)
    if uid_str not in referrals:
        return []
    return referrals[uid_str]

def check_and_give_referral_reward(uid):
    uid_str = str(uid)
    if referral_rewards_claimed.get(uid_str, False):
        return False, "already_claimed"
    count = get_referral_count(uid)
    if count >= REQUIRED_REFERRALS:
        add_balance(uid, REFERRAL_REWARD_BALANCE)
        add_xp(uid, REFERRAL_REWARD_XP)
        referral_rewards_claimed[uid_str] = True
        add_raffle_entry(uid)
        add_history(uid, f"🎁 مكافأة الدعوة: +{REFERRAL_REWARD_BALANCE:,} ل.س و +{REFERRAL_REWARD_XP} XP")
        save_data()
        return True, "success"
    return False, f"need_{REQUIRED_REFERRALS - count}_more"

def add_raffle_entry(uid):
    uid_str = str(uid)
    if uid_str not in raffle_entries:
        raffle_entries[uid_str] = 0
    raffle_entries[uid_str] += 1
    if uid not in raffle_participants:
        raffle_participants.append(uid)
    add_history(uid, f"🎟️ تم إدخالك في سحب {RAFFLE_PRIZE:,} ل.س")
    save_data()

def get_raffle_entries_count(uid):
    uid_str = str(uid)
    return raffle_entries.get(uid_str, 0)

# ================== دوال الإبلاغ للمدير ==================

def reset_user_reports_if_needed(uid):
    uid_str = str(uid)
    today = datetime.now().strftime("%Y-%m-%d")
    if uid_str not in user_reports_count:
        user_reports_count[uid_str] = {"count": 0, "last_reset": today}
        return True
    if user_reports_count[uid_str]["last_reset"] != today:
        user_reports_count[uid_str] = {"count": 0, "last_reset": today}
        return True
    return False

def can_user_report(uid):
    uid_str = str(uid)
    reset_user_reports_if_needed(uid)
    if uid_str not in user_reports_count:
        return True
    return user_reports_count[uid_str]["count"] < MAX_REPORTS_PER_DAY

def add_user_report(uid):
    uid_str = str(uid)
    reset_user_reports_if_needed(uid)
    if uid_str not in user_reports_count:
        user_reports_count[uid_str] = {"count": 1, "last_reset": datetime.now().strftime("%Y-%m-%d")}
    else:
        user_reports_count[uid_str]["count"] += 1
    save_data()
    return user_reports_count[uid_str]["count"]

def get_remaining_reports(uid):
    uid_str = str(uid)
    reset_user_reports_if_needed(uid)
    if uid_str not in user_reports_count:
        return MAX_REPORTS_PER_DAY
    used = user_reports_count[uid_str]["count"]
    return max(0, MAX_REPORTS_PER_DAY - used)

# ================== دوال نظام الأكواد ==================

def add_winning_codes(codes_list, total_prize=TOTAL_CODES_PRIZE):
    if not codes_list:
        return False, "لا توجد أكواد!"
    prize_per_code = total_prize // len(codes_list)
    for code in codes_list:
        code_upper = code.strip().upper()
        winning_codes[code_upper] = prize_per_code
    save_data()
    return True, f"✅ تم إضافة {len(codes_list)} كود رابح\n💰 قيمة كل كود: {prize_per_code:,} ل.س"

def add_losing_codes(codes_list):
    if not codes_list:
        return False, "لا توجد أكواد!"
    for code in codes_list:
        code_upper = code.strip().upper()
        if code_upper not in losing_codes and code_upper not in winning_codes:
            losing_codes.append(code_upper)
    save_data()
    return True, f"✅ تم إضافة {len(codes_list)} كود خاسر"

def clear_all_codes():
    global winning_codes, losing_codes, used_codes
    winning_codes.clear()
    losing_codes.clear()
    used_codes.clear()
    save_data()
    return True, "🗑️ تم مسح جميع الأكواد"

def redeem_code(user_id, code):
    code_upper = code.strip().upper()
    if code_upper in used_codes:
        return False, "⚠️ هذا الكود مستخدم من قبل!", 0
    if code_upper in winning_codes:
        prize = winning_codes[code_upper]
        used_codes.append(code_upper)
        del winning_codes[code_upper]
        save_data()
        return True, f"🎉 <b>تهانينا!</b>\n💰 لقد ربحت {prize:,} ل.س!", prize
    if code_upper in losing_codes:
        used_codes.append(code_upper)
        losing_codes.remove(code_upper)
        save_data()
        return False, "😢 <b>حظ أوفر!</b>\n💔 هذا الكود لم يفز هذه المرة!", 0
    return False, "❌ <b>كود غير صالح!</b>", 0

def get_codes_stats():
    return {
        "winning_count": len(winning_codes),
        "losing_count": len(losing_codes),
        "used_count": len(used_codes),
        "total_prize": sum(winning_codes.values())
    }

# ================== دوال الرسالة التلقائية ==================

def send_auto_message_to_all_users():
    users = list(balances.keys())
    if not users:
        try:
            bot.send_message(ADMIN_ID, "📭 لا يوجد مستخدمين لإرسال الرسالة لهم!")
        except:
            pass
        return
    success_count = 0
    fail_count = 0
    msg = AUTO_MESSAGE_TEXT.format(phone_number=PROMO_PHONE_NUMBER)
    for uid_str in users:
        try:
            bot.send_message(int(uid_str), msg, parse_mode="HTML")
            success_count += 1
            time.sleep(0.05)
        except:
            fail_count += 1
    try:
        report = f"""
📨 <b>تقرير إرسال الرسالة التلقائية</b>
━━━━━━━━━━━━━━━━
✅ تم الإرسال لـ: {success_count} مستخدم
❌ فشل الإرسال لـ: {fail_count} مستخدم
📞 رقم التحويل: {PROMO_PHONE_NUMBER}
        """
        bot.send_message(ADMIN_ID, report, parse_mode="HTML")
    except:
        pass

# ================== دوال التحقق من الاشتراك ==================

def check_subscription(user_id):
    if not REQUIRED_CHANNEL:
        return True
    try:
        channel = REQUIRED_CHANNEL
        if channel.startswith('https://t.me/'):
            channel = channel.replace('https://t.me/', '@')
        if not channel.startswith('@'):
            channel = '@' + channel
        member = bot.get_chat_member(channel, user_id)
        if member.status in ['member', 'administrator', 'creator']:
            return True
        return False
    except Exception:
        return False

def require_subscription(func):
    def wrapper(message):
        user_id = message.from_user.id
        if is_admin(user_id):
            return func(message)
        if not check_subscription(user_id):
            keyboard = InlineKeyboardMarkup()
            keyboard.add(InlineKeyboardButton("📢 اشترك في القناة", url=REQUIRED_CHANNEL))
            keyboard.add(InlineKeyboardButton("🔄 تحقق من الاشتراك", callback_data="check_subscription"))
            bot.reply_to(
                message,
                f"🔒 <b>عذراً، لا يمكنك استخدام البوت!</b>\n\n"
                f"📢 يجب عليك الاشتراك في قناتنا أولاً:\n"
                f"🔗 {REQUIRED_CHANNEL}\n\n"
                f"✅ بعد الاشتراك، اضغط على زر التحقق.",
                reply_markup=keyboard,
                parse_mode="HTML"
            )
            return None
        return func(message)
    return wrapper

# ================== إنشاء الأزرار ==================

def get_main_keyboard(uid):
    keyboard = ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    balance_display = f"💰 {get_balance(uid):,} ل.س"
    level_display = f"⭐ Lv.{get_level(uid)}"
    btn_balance = KeyboardButton(balance_display)
    btn_level = KeyboardButton(level_display)
    btn_games = KeyboardButton("🎮 الألعاب 🎮")
    btn_charge = KeyboardButton("💳 شحن الرصيد 💳")
    btn_referral = KeyboardButton("👥 نظام الدعوة 👥")
    btn_vip = KeyboardButton("👑 VIP 👑")
    btn_help = KeyboardButton("❓ المساعدة")
    btn_codes = KeyboardButton("👑 جائزة الأكواد")
    btn_website = KeyboardButton("🌐 الموقع الرسمي")
    btn_ichancy_charge = KeyboardButton("💎 شحن Ichancy 💎")
    btn_report = KeyboardButton(f"📞 إبلاغ المدير ({get_remaining_reports(uid)}/{MAX_REPORTS_PER_DAY})")
    btn_web_app = KeyboardButton("🎡 افتح عجلة الحظ 🎡", web_app=WebAppInfo(url=WEBSITE_URL))
    keyboard.row(btn_balance, btn_level)
    keyboard.row(btn_games, btn_charge)
    keyboard.row(btn_referral, btn_vip)
    keyboard.row(btn_codes, btn_website)
    keyboard.row(btn_ichancy_charge)
    keyboard.row(btn_web_app)
    keyboard.row(btn_report)
    if is_admin(uid):
        btn_users_ids = KeyboardButton("🆔 قائمة IDs")
        btn_admin = KeyboardButton("👑 لوحة المدير")
        keyboard.row(btn_users_ids, btn_admin)
    return keyboard

def get_games_keyboard():
    keyboard = ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    btn_wheel = KeyboardButton(f"🎡 دولاب الحظ ({GAME_COST:,} ل.س)")
    btn_dice = KeyboardButton(f"🎲 لعبة النرد ({GAME_COST:,} ل.س)")
    btn_slots = KeyboardButton(f"🎰 سلوت الفواكه ({GAME_COST:,} ل.س)")
    btn_back = KeyboardButton("🔙 رجوع للقائمة")
    keyboard.add(btn_wheel, btn_dice, btn_slots)
    keyboard.add(btn_back)
    return keyboard

def get_admin_keyboard():
    keyboard = InlineKeyboardMarkup(row_width=2)
    btn_barcode = InlineKeyboardButton("📸 تعيين باركود شحن", callback_data="set_barcode")
    btn_stats = InlineKeyboardButton("📊 الإحصائيات", callback_data="stats")
    btn_users_ids = InlineKeyboardButton("🆔 قائمة IDs", callback_data="users_ids")
    btn_backup = InlineKeyboardButton("💾 نسخ احتياطي", callback_data="backup")
    btn_restore = InlineKeyboardButton("📂 استعادة نسخة", callback_data="restore_info")
    btn_raffle_draw = InlineKeyboardButton("🎰 إجراء السحب", callback_data="raffle_draw")
    btn_send_message = InlineKeyboardButton("📨 إرسال رسالة للجميع", callback_data="send_auto_message")
    btn_edit_message = InlineKeyboardButton("✏️ تعديل الرسالة", callback_data="edit_auto_message")
    btn_set_rate = InlineKeyboardButton("📊 تعيين نسبة الفوز", callback_data="set_global_rate")
    btn_show_rate = InlineKeyboardButton("📋 عرض نسبة الفوز", callback_data="show_global_rate")
    btn_all_balances = InlineKeyboardButton("💰 معرفة رصيد جميع المستخدمين", callback_data="all_users_balances")
    btn_reset_user = InlineKeyboardButton("🔄 تصفير رصيد مستخدم", callback_data="reset_single_balance")
    btn_upload_winning = InlineKeyboardButton("🏆 تحميل أكواد رابحة", callback_data="upload_winning_codes")
    btn_upload_losing = InlineKeyboardButton("💔 تحميل أكواد خاسرة", callback_data="upload_losing_codes")
    btn_clear_codes = InlineKeyboardButton("🗑️ مسح جميع الأكواد", callback_data="clear_all_codes")
    btn_codes_stats = InlineKeyboardButton("📊 إحصائيات الأكواد", callback_data="codes_stats")
    btn_send_to_id = InlineKeyboardButton("📨 إرسال رسالة لـ ID", callback_data="send_to_id")
    btn_get_balance = InlineKeyboardButton("💰 معرفة رصيد مستخدم", callback_data="get_balance_user")
    btn_sync_website = InlineKeyboardButton("🌐 مزامنة مع الموقع", callback_data="sync_website")
    btn_website_stats = InlineKeyboardButton("📊 إحصائيات الموقع", callback_data="website_stats")
    btn_pending_ichancy = InlineKeyboardButton("📋 طلبات شحن Ichancy", callback_data="pending_ichancy_orders")
    
    keyboard.add(btn_barcode)
    keyboard.add(btn_stats)
    keyboard.add(btn_users_ids)
    keyboard.add(btn_backup, btn_restore)
    keyboard.add(btn_raffle_draw)
    keyboard.add(btn_send_message, btn_edit_message)
    keyboard.add(btn_set_rate, btn_show_rate)
    keyboard.add(btn_all_balances)
    keyboard.add(btn_reset_user)
    keyboard.add(btn_upload_winning, btn_upload_losing)
    keyboard.add(btn_clear_codes, btn_codes_stats)
    keyboard.add(btn_send_to_id)
    keyboard.add(btn_get_balance)
    keyboard.add(btn_sync_website, btn_website_stats)
    keyboard.add(btn_pending_ichancy)
    return keyboard

# ================== نظام شحن Ichancy الجديد ==================

@bot.message_handler(func=lambda message: message.text == "💎 شحن Ichancy 💎")
@require_subscription
def ichancy_charge_start(message):
    uid = message.from_user.id
    if BARCODE_FILE_ID is None:
        bot.reply_to(message, "❌ خدمة شحن Ichancy غير متاحة حالياً. يرجى المحاولة لاحقاً.")
        return
    keyboard = InlineKeyboardMarkup(row_width=2)
    amounts = [1000, 5000, 10000, 25000, 50000, 100000, 200000, 500000]
    for amount in amounts:
        keyboard.add(InlineKeyboardButton(f"{amount:,} ل.س", callback_data=f"ichancy_charge_amount_{amount}"))
    keyboard.add(InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main"))
    msg = f"""
💎 <b>شحن رصيد Ichancy - شحن رصيد الموقع</b>
━━━━━━━━━━━━━━━━

📝 <b>اختر المبلغ الذي تريد شحنه:</b>

💰 الحد الأدنى: 1,000 ل.س
💰 الحد الأقصى: 500,000 ل.س

📌 <b>تنبيه:</b>
• سيتم خصم المبلغ من رصيد البوت بعد موافقة المدير
• سيتم إضافة المبلغ لرصيد الموقع فور الموافقة
• ستظهر صورة الدفع بعد اختيار المبلغ
    """
    bot.reply_to(message, msg, reply_markup=keyboard, parse_mode="HTML")

@bot.callback_query_handler(func=lambda call: call.data.startswith("ichancy_charge_amount_"))
def ichancy_charge_amount_callback(call):
    uid = call.from_user.id
    amount = int(call.data.split("_")[3])
    if get_balance(uid) < amount:
        bot.answer_callback_query(call.id, f"❌ رصيدك غير كافٍ!\n💰 رصيدك: {get_balance(uid):,} ل.س\n💰 المبلغ المطلوب: {amount:,} ل.س", show_alert=True)
        return
    charge_id = f"ICH_{uid}_{int(time.time())}_{secrets.token_hex(4)}"
    pending_ichancy_charges[charge_id] = {
        'uid': uid,
        'user_name': call.from_user.first_name,
        'user_username': call.from_user.username,
        'amount': amount,
        'status': 'pending',
        'created_at': datetime.now().isoformat(),
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    save_data()
    bot.send_photo(
        uid,
        BARCODE_FILE_ID,
        caption=f"""
💎 <b>طلب شحن رصيد Ichancy</b>
━━━━━━━━━━━━━━━━
💰 <b>المبلغ المطلوب شحنه:</b> {amount:,} ل.س
🆔 <b>رقم الطلب:</b> <code>{charge_id}</code>

━━━━━━━━━━━━━━━━
📝 <b>تعليمات الدفع:</b>
1️⃣ قم بتحويل المبلغ إلى الرقم الموضح في الصورة
2️⃣ بعد التحويل، اضغط على "📞 إبلاغ المدير"
3️⃣ أرسل رقم التحويل والمبلغ
4️⃣ سيتم إضافة الرصيد لموقع Ichancy بعد موافقة المدير

⚠️ <b>ملاحظة:</b> لن يتم خصم المبلغ من رصيد البوت إلا بعد موافقة المدير
        """,
        parse_mode="HTML"
    )
    admin_keyboard = InlineKeyboardMarkup(row_width=2)
    admin_keyboard.add(
        InlineKeyboardButton("✅ قبول الشحن", callback_data=f"approve_ichancy_{charge_id}_{amount}"),
        InlineKeyboardButton("❌ رفض الشحن", callback_data=f"reject_ichancy_{charge_id}_{amount}")
    )
    admin_msg = f"""
🔔 <b>طلب شحن Ichancy جديد!</b>
━━━━━━━━━━━━━━━━
👤 <b>المستخدم:</b> {call.from_user.first_name}
🆔 <b>ID:</b> <code>{uid}</code>
📱 <b>اليوزر:</b> @{call.from_user.username or 'لا يوجد'}
💰 <b>المبلغ:</b> {amount:,} ل.س
🆔 <b>رقم الطلب:</b> <code>{charge_id}</code>
⏰ <b>الوقت:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
━━━━━━━━━━━━━━━━
💰 <b>رصيد المستخدم حالياً:</b> {get_balance(uid):,} ل.س
📌 <a href="tg://user?id={uid}">اضغط للرد عليه</a>
    """
    bot.send_message(ADMIN_ID, admin_msg, reply_markup=admin_keyboard, parse_mode="HTML")
    bot.answer_callback_query(call.id, f"✅ تم إرسال طلب شحن {amount:,} ل.س\n📌 سيتم إشعارك بعد موافقة المدير", show_alert=True)

@bot.callback_query_handler(func=lambda call: call.data.startswith("approve_ichancy_"))
def approve_ichancy_charge(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    parts = call.data.split("_")
    charge_id = f"{parts[2]}_{parts[3]}_{parts[4]}_{parts[5]}"
    amount = int(parts[6])
    if charge_id not in pending_ichancy_charges:
        bot.answer_callback_query(call.id, "❌ الطلب غير موجود!", show_alert=True)
        return
    charge_data = pending_ichancy_charges[charge_id]
    uid = charge_data['uid']
    if get_balance(uid) < amount:
        bot.edit_message_text(
            f"❌ <b>فشل قبول طلب الشحن</b>\n━━━━━━━━━━━━━━━━\n👤 المستخدم: {charge_data['user_name']}\n💰 المبلغ: {amount:,} ل.س\n❌ السبب: رصيد المستخدم غير كافٍ!\n💰 رصيده الحالي: {get_balance(uid):,} ل.س",
            call.message.chat.id,
            call.message.message_id,
            parse_mode="HTML"
        )
        try:
            bot.send_message(uid, f"❌ <b>تم رفض طلب شحن Ichancy الخاص بك!</b>\n━━━━━━━━━━━━━━━━\n💰 المبلغ: {amount:,} ل.س\n❌ السبب: رصيدك غير كافٍ!\n💰 رصيدك الحالي: {get_balance(uid):,} ل.س\n\nيمكنك إعادة المحاولة بعد شحن رصيد البوت.", parse_mode="HTML")
        except:
            pass
        del pending_ichancy_charges[charge_id]
        save_data()
        bot.answer_callback_query(call.id, "❌ فشل القبول - رصيد غير كافٍ", show_alert=True)
        return
    if sub_balance(uid, amount):
        # إرسال الرصيد إلى الموقع عبر API
        api_success = add_website_balance_via_api(uid, amount)
        if api_success:
            add_website_balance(uid, amount)
            pending_ichancy_charges[charge_id]['status'] = 'approved'
            pending_ichancy_charges[charge_id]['approved_at'] = datetime.now().isoformat()
            save_data()
            bot.edit_message_text(
                f"✅ <b>تم قبول طلب الشحن بنجاح!</b>\n━━━━━━━━━━━━━━━━\n👤 المستخدم: {charge_data['user_name']}\n💰 المبلغ: {amount:,} ل.س\n✅ تم خصم {amount:,} ل.س من رصيد البوت\n✅ تم إضافة {amount:,} ل.س إلى رصيد الموقع",
                call.message.chat.id,
                call.message.message_id,
                parse_mode="HTML"
            )
            try:
                bot.send_message(uid, f"✅ <b>تم قبول طلب شحن Ichancy الخاص بك!</b>\n━━━━━━━━━━━━━━━━\n💰 <b>المبلغ المشحون:</b> {amount:,} ل.س\n━━━━━━━━━━━━━━━━\n📌 <b>تم خصم {amount:,} ل.س من رصيد البوت</b>\n📌 <b>تم إضافة {amount:,} ل.س إلى رصيد الموقع</b>\n\n🌐 يمكنك الآن اللعب في موقع Ichancy:\n{WEBSITE_URL}\n\n💡 <b>رصيد البوت الحالي:</b> {get_balance(uid):,} ل.س\n💡 <b>رصيد الموقع الحالي:</b> {get_website_balance(uid):,} ل.س", parse_mode="HTML")
            except:
                pass
            add_history(uid, f"✅ شحن Ichancy: {amount:,} ل.س (تمت الموافقة)")
            bot.answer_callback_query(call.id, f"✅ تم قبول شحن {amount:,} ل.س", show_alert=True)
        else:
            add_balance(uid, amount)
            bot.edit_message_text(
                f"❌ <b>فشل الاتصال بالموقع!</b>\n━━━━━━━━━━━━━━━━\n👤 المستخدم: {charge_data['user_name']}\n💰 المبلغ: {amount:,} ل.س\n❌ السبب: فشل الاتصال بـ API الموقع\n✅ تم استرداد المبلغ لرصيد البوت",
                call.message.chat.id,
                call.message.message_id,
                parse_mode="HTML"
            )
            try:
                bot.send_message(uid, f"❌ <b>عذراً، حدث خطأ في طلب الشحن!</b>\n━━━━━━━━━━━━━━━━\n💰 المبلغ: {amount:,} ل.س\n❌ السبب: فشل الاتصال بموقع Ichancy\n\n✅ <b>تم استرداد {amount:,} ل.س إلى رصيد البوت</b>\n💰 <b>رصيد البوت الحالي:</b> {get_balance(uid):,} ل.س\n\nيرجى المحاولة لاحقاً.", parse_mode="HTML")
            except:
                pass
            bot.answer_callback_query(call.id, "❌ فشل الاتصال بالموقع", show_alert=True)
    else:
        bot.edit_message_text(
            f"❌ <b>فشل خصم الرصيد!</b>\n━━━━━━━━━━━━━━━━\n👤 المستخدم: {charge_data['user_name']}\n💰 المبلغ: {amount:,} ل.س\n❌ السبب: فشل خصم الرصيد",
            call.message.chat.id,
            call.message.message_id,
            parse_mode="HTML"
        )
        bot.answer_callback_query(call.id, "❌ فشل خصم الرصيد", show_alert=True)
    if charge_id in pending_ichancy_charges:
        del pending_ichancy_charges[charge_id]
        save_data()

@bot.callback_query_handler(func=lambda call: call.data.startswith("reject_ichancy_"))
def reject_ichancy_charge(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    parts = call.data.split("_")
    charge_id = f"{parts[2]}_{parts[3]}_{parts[4]}_{parts[5]}"
    amount = int(parts[6])
    if charge_id not in pending_ichancy_charges:
        bot.answer_callback_query(call.id, "❌ الطلب غير موجود!", show_alert=True)
        return
    charge_data = pending_ichancy_charges[charge_id]
    uid = charge_data['uid']
    pending_ichancy_charges[charge_id]['status'] = 'rejected'
    pending_ichancy_charges[charge_id]['rejected_at'] = datetime.now().isoformat()
    save_data()
    bot.edit_message_text(
        f"❌ <b>تم رفض طلب الشحن</b>\n━━━━━━━━━━━━━━━━\n👤 المستخدم: {charge_data['user_name']}\n💰 المبلغ: {amount:,} ل.س\n❌ الحالة: مرفوض",
        call.message.chat.id,
        call.message.message_id,
        parse_mode="HTML"
    )
    try:
        bot.send_message(uid, f"❌ <b>تم رفض طلب شحن Ichancy الخاص بك!</b>\n━━━━━━━━━━━━━━━━\n💰 المبلغ: {amount:,} ل.س\n\nللأسف، لم يتم قبول طلب الشحن. يرجى التواصل مع المدير للمزيد من المعلومات.\n\n📞 للتواصل: اضغط على \"📞 إبلاغ المدير\"", parse_mode="HTML")
    except:
        pass
    add_history(uid, f"❌ شحن Ichancy: {amount:,} ل.س (مرفوض)")
    bot.answer_callback_query(call.id, f"❌ تم رفض شحن {amount:,} ل.س", show_alert=True)
    del pending_ichancy_charges[charge_id]
    save_data()

@bot.callback_query_handler(func=lambda call: call.data == "pending_ichancy_orders")
def pending_ichancy_orders_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    if not pending_ichancy_charges:
        bot.send_message(call.message.chat.id, "📭 لا توجد طلبات شحن Ichancy معلقة حالياً.")
        bot.answer_callback_query(call.id)
        return
    pending_list = []
    for charge_id, charge_data in pending_ichancy_charges.items():
        if charge_data['status'] == 'pending':
            pending_list.append(f"🆔 {charge_id}\n👤 {charge_data['user_name']}\n💰 {charge_data['amount']:,} ل.س\n⏰ {charge_data['timestamp']}\n━━━━━━━━━━━━━━━━")
    if not pending_list:
        bot.send_message(call.message.chat.id, "📭 لا توجد طلبات شحن Ichancy معلقة حالياً.")
    else:
        msg = f"📋 <b>طلبات شحن Ichancy المعلقة ({len(pending_list)})</b>\n━━━━━━━━━━━━━━━━\n\n" + "\n".join(pending_list)
        if len(msg) > 4000:
            msg = msg[:4000] + "\n..."
        bot.send_message(call.message.chat.id, msg, parse_mode="HTML")
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data == "set_barcode")
def set_barcode_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, "📸 أرسل صورة باركود الشحن (سيتم استخدامها لشحن Ichancy وشحن البوت العادي):")
    bot.register_next_step_handler(msg, save_barcode_admin)

def save_barcode_admin(message):
    global BARCODE_FILE_ID
    if not message.photo:
        bot.reply_to(message, "❌ يرجى إرسال صورة.")
        return
    BARCODE_FILE_ID = message.photo[-1].file_id
    save_data()
    bot.reply_to(message, "✅ تم حفظ باركود الشحن بنجاح! سيتم استخدامه لجميع عمليات الشحن.")

# ================== معالج Web App Data ==================

@bot.message_handler(content_types=['web_app_data'])
def handle_web_app_data(message):
    user_id = message.from_user.id
    try:
        data = json.loads(message.web_app_data.data)
        action = data.get('action')
        callback_id = data.get('callbackId', str(time.time()))
        if action == 'get_stats':
            response = {
                'status': 'success',
                'callbackId': callback_id,
                'balance': get_website_balance(user_id),
                'totalWinnings': 0,
                'level': get_level(user_id),
                'xp': get_xp(user_id),
                'vip': is_vip(user_id),
                'winRate': get_global_win_rate()
            }
            bot.answer_web_app_query(message.web_app_data.query_id, json.dumps(response))
        elif action == 'deduct_bet':
            amount = data.get('amount', 0)
            if amount <= 0:
                response = {'status': 'error', 'message': 'مبلغ غير صالح', 'callbackId': callback_id}
            elif sub_website_balance(user_id, amount):
                response = {'status': 'success', 'new_balance': get_website_balance(user_id), 'callbackId': callback_id}
            else:
                response = {'status': 'error', 'message': 'رصيد غير كافٍ', 'new_balance': get_website_balance(user_id), 'callbackId': callback_id}
            bot.answer_web_app_query(message.web_app_data.query_id, json.dumps(response))
        elif action == 'add_winnings':
            prize = data.get('prize', 0)
            if prize > 0:
                add_website_balance(user_id, prize)
                response = {'status': 'success', 'new_balance': get_website_balance(user_id), 'prize': prize, 'callbackId': callback_id}
            else:
                response = {'status': 'success', 'new_balance': get_website_balance(user_id), 'callbackId': callback_id}
            bot.answer_web_app_query(message.web_app_data.query_id, json.dumps(response))
        elif action == 'withdraw':
            amount = data.get('amount', 0)
            if amount < 1000:
                response = {'status': 'error', 'message': 'الحد الأدنى للسحب 1000 ل.س', 'callbackId': callback_id}
            elif sub_website_balance(user_id, amount):
                add_balance(user_id, amount)
                response = {'status': 'success', 'amount': amount, 'new_balance': get_website_balance(user_id), 'callbackId': callback_id}
                bot.send_message(user_id, f"✅ تم سحب {amount:,} ل.س من الموقع وإضافتها إلى رصيد البوت")
            else:
                response = {'status': 'error', 'message': f'رصيدك غير كافٍ!', 'current_balance': get_website_balance(user_id), 'callbackId': callback_id}
            bot.answer_web_app_query(message.web_app_data.query_id, json.dumps(response))
        elif action == 'set_winrate':
            if is_admin(user_id):
                new_rate = data.get('winrate', 0)
                if 0 <= new_rate <= 100:
                    set_global_win_rate(new_rate)
                    response = {'status': 'success', 'winrate': new_rate, 'callbackId': callback_id}
                else:
                    response = {'status': 'error', 'message': 'النسبة يجب أن تكون بين 0 و 100', 'callbackId': callback_id}
            else:
                response = {'status': 'error', 'message': 'غير مصرح', 'callbackId': callback_id}
            bot.answer_web_app_query(message.web_app_data.query_id, json.dumps(response))
        else:
            response = {'status': 'error', 'message': f'إجراء غير معروف: {action}', 'callbackId': callback_id}
            bot.answer_web_app_query(message.web_app_data.query_id, json.dumps(response))
    except Exception as e:
        print(f"❌ خطأ في معالج web_app_data: {e}")
        response = {'status': 'error', 'message': str(e)}
        try:
            bot.answer_web_app_query(message.web_app_data.query_id, json.dumps(response))
        except:
            pass

# ================== الأوامر الرئيسية ==================

@bot.message_handler(commands=['start'])
def start(message):
    uid = message.from_user.id
    if not check_subscription(uid) and not is_admin(uid):
        keyboard = InlineKeyboardMarkup()
        keyboard.add(InlineKeyboardButton("📢 اشترك في القناة", url=REQUIRED_CHANNEL))
        keyboard.add(InlineKeyboardButton("🔄 تحقق من الاشتراك", callback_data="check_subscription"))
        bot.reply_to(
            message,
            f"🔒 <b>عذراً، لا يمكنك استخدام البوت!</b>\n\n"
            f"📢 يجب عليك الاشتراك في قناتنا أولاً:\n"
            f"🔗 {REQUIRED_CHANNEL}\n\n"
            f"✅ بعد الاشتراك، اضغط على زر التحقق.",
            reply_markup=keyboard,
            parse_mode="HTML"
        )
        return
    uid_str = str(uid)
    is_new_user = False
    if uid_str not in balances:
        balances[uid_str] = 0
        xp[uid_str] = 0
        levels[uid_str] = 1
        history[uid_str] = []
        first_charge_done[uid_str] = False
        welcome_gift_received[uid_str] = False
        save_data()
        is_new_user = True
        add_history(uid, "🚀 بدأ استخدام البوت")
    referral_msg = ""
    args = message.text.split()
    if len(args) > 1:
        ref_code = args[1].upper()
        inviter_uid = get_uid_by_referral_code(ref_code)
        if inviter_uid and inviter_uid != uid:
            if add_referral(inviter_uid, uid):
                add_history(inviter_uid, f"👤 قام بدعوة مستخدم جديد ({uid})")
                referral_msg = f"\n🎉 <b>تم تسجيلك عن طريق دعوة!</b>"
                try:
                    bot.send_message(inviter_uid, f"🎉 <b>تهانينا!</b>\n👤 قام شخص جديد بالانضمام باستخدام رمز الدعوة الخاص بك!\n📊 عدد المدعوين الآن: {get_referral_count(inviter_uid)}")
                    rewarded, status = check_and_give_referral_reward(inviter_uid)
                    if rewarded:
                        bot.send_message(inviter_uid, f"🎁 <b>مبروك! لقد حصلت على مكافأة الدعوة!</b>\n💰 +{REFERRAL_REWARD_BALANCE:,} ل.س\n✨ +{REFERRAL_REWARD_XP} XP\n🎟️ + دخول في سحب {RAFFLE_PRIZE:,} ل.س")
                except:
                    pass
    gift_msg = ""
    if is_new_user:
        if give_welcome_gift(uid):
            gift_msg = f"\n🎁 <b>هدية الترحيب: +{WELCOME_GIFT:,} ل.س</b> 🎁"
    welcome_msg = f"""
✨ <b>مرحباً بك {message.from_user.first_name}!</b> ✨

🎮 <b>البوت الاحترافي Ichancy</b>
━━━━━━━━━━━━━━━━
💰 <b>رصيد البوت:</b> {get_balance(uid):,} ل.س
💰 <b>رصيد الموقع:</b> {get_website_balance(uid):,} ل.س
⭐ <b>مستواك:</b> {get_level(uid)}
✨ <b>نقاط XP:</b> {get_xp(uid)}
{gift_msg}
{referral_msg}
━━━━━━━━━━━━━━━━
🎮 <b>طريقة اللعب:</b>
• اضغط على زر "🎡 افتح عجلة الحظ 🎡" للعب مباشرة في الموقع
• استخدم "💎 شحن Ichancy" لشحن رصيد الموقع (بعد موافقة المدير)
• استخدم الألعاب داخل البوت للربح من رصيد البوت

🔥 استمتع واربح مع Ichancy!
    """
    bot.reply_to(message, welcome_msg, reply_markup=get_main_keyboard(uid))

@bot.callback_query_handler(func=lambda call: call.data == "check_subscription")
def check_subscription_callback(call):
    uid = call.from_user.id
    if check_subscription(uid):
        bot.edit_message_text(
            f"✅ <b>تم التحقق بنجاح!</b>\n\n🎉 مرحباً بك في البوت!",
            call.message.chat.id,
            call.message.message_id,
            parse_mode="HTML"
        )
        bot.answer_callback_query(call.id, "✅ تم التحقق!", show_alert=True)
    else:
        keyboard = InlineKeyboardMarkup()
        keyboard.add(InlineKeyboardButton("📢 اشترك في القناة", url=REQUIRED_CHANNEL))
        keyboard.add(InlineKeyboardButton("🔄 تحقق مرة أخرى", callback_data="check_subscription"))
        bot.answer_callback_query(call.id, "❌ لم تشترك بعد!", show_alert=True)
        bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=keyboard)

# ================== المساعدة ==================

@bot.message_handler(func=lambda message: message.text == "❓ المساعدة")
@require_subscription
def show_help(message):
    uid = message.from_user.id
    help_msg = f"""
❓ <b>المساعدة والدعم</b>
━━━━━━━━━━━━━━━━

🎮 <b>الألعاب داخل البوت:</b>
• ثمن اللعبة: {GAME_COST:,} ل.س (خصم 50% لـ VIP)
• أرباح تصل إلى 50,000 ل.س في اللعبة الواحدة

🌐 <b>الموقع الإلكتروني (عجلة الحظ):</b>
• اضغط على زر "🎡 افتح عجلة الحظ 🎡"
• رصيد الموقع منفصل عن رصيد البوت
• لشحن رصيد الموقع: استخدم "💎 شحن Ichancy"

━━━━━━━━━━━━━━━━
👑 <b>نظام VIP:</b>
• اشتراك شهري: {VIP_COST:,} ل.س
• XP مضاعف + 5 تذاكر سحب + خصم 50%

━━━━━━━━━━━━━━━━
👥 <b>نظام الدعوة:</b>
• دعوة {REQUIRED_REFERRALS} أشخاص
• مكافأة: {REFERRAL_REWARD_BALANCE:,} ل.س + {REFERRAL_REWARD_XP} XP

━━━━━━━━━━━━━━━━
💰 <b>سحب الرصيد:</b>
• من البوت: الحد الأدنى {MINIMUM_WITHDRAWAL:,} ل.س
• من الموقع: عبر زر "سحب رصيد" في الموقع

💎 <b>شحن Ichancy:</b>
• يشحن رصيد الموقع بعد موافقة المدير
• لا يُخصم الرصيد إلا بعد الموافقة
    """
    bot.reply_to(message, help_msg, reply_markup=get_main_keyboard(uid), parse_mode="HTML")

# ================== شحن الرصيد العادي (للبوت) ==================

@bot.message_handler(func=lambda message: message.text == "💳 شحن الرصيد 💳")
@require_subscription
def charge_start(message):
    uid = message.from_user.id
    if BARCODE_FILE_ID is None:
        bot.reply_to(message, "❌ خدمة الشحن غير متاحة حالياً. يرجى المحاولة لاحقاً.")
        return
    keyboard = InlineKeyboardMarkup(row_width=2)
    amounts = [1000, 5000, 10000, 25000, 50000, 100000]
    for amount in amounts:
        keyboard.add(InlineKeyboardButton(f"{amount:,} ل.س", callback_data=f"normal_charge_{amount}"))
    keyboard.add(InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main"))
    msg = f"""
💳 <b>شحن رصيد البوت</b>

اختر المبلغ الذي تريد شحنه:

💰 الحد الأدنى: 1,000 ل.س
💰 الحد الأقصى: 100,000 ل.س
🎁 أول شحن: 50 XP + 5 تذاكر سحب!
    """
    bot.reply_to(message, msg, reply_markup=keyboard, parse_mode="HTML")

@bot.callback_query_handler(func=lambda call: call.data.startswith("normal_charge_"))
def normal_charge_callback(call):
    uid = call.from_user.id
    amount = int(call.data.split("_")[2])
    charge_id = f"NCH_{uid}_{int(time.time())}"
    
    bot.send_photo(
        call.message.chat.id,
        BARCODE_FILE_ID,
        caption=f"""
💳 <b>طلب شحن رصيد البوت</b>
━━━━━━━━━━━━━━━━
💰 المبلغ: {amount:,} ل.س
🆔 رقم الطلب: {charge_id}

📝 <b>تعليمات الدفع:</b>
1️⃣ ادفع المبلغ عبر الصورة أعلاه
2️⃣ اضغط "📞 إبلاغ المدير"
3️⃣ أرسل رقمك والمبلغ

🎁 <b>أول شحن: 50 XP + 5 تذاكر سحب!</b>
        """,
        parse_mode="HTML"
    )
    admin_keyboard = InlineKeyboardMarkup(row_width=2)
    admin_keyboard.add(
        InlineKeyboardButton("✅ موافقة", callback_data=f"approve_normal_charge_{uid}_{amount}"),
        InlineKeyboardButton("❌ رفض", callback_data=f"reject_normal_charge_{uid}_{amount}")
    )
    admin_msg = f"""
🔔 <b>طلب شحن رصيد بوت جديد!</b>
━━━━━━━━━━━━━━━━
👤 المستخدم: {uid}
👤 الاسم: {call.from_user.first_name}
📱 اليوزر: @{call.from_user.username or 'لا يوجد'}
💰 المبلغ: {amount:,} ل.س
🆔 رقم الطلب: {charge_id}
⏰ الوقت: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
━━━━━━━━━━━━━━━━
📌 <a href="tg://user?id={uid}">اضغط للرد عليه</a>
    """
    bot.send_message(ADMIN_ID, admin_msg, reply_markup=admin_keyboard, parse_mode="HTML")
    bot.answer_callback_query(call.id, "✅ تم إرسال تعليمات الدفع", show_alert=True)

@bot.callback_query_handler(func=lambda call: call.data.startswith("approve_normal_charge_"))
def approve_normal_charge(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    parts = call.data.split("_")
    uid = int(parts[3])
    amount = int(parts[4])
    add_balance(uid, amount)
    try:
        bot.send_message(uid, f"✅ <b>تم قبول طلب الشحن!</b>\n━━━━━━━━━━━━━━━━\n💰 المبلغ: {amount:,} ل.س\n💳 رصيد البوت الحالي: {get_balance(uid):,} ل.س\n\nشكراً لثقتك بنا! 🎉", parse_mode="HTML")
    except:
        pass
    add_history(uid, f"✅ تم قبول طلب الشحن {amount:,} ل.س")
    bot.edit_message_text(
        f"✅ <b>تمت الموافقة على الشحن</b>\n━━━━━━━━━━━━━━━━\n👤 المستخدم: {uid}\n💰 المبلغ: {amount:,} ل.س\n✅ الحالة: تم الشحن بنجاح",
        call.message.chat.id,
        call.message.message_id,
        parse_mode="HTML"
    )
    bot.answer_callback_query(call.id, f"✅ تم شحن {amount:,} ل.س للمستخدم {uid}", show_alert=True)

@bot.callback_query_handler(func=lambda call: call.data.startswith("reject_normal_charge_"))
def reject_normal_charge(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    parts = call.data.split("_")
    uid = int(parts[3])
    amount = int(parts[4])
    try:
        bot.send_message(uid, f"❌ <b>تم رفض طلب الشحن!</b>\n━━━━━━━━━━━━━━━━\n💰 المبلغ: {amount:,} ل.س\n\nللأسف، لم يتم قبول طلبك. يرجى التأكد من:\n• صحة رقم الهاتف\n• إرسال المبلغ الصحيح\n\n📞 للتواصل مع الدعم: اضغط \"📞 إبلاغ المدير\"", parse_mode="HTML")
    except:
        pass
    add_history(uid, f"❌ تم رفض طلب الشحن {amount:,} ل.س")
    bot.edit_message_text(
        f"❌ <b>تم رفض الشحن</b>\n━━━━━━━━━━━━━━━━\n👤 المستخدم: {uid}\n💰 المبلغ: {amount:,} ل.س\n❌ الحالة: مرفوض",
        call.message.chat.id,
        call.message.message_id,
        parse_mode="HTML"
    )
    bot.answer_callback_query(call.id, f"❌ تم رفض شحن {amount:,} ل.س للمستخدم {uid}", show_alert=True)

@bot.callback_query_handler(func=lambda call: call.data == "back_to_main")
def back_to_main_callback(call):
    uid = call.from_user.id
    bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=None)
    bot.send_message(call.message.chat.id, "🔙 تم العودة", reply_markup=get_main_keyboard(uid))
    bot.answer_callback_query(call.id)

# ================== نظام الدعوة ==================

@bot.message_handler(func=lambda message: message.text == "👥 نظام الدعوة 👥")
@require_subscription
def show_referral_system(message):
    uid = message.from_user.id
    code = get_referral_code(uid)
    count = get_referral_count(uid)
    bot_username = bot.get_me().username
    bot_link = f"https://t.me/{bot_username}?start={code}"
    remaining = max(0, REQUIRED_REFERRALS - count)
    progress = min(count, REQUIRED_REFERRALS)
    progress_bar = "█" * progress + "░" * (REQUIRED_REFERRALS - progress)
    claimed = referral_rewards_claimed.get(str(uid), False)
    reward_status = "✅ تم الاستلام" if claimed else "⏳ في الانتظار"
    raffle_tickets = get_raffle_entries_count(uid)
    msg = f"""
👥 <b>نظام الدعوة والأصدقاء</b>
━━━━━━━━━━━━━━━━

📋 <b>رمز الدعوة الخاص بك:</b>
<code>{code}</code>

🔗 <b>رابط الدعوة:</b>
<code>{bot_link}</code>

━━━━━━━━━━━━━━━━
📊 <b>إحصائياتك:</b>
👤 المدعوين: {count} / {REQUIRED_REFERRALS}
[{progress_bar}]

🎁 <b>المكافأة:</b>
💰 +{REFERRAL_REWARD_BALANCE:,} ل.س
✨ +{REFERRAL_REWARD_XP} XP
🎟️ دخول سحب {RAFFLE_PRIZE:,} ل.س

📌 <b>حالة المكافأة:</b> {reward_status}
🎟️ <b>بطاقات السحب:</b> {raffle_tickets}
    """
    keyboard = InlineKeyboardMarkup(row_width=1)
    btn_copy = InlineKeyboardButton("📋 نسخ الرابط", callback_data=f"copy_link_{code}")
    btn_my_referrals = InlineKeyboardButton(f"👥 المدعوين ({count})", callback_data="my_referrals")
    btn_raffle = InlineKeyboardButton("🎟️ السحب الكبير", callback_data="raffle_info")
    btn_how_to = InlineKeyboardButton("❓ كيف يعمل؟", callback_data="how_referral_works")
    keyboard.add(btn_copy, btn_my_referrals, btn_raffle, btn_how_to)
    bot.reply_to(message, msg, reply_markup=keyboard, parse_mode="HTML")

@bot.callback_query_handler(func=lambda call: call.data.startswith("copy_link_"))
def copy_link_callback(call):
    code = call.data.split("_")[2]
    bot_username = bot.get_me().username
    bot_link = f"https://t.me/{bot_username}?start={code}"
    bot.send_message(call.message.chat.id, f"🔗 <b>رابط دعوتك:</b>\n<code>{bot_link}</code>\n\n📋 اضغط مع الاستمرار على الرابط ثم اختر نسخ", parse_mode="HTML")
    bot.answer_callback_query(call.id, "✅ تم إرسال الرابط", show_alert=True)

@bot.callback_query_handler(func=lambda call: call.data == "my_referrals")
def show_my_referrals(call):
    uid = call.from_user.id
    refs = get_referral_list(uid)
    count = len(refs)
    if count == 0:
        msg = "📭 لم تقم بدعوة أي شخص بعد.\n💡 شارك رابط الدعوة مع أصدقائك!"
    else:
        msg = f"👥 <b>قائمة المدعوين ({count})</b>\n━━━━━━━━━━━━━━━━\n"
        for i, ref_id in enumerate(refs[-20:], 1):
            msg += f"{i}. <code>{ref_id}</code>\n"
        if count > 20:
            msg += f"\n... و {count - 20} آخرين"
    bot.send_message(call.message.chat.id, msg, parse_mode="HTML")
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data == "claim_referral_reward")
def claim_referral_reward_callback(call):
    uid = call.from_user.id
    count = get_referral_count(uid)
    if referral_rewards_claimed.get(str(uid), False):
        bot.answer_callback_query(call.id, "⚠️ لقد استلمت المكافأة مسبقاً!", show_alert=True)
        return
    if count < REQUIRED_REFERRALS:
        remaining = REQUIRED_REFERRALS - count
        bot.answer_callback_query(call.id, f"⚠️ تحتاج إلى {remaining} دعوات إضافية!", show_alert=True)
        return
    rewarded, status = check_and_give_referral_reward(uid)
    if rewarded:
        msg = f"""
🎉 <b>تهانينا! تم استلام المكافأة!</b>
━━━━━━━━━━━━━━━━
💰 +{REFERRAL_REWARD_BALANCE:,} ل.س
✨ +{REFERRAL_REWARD_XP} XP
🎟️ + دخول في سحب {RAFFLE_PRIZE:,} ل.س

💰 رصيدك الحالي: {get_balance(uid):,} ل.س
⭐ مستواك: {get_level(uid)}
🎟️ بطاقات السحب: {get_raffle_entries_count(uid)}
        """
        bot.send_message(call.message.chat.id, msg, parse_mode="HTML")
        bot.answer_callback_query(call.id, "✅ تم استلام المكافأة بنجاح!", show_alert=True)
    else:
        bot.answer_callback_query(call.id, "❌ حدث خطأ، حاول مرة أخرى", show_alert=True)

@bot.callback_query_handler(func=lambda call: call.data == "raffle_info")
def show_raffle_info(call):
    uid = call.from_user.id
    tickets = get_raffle_entries_count(uid)
    total_participants = len(raffle_participants)
    total_entries = sum(raffle_entries.values())
    msg = f"""
🎰 <b>السحب الكبير</b>
━━━━━━━━━━━━━━━━
💰 <b>قيمة الجائزة:</b> {RAFFLE_PRIZE:,} ل.س

📊 <b>إحصائيات السحب:</b>
👥 عدد المشاركين: {total_participants}
🎟️ إجمالي البطاقات: {total_entries}
🎟️ <b>بطاقاتك:</b> {tickets}

━━━━━━━━━━━━━━━━
📌 <b>كيف تدخل السحب؟</b>
• أكمل دعوة {REQUIRED_REFERRALS} أشخاص
• اشترك في VIP لتحصل على 5 تذاكر فورية
• أول شحن يمنحك 5 تذاكر إضافية

🍀 كلما زادت بطاقاتك، زادت فرصتك!
    """
    keyboard = InlineKeyboardMarkup()
    keyboard.add(InlineKeyboardButton("🔙 رجوع", callback_data="back_to_referral"))
    bot.send_message(call.message.chat.id, msg, reply_markup=keyboard, parse_mode="HTML")
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data == "how_referral_works")
def how_referral_works(call):
    msg = f"""
❓ <b>كيف يعمل نظام الدعوة؟</b>
━━━━━━━━━━━━━━━━

1️⃣ <b>احصل على رابط الدعوة</b>
   اضغط على "📋 نسخ الرابط" في قائمة الدعوة

2️⃣ <b>شارك الرابط</b>
   أرسل الرابط لأصدقائك على تيليجرام أو واتساب

3️⃣ <b>انضمام الأصدقاء</b>
   عندما ينضم صديق عبر رابطك، يتم تسجيله تلقائياً

4️⃣ <b>اكسب المكافأة</b>
   بعد {REQUIRED_REFERRALS} دعوات ناجحة:
   💰 {REFERRAL_REWARD_BALANCE:,} ل.س
   ✨ {REFERRAL_REWARD_XP} XP
   🎟️ دخول سحب {RAFFLE_PRIZE:,} ل.س
    """
    keyboard = InlineKeyboardMarkup()
    keyboard.add(InlineKeyboardButton("🔙 رجوع", callback_data="back_to_referral"))
    bot.edit_message_text(msg, call.message.chat.id, call.message.message_id, reply_markup=keyboard, parse_mode="HTML")
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data == "back_to_referral")
def back_to_referral(call):
    uid = call.from_user.id
    code = get_referral_code(uid)
    count = get_referral_count(uid)
    bot_username = bot.get_me().username
    bot_link = f"https://t.me/{bot_username}?start={code}"
    remaining = max(0, REQUIRED_REFERRALS - count)
    progress = min(count, REQUIRED_REFERRALS)
    progress_bar = "█" * progress + "░" * (REQUIRED_REFERRALS - progress)
    claimed = referral_rewards_claimed.get(str(uid), False)
    reward_status = "✅ تم الاستلام" if claimed else "⏳ في الانتظار"
    raffle_tickets = get_raffle_entries_count(uid)
    msg = f"""
👥 <b>نظام الدعوة والأصدقاء</b>
━━━━━━━━━━━━━━━━

📋 <b>رمز الدعوة الخاص بك:</b>
<code>{code}</code>

🔗 <b>رابط الدعوة:</b>
<code>{bot_link}</code>

━━━━━━━━━━━━━━━━
📊 <b>إحصائياتك:</b>
👤 المدعوين: {count} / {REQUIRED_REFERRALS}
[{progress_bar}]

🎁 <b>المكافأة:</b>
💰 +{REFERRAL_REWARD_BALANCE:,} ل.س
✨ +{REFERRAL_REWARD_XP} XP
🎟️ دخول سحب {RAFFLE_PRIZE:,} ل.س

📌 <b>حالة المكافأة:</b> {reward_status}
🎟️ <b>بطاقات السحب:</b> {raffle_tickets}
    """
    keyboard = InlineKeyboardMarkup(row_width=1)
    btn_copy = InlineKeyboardButton("📋 نسخ الرابط", callback_data=f"copy_link_{code}")
    btn_my_referrals = InlineKeyboardButton(f"👥 المدعوين ({count})", callback_data="my_referrals")
    btn_raffle = InlineKeyboardButton("🎟️ السحب الكبير", callback_data="raffle_info")
    btn_how_to = InlineKeyboardButton("❓ كيف يعمل؟", callback_data="how_referral_works")
    keyboard.add(btn_copy, btn_my_referrals, btn_raffle, btn_how_to)
    bot.edit_message_text(msg, call.message.chat.id, call.message.message_id, reply_markup=keyboard, parse_mode="HTML")
    bot.answer_callback_query(call.id)

# ================== VIP ==================

@bot.message_handler(func=lambda message: message.text == "👑 VIP 👑")
@require_subscription
def vip_menu(message):
    uid = message.from_user.id
    if is_vip(uid):
        expiry = VIP_USERS[str(uid)]
        msg = f"""
👑 <b>حالة عضويتك VIP</b>
━━━━━━━━━━━━━━━━
✅ <b>أنت عضو VIP نشط!</b>
📅 تاريخ الانتهاء: {expiry}

🎁 <b>مزاياك الحالية:</b>
• ✨ XP مضاعف في جميع الألعاب
• 🎟️ أولوية في السحوبات
• 💰 خصم 50% على ثمن الألعاب
━━━━━━━━━━━━━━━━
        """
        bot.reply_to(message, msg, parse_mode="HTML")
        return
    msg = f"""
👑 <b>نظام VIP الحصري</b>
━━━━━━━━━━━━━━━━
🎁 <b>مزايا العضوية الذهبية:</b>
• ✨ <b>XP مضاعف</b> - تتطور أسرع بمرتين
• 🎟️ <b>5 تذاكر إضافية</b> للسحب الكبير فور الاشتراك
• 💰 خصم 50% على ثمن الألعاب
• ⭐ وسام VIP خاص

💰 <b>سعر الاشتراك الشهري:</b> {VIP_COST:,} ل.س
━━━━━━━━━━━━━━━━
هل تريد الاشتراك الآن?
    """
    keyboard = InlineKeyboardMarkup()
    keyboard.add(InlineKeyboardButton(f"✅ اشترك الآن - {VIP_COST:,} ل.س", callback_data="buy_vip"))
    keyboard.add(InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main"))
    bot.reply_to(message, msg, reply_markup=keyboard, parse_mode="HTML")

@bot.callback_query_handler(func=lambda call: call.data == "buy_vip")
def buy_vip_callback(call):
    uid = call.from_user.id
    uid_str = str(uid)
    if is_vip(uid):
        bot.answer_callback_query(call.id, "✅ أنت مشترك VIP بالفعل!", show_alert=True)
        return
    if get_balance(uid) < VIP_COST:
        bot.answer_callback_query(call.id, f"❌ رصيدك غير كافٍ. تحتاج {VIP_COST:,} ل.س", show_alert=True)
        return
    sub_balance(uid, VIP_COST)
    VIP_USERS[uid_str] = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
    save_data()
    for _ in range(5):
        add_raffle_entry(uid)
    bot.delete_message(call.message.chat.id, call.message.message_id)
    success_msg = f"""
🎉 <b>مبروك! أنت الآن عضو VIP لمدة 30 يوم!</b>
━━━━━━━━━━━━━━━━
✨ ستحصل على XP مضاعف في جميع الألعاب
🎫 تمت إضافة <b>5 تذاكر</b> إضافية لحسابك في السحب الكبير
💰 رصيدك المتبقي: {get_balance(uid):,} ل.س
━━━━━━━━━━━━━━━━
استمتع بمزاياك الحصرية! 👑
    """
    bot.send_message(call.message.chat.id, success_msg, parse_mode="HTML")
    add_history(uid, f"👑 اشترك في VIP لمدة 30 يوم")
    bot.answer_callback_query(call.id, "✅ تم الاشتراك بنجاح!", show_alert=True)

# ================== زر الموقع الرسمي ==================

@bot.message_handler(func=lambda message: message.text == "🌐 الموقع الرسمي")
@require_subscription
def website_link(message):
    uid = message.from_user.id
    msg = f"""
🌐 <b>الموقع الرسمي Ichancy</b>
━━━━━━━━━━━━━━━━

🎡 <b>رابط الموقع:</b>
<code>{WEBSITE_URL}</code>

━━━━━━━━━━━━━━━━
📌 <b>مميزات الموقع:</b>
• 🎡 عجلة الحظ التفاعلية
• 💰 سحب الأرباح مباشرة للبوت
• 🎫 أكواد ربح يومية
• 📊 إحصائيات دقيقة

━━━━━━━━━━━━━━━━
💡 <b>طريقة أسهل:</b>
اضغط على زر "🎡 افتح عجلة الحظ 🎡" في القائمة الرئيسية
    """
    bot.reply_to(message, msg, parse_mode="HTML")

# ================== جائزة الأكواد ==================

@bot.message_handler(func=lambda message: message.text == "👑 جائزة الأكواد")
@require_subscription
def codes_prize_menu(message):
    uid = message.from_user.id
    msg = """
👑 <b>نظام جائزة الأكواد</b>
━━━━━━━━━━━━━━━━

📝 <b>كيفية الاستخدام:</b>
1️⃣ احصل على كود من المسابقات أو العروض
2️⃣ أرسل الكود في رسالة منفردة
3️⃣ احصل على جائزتك فوراً!

━━━━━━━━━━━━━━━━
💰 <b>جوائز تصل إلى 6,000 ل.س للكود الواحد!</b>

📌 <b>أرسل الكود الآن:</b>
    """
    bot.reply_to(message, msg, parse_mode="HTML")
    bot.register_next_step_handler(message, process_code_redemption)

def process_code_redemption(message):
    uid = message.from_user.id
    code = message.text.strip()
    success, msg, prize = redeem_code(uid, code)
    if success:
        add_balance(uid, prize)
        bot.reply_to(message, msg, parse_mode="HTML")
    else:
        bot.reply_to(message, msg, parse_mode="HTML")

# ================== الألعاب ==================

def play_game(message, game_name, xp_amount, result_msg_func):
    uid = message.from_user.id
    cost = GAME_COST // 2 if is_vip(uid) else GAME_COST
    if get_balance(uid) < cost:
        bot.reply_to(message, f"❌ رصيدك غير كافٍ!\n💰 رصيدك: {get_balance(uid):,} ل.س\n💸 ثمن اللعبة: {cost:,} ل.س", reply_markup=get_games_keyboard())
        return
    sub_balance(uid, cost)
    check_and_give_secret_win(uid)
    win, prize = check_win(uid)
    if win:
        add_balance(uid, prize)
        leveled_up = add_xp(uid, xp_amount)
        result_msg = result_msg_func(True, prize, cost, xp_amount, leveled_up, uid)
        bot.send_message(message.chat.id, result_msg, reply_markup=get_games_keyboard(), parse_mode="HTML")
    else:
        add_xp(uid, 5)
        result_msg = result_msg_func(False, 0, cost, 5, False, uid)
        bot.send_message(message.chat.id, result_msg, reply_markup=get_games_keyboard(), parse_mode="HTML")

@bot.message_handler(func=lambda message: message.text in [f"🎡 دولاب الحظ ({GAME_COST:,} ل.س)", f"🎡 دولاب الحظ ({GAME_COST//2:,} ل.س)"])
def wheel_game(message):
    def wheel_result(win, prize, cost, xp, leveled_up, uid):
        if win:
            result = f"""
🎉 <b>🎉 مبارك! لقد ربحت! 🎉</b>

🎡 <b>دولاب الحظ</b>
━━━━━━━━━━━━━━━━
💸 ثمن اللعبة: {cost:,} ل.س
💰 <b>الجائزة:</b> {prize:,} ل.س
✨ XP: +{xp * 2 if is_vip(uid) else xp} {'(VIP ×2)' if is_vip(uid) else ''}
⭐ مستوى: {get_level(uid)}

━━━━━━━━━━━━━━━━
💰 رصيد البوت الآن: {get_balance(uid):,} ل.س
"""
            if leveled_up:
                result += f"\n🎉 <b>تهانينا! لقد وصلت للمستوى {get_level(uid)}!</b> 🎉"
            return result
        else:
            return f"""
😔 <b>للأسف، لم تربح هذه المرة</b>

🎡 <b>دولاب الحظ</b>
━━━━━━━━━━━━━━━━
💸 ثمن اللعبة: {cost:,} ل.س
💔 الحظ عاندك هذه المرة
✨ XP: +{xp * 2 if is_vip(uid) else xp} {'(VIP ×2)' if is_vip(uid) else ''}

━━━━━━━━━━━━━━━━
💰 رصيد البوت: {get_balance(uid):,} ل.س
💪 جرب حظك مرة أخرى!
"""
    play_game(message, "wheel", 25, wheel_result)

@bot.message_handler(func=lambda message: message.text in [f"🎲 لعبة النرد ({GAME_COST:,} ل.س)", f"🎲 لعبة النرد ({GAME_COST//2:,} ل.س)"])
def dice_game(message):
    def dice_result(win, prize, cost, xp, leveled_up, uid):
        if win:
            d1 = d2 = random.randint(1, 6)
            result = f"""
🎉 <b>🎉 فوز! ستة محظوظة! 🎉</b>

🎲 <b>لعبة النرد</b>
━━━━━━━━━━━━━━━━
💸 ثمن اللعبة: {cost:,} ل.س
🎲 النتيجة: {d1} | {d2}
🎯 Double!
💰 الجائزة: {prize:,} ل.س
✨ XP: +{xp * 2 if is_vip(uid) else xp} {'(VIP ×2)' if is_vip(uid) else ''}
⭐ مستوى: {get_level(uid)}

━━━━━━━━━━━━━━━━
💰 رصيد البوت الآن: {get_balance(uid):,} ل.س
"""
            if leveled_up:
                result += f"\n🎉 <b>تهانينا! لقد وصلت للمستوى {get_level(uid)}!</b> 🎉"
            return result
        else:
            d1 = random.randint(1, 6)
            d2 = random.randint(1, 6)
            while d1 == d2:
                d2 = random.randint(1, 6)
            return f"""
😔 <b>خسارة... حظ أوفر المرة القادمة</b>

🎲 <b>لعبة النرد</b>
━━━━━━━━━━━━━━━━
💸 ثمن اللعبة: {cost:,} ل.س
🎲 {d1} | {d2}
💔 لم يحالفك الحظ
✨ XP: +{xp * 2 if is_vip(uid) else xp} {'(VIP ×2)' if is_vip(uid) else ''}

━━━━━━━━━━━━━━━━
💰 رصيد البوت: {get_balance(uid):,} ل.س
💪 جرب حظك مرة أخرى!
"""
    play_game(message, "dice", 20, dice_result)

@bot.message_handler(func=lambda message: message.text in [f"🎰 سلوت الفواكه ({GAME_COST:,} ل.س)", f"🎰 سلوت الفواكه ({GAME_COST//2:,} ل.س)"])
def slots_game(message):
    def slots_result(win, prize, cost, xp, leveled_up, uid):
        if win:
            fruit = random.choice(FRUITS)
            slots = [fruit, fruit, fruit]
            result = f"""
🎉 <b>🎉 جائزة كبرى! 🎉</b>

🎰 <b>سلوت الفواكه</b>
━━━━━━━━━━━━━━━━
💸 ثمن اللعبة: {cost:,} ل.س
🎰 {' ┃ '.join(slots)}
🍀 ثلاث {fruit} متتالية!
💰 الجائزة: {prize:,} ل.س
✨ XP: +{xp * 2 if is_vip(uid) else xp} {'(VIP ×2)' if is_vip(uid) else ''}
⭐ مستوى: {get_level(uid)}

━━━━━━━━━━━━━━━━
💰 رصيد البوت الآن: {get_balance(uid):,} ل.س
"""
            if leveled_up:
                result += f"\n🎉 <b>تهانينا! لقد وصلت للمستوى {get_level(uid)}!</b> 🎉"
            return result
        else:
            slots = [random.choice(FRUITS) for _ in range(3)]
            while slots[0] == slots[1] == slots[2]:
                slots[2] = random.choice([f for f in FRUITS if f != slots[0]])
            return f"""
😔 <b>خسارة... قريب جداً</b>

🎰 <b>سلوت الفواكه</b>
━━━━━━━━━━━━━━━━
💸 ثمن اللعبة: {cost:,} ل.س
🎰 {' ┃ '.join(slots)}
💔 كان قريباً هذه المرة
✨ XP: +{xp * 2 if is_vip(uid) else xp} {'(VIP ×2)' if is_vip(uid) else ''}

━━━━━━━━━━━━━━━━
💰 رصيد البوت: {get_balance(uid):,} ل.س
💪 جرب حظك مرة أخرى!
"""
    play_game(message, "slots", 30, slots_result)

@bot.message_handler(func=lambda message: message.text == "🔙 رجوع للقائمة")
def back_to_main_menu(message):
    uid = message.from_user.id
    bot.reply_to(message, "🔙 تم العودة للقائمة الرئيسية", reply_markup=get_main_keyboard(uid))

@bot.message_handler(func=lambda message: message.text == "💰" or message.text.startswith("💰"))
def show_balance(message):
    uid = message.from_user.id
    vip_status = "👑 VIP" if is_vip(uid) else "👤 عادي"
    msg = f"""
╭━━━━━━━━━━━━━━╮
┃ 💰 <b>الرصيد الحالي</b>
╰━━━━━━━━━━━━━━╯

┏━━━━━━━━━━━━━━┓
┃ 💵 <b>رصيد البوت: {get_balance(uid):,}</b> ل.س
┃ 🌐 <b>رصيد الموقع: {get_website_balance(uid):,}</b> ل.س
┗━━━━━━━━━━━━━━┛

⭐ المستوى: {get_level(uid)}
✨ XP: {get_xp(uid)}
{vip_status}
    """
    bot.reply_to(message, msg, reply_markup=get_main_keyboard(uid), parse_mode="HTML")

@bot.message_handler(func=lambda message: message.text == "⭐" or message.text.startswith("⭐"))
def show_level_info(message):
    uid = message.from_user.id
    level = get_level(uid)
    current_xp = get_xp(uid)
    needed_xp = level * 100
    xp_to_next = needed_xp - current_xp
    progress = int((current_xp % 100) / 100 * 20)
    bar = "█" * progress + "░" * (20 - progress)
    msg = f"""
╭━━━━━━━━━━━━━━╮
┃ ⭐ <b>المستوى والخبرة</b>
╰━━━━━━━━━━━━━━╯

<b>المستوى:</b> {level}
<b>XP:</b> {current_xp} / {needed_xp}

[{bar}]

<b>المتبقي:</b> {xp_to_next} XP

🎁 هدية الترحيب: {'✅' if welcome_gift_received.get(str(uid), False) else '❌'}
🎁 أول شحن: {'✅' if first_charge_done.get(str(uid), False) else '❌'}
👥 المدعوين: {get_referral_count(uid)}
👑 VIP: {'✅' if is_vip(uid) else '❌'}
    """
    bot.reply_to(message, msg, reply_markup=get_main_keyboard(uid), parse_mode="HTML")

# ================== زر الإبلاغ للمدير ==================

@bot.message_handler(func=lambda message: message.text and message.text.startswith("📞 إبلاغ المدير"))
def report_to_admin(message):
    uid = message.from_user.id
    name = message.from_user.first_name
    username = message.from_user.username or "لا يوجد"
    if not can_user_report(uid):
        remaining = get_remaining_reports(uid)
        bot.reply_to(message, f"❌ لقد تجاوزت الحد المسموح للإبلاغ اليوم!\n📊 متبقي لك: {remaining} محاولة\n🔄 يتجدد العدد غداً")
        return
    msg = bot.reply_to(message, """
📞 <b>إبلاغ المدير عن عملية شحن</b>

الرجاء إرسال المعلومات بالشكل التالي:

📌 <code>رقمك المبلغ</code>

مثال: <code>0938951343 10000</code>

📌 أرسل <code>/cancel</code> للإلغاء
""", parse_mode="HTML")
    bot.register_next_step_handler(msg, process_report, uid, name, username)

def process_report(message, uid, name, username):
    if message.text == "/cancel":
        bot.reply_to(message, "❌ تم إلغاء الإبلاغ")
        return
    parts = message.text.split()
    if len(parts) != 2:
        bot.reply_to(message, "❌ خطأ! استخدم: رقمك المبلغ\nمثال: 0938951343 10000")
        return
    phone = parts[0]
    try:
        amount = int(parts[1])
    except ValueError:
        bot.reply_to(message, "❌ المبلغ يجب أن يكون رقماً!")
        return
    count = add_user_report(uid)
    remaining = MAX_REPORTS_PER_DAY - count
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    admin_msg = f"""
🔔 <b>إبلاغ جديد من مستخدم!</b>
━━━━━━━━━━━━━━━━
👤 <b>الاسم:</b> {name}
🆔 <b>ID:</b> <code>{uid}</code>
📱 <b>اليوزر:</b> @{username}
📞 <b>رقم المحول:</b> <code>{phone}</code>
💰 <b>المبلغ:</b> {amount:,} ل.س
⏰ <b>الوقت:</b> {current_time}
━━━━━━━━━━━━━━━━
📊 <b>إحصائيات المستخدم:</b>
• رصيد البوت: {get_balance(uid):,} ل.س
• رصيد الموقع: {get_website_balance(uid):,} ل.س
• مستوى: {get_level(uid)}
• عدد الإبلاغات اليوم: {count}/{MAX_REPORTS_PER_DAY}
    """
    try:
        bot.send_message(ADMIN_ID, admin_msg, parse_mode="HTML")
        bot.reply_to(message, f"✅ تم إرسال إبلاغك للمدير!\n📊 متبقي لك اليوم: {remaining} إبلاغات")
        add_history(uid, f"📞 أرسل إبلاغ للمدير - المبلغ: {amount:,} ل.س")
    except Exception as e:
        bot.reply_to(message, f"❌ فشل إرسال الإبلاغ: {e}")

# ================== قائمة IDs ولوحة المدير ==================

@bot.message_handler(func=lambda message: message.text == "🆔 قائمة IDs")
def users_ids_button(message):
    uid = message.from_user.id
    if not is_admin(uid):
        bot.reply_to(message, "❌ هذا الأمر للمدير فقط.")
        return
    if not balances:
        bot.reply_to(message, "📭 لا يوجد مستخدمين.")
        return
    all_ids = list(balances.keys())
    all_ids_sorted = sorted([int(uid) for uid in all_ids])
    ids_list = "\n".join([f"• <code>{uid}</code>" for uid in all_ids_sorted])
    total_users = len(all_ids_sorted)
    msg = f"""
👥 <b>قائمة IDs</b> ({total_users})
━━━━━━━━━━━━━━━━
{ids_list}
    """
    if len(msg) > 4000:
        file_content = "\n".join([str(uid) for uid in all_ids_sorted])
        file = io.BytesIO(file_content.encode('utf-8'))
        file.name = "users_ids.txt"
        bot.send_document(message.chat.id, file, caption=f"👥 عدد المستخدمين: {total_users}")
    else:
        bot.reply_to(message, msg, parse_mode="HTML")

@bot.message_handler(func=lambda message: message.text == "👑 لوحة المدير")
def admin_panel_button(message):
    uid = message.from_user.id
    if not is_admin(uid):
        bot.reply_to(message, "❌ هذا الأمر للمدير فقط.")
        return
    total_balance = sum(balances.values())
    total_users = len(balances)
    total_xp = sum(xp.values())
    gift_users = len([u for u, received in welcome_gift_received.items() if received])
    total_referrals = sum(len(refs) for refs in referrals.values())
    vip_count = len(VIP_USERS)
    pending_ichancy_count = len([c for c in pending_ichancy_charges.values() if c['status'] == 'pending'])
    website_users = load_website_users()
    total_website_balance = sum(u.get('balance', 0) for u in website_users.values())
    stats_msg = f"""
👑 <b>لوحة تحكم المدير</b>
━━━━━━━━━━━━━━━━
📊 <b>إحصائيات البوت:</b>
• 👥 المستخدمين: {total_users}
• 💰 إجمالي رصيد البوت: {total_balance:,} ل.س
• 🌐 إجمالي رصيد الموقع: {total_website_balance:,} ل.س
• ⭐ إجمالي XP: {total_xp}
• 🎁 مستلمي الهدية: {gift_users}
• 👥 الدعوات: {total_referrals}
• 👑 VIP: {vip_count}
• 📋 طلبات شحن Ichancy معلقة: {pending_ichancy_count}
    """
    bot.reply_to(message, stats_msg, reply_markup=get_admin_keyboard(), parse_mode="HTML")

# ================== كولبكات لوحة المدير ==================

@bot.callback_query_handler(func=lambda call: call.data == "stats")
def stats_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    total_balance = sum(balances.values())
    total_users = len(balances)
    total_xp = sum(xp.values())
    gift_users = len([u for u, received in welcome_gift_received.items() if received])
    total_referrals = sum(len(refs) for refs in referrals.values())
    vip_count = len(VIP_USERS)
    pending_ichancy_count = len([c for c in pending_ichancy_charges.values() if c['status'] == 'pending'])
    website_users = load_website_users()
    total_website_balance = sum(u.get('balance', 0) for u in website_users.values())
    codes_stats = get_codes_stats()
    stats_msg = f"""
📊 <b>إحصائيات البوت</b>
━━━━━━━━━━━━━━━━
👥 المستخدمين: {total_users}
💰 إجمالي رصيد البوت: {total_balance:,} ل.س
🌐 إجمالي رصيد الموقع: {total_website_balance:,} ل.س
⭐ إجمالي XP: {total_xp}
🎁 مستلمي الهدية: {gift_users}
👥 الدعوات: {total_referrals}
👑 VIP: {vip_count}
━━━━━━━━━━━━━━━━
📋 طلبات شحن Ichancy معلقة: {pending_ichancy_count}
━━━━━━━━━━━━━━━━
🏆 <b>نظام الأكواد:</b>
🎫 أكواد رابحة: {codes_stats['winning_count']}
💔 أكواد خاسرة: {codes_stats['losing_count']}
✅ أكواد مستخدمة: {codes_stats['used_count']}
💰 إجمالي الجوائز المتبقية: {codes_stats['total_prize']:,} ل.س
    """
    bot.send_message(call.message.chat.id, stats_msg, parse_mode="HTML")
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data == "users_ids")
def users_ids_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    if not balances:
        bot.answer_callback_query(call.id, "📭 لا يوجد مستخدمين!", show_alert=True)
        return
    all_ids = list(balances.keys())
    all_ids_sorted = sorted([int(uid) for uid in all_ids])
    ids_list = "\n".join([f"• <code>{uid}</code>" for uid in all_ids_sorted])
    total_users = len(all_ids_sorted)
    msg = f"""
👥 <b>قائمة IDs</b> ({total_users})
━━━━━━━━━━━━━━━━
{ids_list}
    """
    if len(msg) > 4000:
        file_content = "\n".join([str(uid) for uid in all_ids_sorted])
        file = io.BytesIO(file_content.encode('utf-8'))
        file.name = "users_ids.txt"
        bot.send_document(call.message.chat.id, file, caption=f"👥 عدد المستخدمين: {total_users}")
    else:
        bot.send_message(call.message.chat.id, msg, parse_mode="HTML")
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data == "backup")
def backup_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    file = io.BytesIO(json.dumps({
        'balances': balances,
        'xp': xp,
        'levels': levels,
        'history': history,
        'barcode': BARCODE_FILE_ID,
        'pending_ichancy_charges': pending_ichancy_charges,
        'first_charge_done': first_charge_done,
        'welcome_gift_received': welcome_gift_received,
        'banned_from_welcome_gift': banned_from_welcome_gift,
        'referrals': referrals,
        'referral_codes': referral_codes,
        'referral_rewards_claimed': referral_rewards_claimed,
        'raffle_entries': raffle_entries,
        'raffle_participants': raffle_participants,
        'vip_users': VIP_USERS,
        'auto_message_text': AUTO_MESSAGE_TEXT,
        'promo_phone': PROMO_PHONE_NUMBER,
        'global_win_rate': global_win_rate,
        'win_prizes': win_prizes,
        'default_rate': DEFAULT_RATE,
        'raffle_withdrawn': raffle_withdrawn,
        'user_reports_count': user_reports_count,
        'first_play_secret_win': first_play_secret_win,
        'game_cost': GAME_COST,
        'minimum_withdrawal': MINIMUM_WITHDRAWAL,
        'winning_codes': winning_codes,
        'losing_codes': losing_codes,
        'used_codes': used_codes
    }, ensure_ascii=False, indent=2).encode('utf-8'))
    file.name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    bot.send_document(call.message.chat.id, file, caption="💾 نسخة احتياطية")
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data == "restore_info")
def restore_info_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    msg = """
📂 <b>استعادة النسخة الاحتياطية</b>
━━━━━━━━━━━━━━━━

📝 أرسل ملف JSON للنسخة الاحتياطية مباشرة
⚠️ سيتم استبدال جميع البيانات الحالية

📁 أرسل الملف الآن...
    """
    bot.send_message(call.message.chat.id, msg, parse_mode="HTML")
    bot.answer_callback_query(call.id)

def is_backup_file(message):
    if not is_admin(message.from_user.id):
        return False
    return bool(message.document)

@bot.message_handler(func=is_backup_file, content_types=['document'])
def handle_backup_restore(message):
    try:
        user_id = message.from_user.id
        file_id = message.document.file_id
        file_name = message.document.file_name or "backup.json"
        pending_restore_files[user_id] = file_id
        keyboard = InlineKeyboardMarkup()
        keyboard.add(
            InlineKeyboardButton("✅ نعم، استعادة البيانات", callback_data="confirm_restore"),
            InlineKeyboardButton("❌ إلغاء", callback_data="cancel_restore")
        )
        bot.reply_to(
            message,
            f"📂 <b>تم استقبال ملف النسخة الاحتياطية</b>\n\n"
            f"📁 <b>اسم الملف:</b> {file_name}\n"
            f"⚠️ هل تريد استعادة البيانات منه?",
            reply_markup=keyboard,
            parse_mode="HTML"
        )
    except Exception as e:
        bot.reply_to(message, f"❌ حدث خطأ أثناء استقبال الملف:\n<code>{e}</code>", parse_mode="HTML")

@bot.callback_query_handler(func=lambda call: call.data == "confirm_restore")
def confirm_restore_backup(call):
    user_id = call.from_user.id
    if not is_admin(user_id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    if user_id not in pending_restore_files:
        bot.answer_callback_query(call.id, "❌ لا يوجد ملف لاستعادته!", show_alert=True)
        return
    file_id = pending_restore_files[user_id]
    bot.answer_callback_query(call.id, "⏳ جاري الاستعادة...")
    wait_msg = bot.send_message(call.message.chat.id, "⏳ جاري تحميل الملف...")
    try:
        file_info = bot.get_file(file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        try:
            text = downloaded_file.decode('utf-8')
            data = json.loads(text)
        except Exception as e:
            bot.delete_message(wait_msg.chat.id, wait_msg.message_id)
            bot.send_message(call.message.chat.id, f"❌ الملف ليس نسخة احتياطية صالحة:\n<code>{e}</code>", parse_mode="HTML")
            return
        global balances, xp, levels, history, BARCODE_FILE_ID, pending_ichancy_charges
        global first_charge_done, welcome_gift_received, banned_from_welcome_gift
        global referrals, referral_codes, referral_rewards_claimed, raffle_entries, raffle_participants
        global VIP_USERS, AUTO_MESSAGE_TEXT, PROMO_PHONE_NUMBER
        global global_win_rate, win_prizes, DEFAULT_RATE, raffle_withdrawn, user_reports_count
        global first_play_secret_win, GAME_COST, MINIMUM_WITHDRAWAL
        global winning_codes, losing_codes, used_codes
        balances = data.get("balances", {})
        xp = data.get("xp", {})
        levels = data.get("levels", {})
        history = data.get("history", {})
        BARCODE_FILE_ID = data.get("barcode", None)
        pending_ichancy_charges = data.get("pending_ichancy_charges", {})
        first_charge_done = data.get("first_charge_done", {})
        welcome_gift_received = data.get("welcome_gift_received", {})
        banned_from_welcome_gift = data.get("banned_from_welcome_gift", [])
        referrals = data.get("referrals", {})
        referral_codes = data.get("referral_codes", {})
        referral_rewards_claimed = data.get("referral_rewards_claimed", {})
        raffle_entries = data.get("raffle_entries", {})
        raffle_participants = data.get("raffle_participants", [])
        VIP_USERS = data.get("vip_users", {})
        AUTO_MESSAGE_TEXT = data.get("auto_message_text", AUTO_MESSAGE_TEXT_DEFAULT)
        PROMO_PHONE_NUMBER = data.get("promo_phone", "09XXXXXXXX")
        global_win_rate = data.get("global_win_rate", 30)
        win_prizes = data.get("win_prizes", {"0": 0, "1": 5000, "2": 5000, "3": 5000, "4": 40000, "5": 40000})
        DEFAULT_RATE = data.get("default_rate", 1)
        raffle_withdrawn = data.get("raffle_withdrawn", {})
        user_reports_count = data.get("user_reports_count", {})
        first_play_secret_win = data.get("first_play_secret_win", {})
        GAME_COST = data.get("game_cost", 2500)
        MINIMUM_WITHDRAWAL = data.get("minimum_withdrawal", 80000)
        winning_codes = data.get("winning_codes", {})
        losing_codes = data.get("losing_codes", [])
        used_codes = data.get("used_codes", [])
        save_data()
        del pending_restore_files[user_id]
        bot.delete_message(wait_msg.chat.id, wait_msg.message_id)
        total_users = len(balances)
        total_balance = sum(balances.values())
        success_msg = f"""
✅ <b>تمت استعادة النسخة الاحتياطية بنجاح!</b>
━━━━━━━━━━━━━━━━
📊 <b>إحصائيات البيانات المستعادة:</b>
• 👥 عدد المستخدمين: {total_users}
• 💰 إجمالي الرصيد: {total_balance:,} ل.س
• ⭐ إجمالي XP: {sum(xp.values())}
• 👑 أعضاء VIP: {len(VIP_USERS)}
        """
        bot.send_message(call.message.chat.id, success_msg, parse_mode="HTML")
        add_history(call.from_user.id, f"💾 تم استعادة نسخة احتياطية ({total_users} مستخدم)")
    except Exception as e:
        bot.delete_message(wait_msg.chat.id, wait_msg.message_id)
        bot.send_message(call.message.chat.id, f"❌ حدث خطأ أثناء الاستعادة:\n<code>{e}</code>", parse_mode="HTML")

@bot.callback_query_handler(func=lambda call: call.data == "cancel_restore")
def cancel_restore_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    if call.from_user.id in pending_restore_files:
        del pending_restore_files[call.from_user.id]
    bot.delete_message(call.message.chat.id, call.message.message_id)
    bot.send_message(call.message.chat.id, "❌ <b>تم إلغاء عملية الاستعادة.</b>", parse_mode="HTML")
    bot.answer_callback_query(call.id, "تم الإلغاء")

@bot.callback_query_handler(func=lambda call: call.data == "raffle_draw")
def raffle_draw_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    referred_users = []
    for inviter, invited_list in referrals.items():
        for invited in invited_list:
            if invited not in referred_users:
                referred_users.append(invited)
    if not referred_users:
        bot.answer_callback_query(call.id, "📭 لا يوجد مستخدمين انضموا عبر رابط الدعوة!", show_alert=True)
        return
    winner_uid = random.choice(referred_users)
    winner_name = "مستخدم"
    try:
        winner_chat = bot.get_chat(int(winner_uid))
        winner_name = winner_chat.first_name
    except:
        pass
    add_balance(int(winner_uid), RAFFLE_PRIZE)
    add_history(int(winner_uid), f"🏆 فاز بالسحب الكبير +{RAFFLE_PRIZE:,} ل.س")
    try:
        bot.send_message(int(winner_uid), f"🎉 <b>🎉 مبروك! لقد ربحت في السحب الكبير! 🎉</b>\n\n━━━━━━━━━━━━━━━━\n🏆 <b>لقد فزت بمبلغ:</b> {RAFFLE_PRIZE:,} ل.س\n💰 <b>رصيدك الجديد:</b> {get_balance(int(winner_uid)):,} ل.س", parse_mode="HTML")
    except:
        pass
    msg = f"""
🎰 <b>نتيجة السحب الكبير</b>
━━━━━━━━━━━━━━━━
🏆 <b>الفائز:</b> {winner_name}
🆔 <b>ID:</b> <code>{winner_uid}</code>
💰 <b>الجائزة:</b> {RAFFLE_PRIZE:,} ل.س
👥 <b>عدد المشاركين:</b> {len(referred_users)}
    """
    bot.send_message(call.message.chat.id, msg, parse_mode="HTML")
    bot.answer_callback_query(call.id, f"✅ تم اختيار الفائز: {winner_uid}")

@bot.callback_query_handler(func=lambda call: call.data == "send_auto_message")
def send_auto_message_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    bot.answer_callback_query(call.id, "⏳ جاري الإرسال...")
    bot.send_message(call.message.chat.id, "📨 جاري إرسال الرسالة التلقائية لجميع المستخدمين...")
    send_auto_message_to_all_users()

@bot.callback_query_handler(func=lambda call: call.data == "edit_auto_message")
def edit_auto_message_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, """
📝 <b>تعديل الرسالة التلقائية</b>

أرسل النص الجديد للرسالة

💡 ملاحظات:
• استخدم <code>{phone_number}</code> لإضافة رقم التحويل
• يمكنك استخدام تنسيق HTML

📌 أرسل <code>/cancel</code> للإلغاء
""", parse_mode="HTML")
    bot.register_next_step_handler(msg, save_auto_message_from_admin)

def save_auto_message_from_admin(message):
    if message.text == "/cancel":
        bot.reply_to(message, "❌ تم الإلغاء")
        return
    global AUTO_MESSAGE_TEXT
    AUTO_MESSAGE_TEXT = message.text
    save_data()
    preview = AUTO_MESSAGE_TEXT.format(phone_number=PROMO_PHONE_NUMBER)
    bot.reply_to(message, f"""
✅ <b>تم تحديث الرسالة التلقائية بنجاح!</b>

📨 <b>معاينة الرسالة:</b>
━━━━━━━━━━━━━━━━
{preview}
━━━━━━━━━━━━━━━━

📌 يمكنك الآن استخدام "إرسال رسالة للجميع"
""", parse_mode="HTML")

@bot.callback_query_handler(func=lambda call: call.data == "set_global_rate")
def set_global_rate_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, f"""
📊 <b>تعيين نسبة الفوز الشاملة</b>

أرسل النسبة الجديدة (من 0 إلى 100)

📌 النسبة الحالية: {global_win_rate}%

مثال: <code>40</code>

📌 أرسل /cancel للإلغاء
""", parse_mode="HTML")
    bot.register_next_step_handler(msg, process_set_global_rate)

def process_set_global_rate(message):
    if message.text == "/cancel":
        bot.reply_to(message, "❌ تم الإلغاء")
        return
    try:
        new_rate = int(message.text.strip())
        if new_rate < 0 or new_rate > 100:
            bot.reply_to(message, "❌ النسبة يجب أن تكون بين 0 و 100")
            return
        set_global_win_rate(new_rate)
        bot.reply_to(message, f"✅ تم تعيين نسبة الفوز الشاملة إلى {new_rate}% لجميع المستخدمين")
    except ValueError:
        bot.reply_to(message, "❌ يرجى إدخال رقم صحيح")

@bot.callback_query_handler(func=lambda call: call.data == "show_global_rate")
def show_global_rate_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    bot.send_message(call.message.chat.id, f"""
📊 <b>نسبة الفوز الحالية</b>
━━━━━━━━━━━━━━━━
🎯 النسبة الشاملة: {global_win_rate}%
👥 تطبق على جميع المستخدمين بالتساوي
━━━━━━━━━━━━━━━━
📌 يمكنك تغييرها من خلال زر "تعيين نسبة الفوز"
""", parse_mode="HTML")
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data == "all_users_balances")
def all_users_balances_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    if not balances:
        bot.send_message(call.message.chat.id, "📭 لا يوجد مستخدمين")
        bot.answer_callback_query(call.id)
        return
    users_list = []
    total_balance = 0
    for uid_str, balance in balances.items():
        users_list.append(f"🆔 {uid_str} | 💰 رصيد البوت: {balance:,} ل.س | 🌐 رصيد الموقع: {get_website_balance(int(uid_str)):,} ل.س")
        total_balance += balance
    users_list_sorted = sorted(users_list, key=lambda x: int(x.split("|")[0].split("🆔")[1].strip()))
    msg = f"""
💰 <b>رصيد جميع المستخدمين</b>
━━━━━━━━━━━━━━━━
👥 عدد المستخدمين: {len(users_list)}
💰 إجمالي رصيد البوت: {total_balance:,} ل.س
━━━━━━━━━━━━━━━━
""" + "\n".join(users_list_sorted[:100])
    if len(msg) > 4000:
        file_content = "\n".join([f"ID: {uid_str} | رصيد البوت: {balance:,} | رصيد الموقع: {get_website_balance(int(uid_str)):,}" for uid_str, balance in balances.items()])
        file = io.BytesIO(file_content.encode('utf-8'))
        file.name = "all_users_balances.txt"
        bot.send_document(call.message.chat.id, file, caption=f"💰 رصيد جميع المستخدمين ({len(users_list)} مستخدم)")
    else:
        bot.send_message(call.message.chat.id, msg, parse_mode="HTML")
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data == "reset_single_balance")
def reset_single_balance_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, """
🔄 <b>تصفير رصيد مستخدم واحد</b>

أرسل ID المستخدم لتصفير رصيده إلى 0

مثال: <code>12345</code>

📌 أرسل /cancel للإلغاء
""", parse_mode="HTML")
    bot.register_next_step_handler(msg, process_reset_single_balance)

def process_reset_single_balance(message):
    if message.text == "/cancel":
        bot.reply_to(message, "❌ تم الإلغاء")
        return
    try:
        uid = int(message.text.strip())
        uid_str = str(uid)
        if uid_str not in balances:
            bot.reply_to(message, f"❌ المستخدم {uid} غير موجود!")
            return
        old_balance = balances[uid_str]
        balances[uid_str] = 0
        save_data()
        add_history(uid, f"🔄 تم تصفير رصيد البوت من {old_balance:,} ل.س إلى 0 (بواسطة المدير)")
        try:
            bot.send_message(uid, f"⚠️ <b>تم تصفير رصيد البوت إلى 0 ل.س</b>\n💰 رصيدك السابق: {old_balance:,} ل.س\n📞 للاستفسار، تواصل مع المدير.", parse_mode="HTML")
        except:
            pass
        bot.reply_to(message, f"✅ تم تصفير رصيد البوت للمستخدم {uid}\n💰 الرصيد السابق: {old_balance:,} ل.س\n💰 الرصيد الحالي: 0 ل.س")
    except ValueError:
        bot.reply_to(message, "❌ ID غير صحيح!")

@bot.callback_query_handler(func=lambda call: call.data == "upload_winning_codes")
def upload_winning_codes_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, f"""
🏆 <b>تحميل أكواد رابحة</b>

📁 أرسل ملف JSON يحتوي على قائمة الأكواد الرابحة

📝 <b>تنسيق الملف:</b>
<code>["CODE123", "CODE456", "CODE789"]</code>

💰 سيتم توزيع {TOTAL_CODES_PRIZE:,} ل.س على هذه الأكواد بالتساوي

📌 أرسل /cancel للإلغاء
""", parse_mode="HTML")
    bot.register_next_step_handler(msg, process_winning_codes_file)

def process_winning_codes_file(message):
    if message.text == "/cancel":
        bot.reply_to(message, "❌ تم الإلغاء")
        return
    if not message.document:
        bot.reply_to(message, "❌ يرجى إرسال ملف JSON")
        return
    try:
        file_info = bot.get_file(message.document.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        text = downloaded_file.decode('utf-8')
        codes_list = json.loads(text)
        if not isinstance(codes_list, list):
            bot.reply_to(message, "❌ الملف يجب أن يحتوي على قائمة (array) من الأكواد")
            return
        success, msg_result = add_winning_codes(codes_list, TOTAL_CODES_PRIZE)
        bot.reply_to(message, msg_result)
        if success:
            add_history(message.from_user.id, f"🏆 أضاف {len(codes_list)} كود رابح")
    except json.JSONDecodeError:
        bot.reply_to(message, "❌ ملف JSON غير صالح")
    except Exception as e:
        bot.reply_to(message, f"❌ خطأ: {e}")

@bot.callback_query_handler(func=lambda call: call.data == "upload_losing_codes")
def upload_losing_codes_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, """
💔 <b>تحميل أكواد خاسرة</b>

📁 أرسل ملف JSON يحتوي على قائمة الأكواد الخاسرة

📝 <b>تنسيق الملف:</b>
<code>["LOSE1", "LOSE2", "LOSE3"]</code>

💡 عند استخدام هذه الأكواد، تظهر رسالة "حظ أوفر"

📌 أرسل /cancel للإلغاء
""", parse_mode="HTML")
    bot.register_next_step_handler(msg, process_losing_codes_file)

def process_losing_codes_file(message):
    if message.text == "/cancel":
        bot.reply_to(message, "❌ تم الإلغاء")
        return
    if not message.document:
        bot.reply_to(message, "❌ يرجى إرسال ملف JSON")
        return
    try:
        file_info = bot.get_file(message.document.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        text = downloaded_file.decode('utf-8')
        codes_list = json.loads(text)
        if not isinstance(codes_list, list):
            bot.reply_to(message, "❌ الملف يجب أن يحتوي على قائمة (array) من الأكواد")
            return
        success, msg_result = add_losing_codes(codes_list)
        bot.reply_to(message, msg_result)
        if success:
            add_history(message.from_user.id, f"💔 أضاف {len(codes_list)} كود خاسر")
    except json.JSONDecodeError:
        bot.reply_to(message, "❌ ملف JSON غير صالح")
    except Exception as e:
        bot.reply_to(message, f"❌ خطأ: {e}")

@bot.callback_query_handler(func=lambda call: call.data == "clear_all_codes")
def clear_all_codes_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    keyboard = InlineKeyboardMarkup()
    keyboard.add(
        InlineKeyboardButton("✅ نعم، امسح الكل", callback_data="confirm_clear_codes"),
        InlineKeyboardButton("❌ إلغاء", callback_data="cancel_clear_codes")
    )
    stats = get_codes_stats()
    bot.edit_message_text(
        f"🗑️ <b>تحذير: مسح جميع الأكواد</b>\n\n"
        f"📊 <b>الإحصائيات الحالية:</b>\n"
        f"🏆 أكواد رابحة: {stats['winning_count']}\n"
        f"💔 أكواد خاسرة: {stats['losing_count']}\n"
        f"✅ أكواد مستخدمة: {stats['used_count']}\n"
        f"💰 جوائز متبقية: {stats['total_prize']:,} ل.س\n\n"
        f"⚠️ هل أنت متأكد من رغبتك في مسح جميع الأكواد؟",
        call.message.chat.id,
        call.message.message_id,
        reply_markup=keyboard,
        parse_mode="HTML"
    )
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data == "confirm_clear_codes")
def confirm_clear_codes(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    success, msg = clear_all_codes()
    bot.edit_message_text(f"✅ {msg}", call.message.chat.id, call.message.message_id, parse_mode="HTML")
    add_history(call.from_user.id, "🗑️ قام بمسح جميع الأكواد")
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data == "cancel_clear_codes")
def cancel_clear_codes(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    bot.delete_message(call.message.chat.id, call.message.message_id)
    bot.send_message(call.message.chat.id, "❌ تم إلغاء عملية المسح")
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data == "codes_stats")
def codes_stats_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    stats = get_codes_stats()
    winning_list = ""
    if winning_codes:
        items = list(winning_codes.items())[:30]
        winning_list = "\n".join([f"• <code>{code}</code> | 💰 {prize:,} ل.س" for code, prize in items])
        if len(winning_codes) > 30:
            winning_list += f"\n... و {len(winning_codes) - 30} أخرى"
    else:
        winning_list = "لا يوجد"
    losing_list = ""
    if losing_codes:
        items = losing_codes[:30]
        losing_list = "\n".join([f"• <code>{code}</code>" for code in items])
        if len(losing_codes) > 30:
            losing_list += f"\n... و {len(losing_codes) - 30} أخرى"
    else:
        losing_list = "لا يوجد"
    msg = f"""
📊 <b>إحصائيات نظام الأكواد</b>
━━━━━━━━━━━━━━━━

🏆 <b>الأكواد الرابحة:</b>
• العدد: {stats['winning_count']}
• إجمالي الجوائز: {stats['total_prize']:,} ل.س

💔 <b>الأكواد الخاسرة:</b>
• العدد: {stats['losing_count']}

✅ <b>الأكواد المستخدمة:</b>
• العدد: {stats['used_count']}

━━━━━━━━━━━━━━━━
🏆 <b>قائمة الأكواد الرابحة:</b>
{winning_list}

━━━━━━━━━━━━━━━━
💔 <b>قائمة الأكواد الخاسرة:</b>
{losing_list}
    """
    if len(msg) > 4000:
        file_content = f"الأكواد الرابحة:\n" + "\n".join([f"{code}: {prize}" for code, prize in winning_codes.items()])
        file_content += f"\n\nالأكواد الخاسرة:\n" + "\n".join(losing_codes)
        file_content += f"\n\nالأكواد المستخدمة:\n" + "\n".join(used_codes)
        file = io.BytesIO(file_content.encode('utf-8'))
        file.name = "codes_statistics.txt"
        bot.send_document(call.message.chat.id, file, caption=f"📊 إحصائيات الأكواد")
    else:
        bot.send_message(call.message.chat.id, msg, parse_mode="HTML")
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data == "send_to_id")
def send_to_id_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, """
📨 <b>إرسال رسالة لـ ID محدد</b>

أرسل الأمر بالشكل التالي:
<code>/sendmsg ID الرسالة</code>

مثال: <code>/sendmsg 12345 كيفك؟</code>

📌 أرسل /cancel للإلغاء
""", parse_mode="HTML")
    bot.register_next_step_handler(msg, process_send_to_id)

def process_send_to_id(message):
    if message.text == "/cancel":
        bot.reply_to(message, "❌ تم الإلغاء")
        return
    parts = message.text.split(maxsplit=2)
    if len(parts) < 3:
        bot.reply_to(message, "❌ خطأ! استخدم: /sendmsg ID الرسالة")
        return
    try:
        target_id = int(parts[1])
        msg_text = parts[2]
        bot.send_message(target_id, f"📨 <b>رسالة من المدير:</b>\n━━━━━━━━━━━━━━━━\n{msg_text}", parse_mode="HTML")
        bot.reply_to(message, f"✅ تم إرسال الرسالة للمستخدم {target_id}")
        add_history(message.from_user.id, f"📨 أرسل رسالة للمستخدم {target_id}")
    except Exception as e:
        bot.reply_to(message, f"❌ فشل الإرسال: {e}")

@bot.callback_query_handler(func=lambda call: call.data == "get_balance_user")
def get_balance_user_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, """
💰 <b>معرفة رصيد مستخدم</b>

أرسل ID المستخدم:

مثال: <code>12345</code>

📌 أرسل /cancel للإلغاء
""", parse_mode="HTML")
    bot.register_next_step_handler(msg, process_get_balance)

def process_get_balance(message):
    if message.text == "/cancel":
        bot.reply_to(message, "❌ تم الإلغاء")
        return
    try:
        uid = int(message.text.strip())
        uid_str = str(uid)
        if uid_str not in balances:
            bot.reply_to(message, f"❌ المستخدم {uid} غير موجود!")
            return
        user_balance = get_balance(uid)
        user_website_balance = get_website_balance(uid)
        user_level = get_level(uid)
        user_xp = get_xp(uid)
        user_vip = "✅ نعم" if is_vip(uid) else "❌ لا"
        msg = f"""
👤 <b>المستخدم {uid}</b>
━━━━━━━━━━━━━━━━
💰 رصيد البوت: {user_balance:,} ل.س
🌐 رصيد الموقع: {user_website_balance:,} ل.س
⭐ المستوى: {user_level}
✨ XP: {user_xp}
👑 VIP: {user_vip}
        """
        bot.reply_to(message, msg, parse_mode="HTML")
    except ValueError:
        bot.reply_to(message, "❌ ID غير صحيح!")

@bot.callback_query_handler(func=lambda call: call.data == "sync_website")
def sync_website_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    users_synced = 0
    for uid_str in balances.keys():
        try:
            # تحديث الرصيد المحلي من API (سحب)
            result = call_ichancy_api(f"balance?session_code={uid_str}", "GET")
            if result.get("success"):
                website_balance = result.get("balance", 0)
                add_website_balance(int(uid_str), website_balance)
            users_synced += 1
            time.sleep(0.1)
        except:
            pass
    bot.answer_callback_query(call.id, f"✅ تمت مزامنة {users_synced} مستخدم", show_alert=True)
    bot.send_message(call.message.chat.id, f"🌐 <b>تمت المزامنة مع الموقع</b>\n✅ عدد المستخدم المتزامنة: {users_synced}", parse_mode="HTML")

@bot.callback_query_handler(func=lambda call: call.data == "website_stats")
def website_stats_callback(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ للمدير فقط!", show_alert=True)
        return
    website_users = load_website_users()
    total_website_balance = sum(u.get("balance", 0) for u in website_users.values())
    total_website_winnings = sum(u.get("totalWinnings", 0) for u in website_users.values())
    msg = f"""
🌐 <b>إحصائيات الموقع</b>
━━━━━━━━━━━━━━━━
👥 عدد مستخدمي الموقع: {len(website_users)}
💰 إجمالي الرصيد بالموقع: {total_website_balance:,} ل.س
🏆 إجمالي الأرباح بالموقع: {total_website_winnings:,} ل.س
🔗 رابط الموقع: {WEBSITE_URL}
━━━━━━━━━━━━━━━━
📌 يمكنك مزامنة البيانات باستخدام زر المزامنة
    """
    bot.send_message(call.message.chat.id, msg, parse_mode="HTML")
    bot.answer_callback_query(call.id)

# ================== تشغيل البوت ==================

print("=" * 60)
print("🤖 البوت الذكي الإصدار المطور - مع نظام شحن Ichancy المتكامل")
print(f"✅ التوكن: {TOKEN[:10]}...")
print(f"✅ نسبة الفوز الشاملة: {global_win_rate}%")
print(f"✅ رابط Web App: {WEBSITE_URL}")
print(f"✅ قناة الاشتراك: {REQUIRED_CHANNEL}")
print(f"✅ API Ichancy: {API_URL}")
print("✅ نظام شحن Ichancy: مفعّل (بعد موافقة المدير)")
print("=" * 60)

bot.infinity_polling()