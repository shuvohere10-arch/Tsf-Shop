import subprocess
import sys
import os
import json
import re
import threading
from flask import Flask

# --- অটোমেটিক লাইব্রেরি ইনস্টলেশন ---
def install_and_import(package, import_name=None):
    if import_name is None:
        import_name = package
    try:
        __import__(import_name)
    except ImportError:
        print(f"Installing {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"{package} installed successfully!")

# প্রয়োজনীয় লাইব্রেরি
install_and_import('pyTelegramBotAPI', 'telebot')
install_and_import('flask')

import telebot
from telebot import types

# --- কনফিগারেশন (Environment Variables) ---
# রেন্ডারে এগুলো Environment Variables হিসেবে সেট করবেন
API_TOKEN = os.environ.get('API_TOKEN') 
ADMIN_ID = int(os.environ.get('ADMIN_ID', 7596820363))

CHANNELS = ["@GrowifyZone", "@shuvo_bhai11"]
DB_FILE = "users_db.json"

# --- সেটিংস ---
BKASH_NUMBER = "01934723673" 
MIN_DEPOSIT = 10
REF_BONUS = 2 
PRICE_TG = 15 
PRICE_YT = 20 
PRICE_FB = 25 
SUPPORT_USER ="@Shuvo_ofc" 

bot = telebot.TeleBot(API_TOKEN, parse_mode="HTML")
app = Flask(__name__)

# --- Flask Server for Render ---
@app.route('/')
def home():
    return "Bot is running perfectly!"

# --- ডাটাবেস ম্যানেজমেন্ট ---
def load_data():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f:
            try:
                data = json.load(f)
                if "users" not in data: data = {"users": {}}
                return data
            except:
                return {"users": {}}
    return {"users": {}}

def save_data(db_data):
    with open(DB_FILE, "w") as f:
        json.dump(db_data, f, indent=4)

db = load_data()

# --- ভ্যালিডেশন ফাংশন ---
def is_valid_link(link, srv_type):
    link = link.lower()
    if srv_type == "tg":
        return "t.me/" in link
    elif srv_type == "yt":
        return "youtube.com/" in link or "youtu.be/" in link
    elif srv_type == "fb":
        return "facebook.com/" in link or "fb.watch/" in link or "fb.com/" in link
    return False

def is_valid_trx(trx):
    return len(trx) == 10 and trx.isalnum()

# --- মেম্বারশিপ চেক ---
def is_joined(user_id):
    for ch in CHANNELS:
        try:
            status = bot.get_chat_member(ch, user_id).status
            if status in ['left', 'kicked', 'restricted']:
                return False
        except:
            return False
    return True

# --- কিবোর্ড ডিজাইন ---
def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(types.KeyboardButton("🚀 Gᴇᴛ Sᴇʀᴠɪᴄᴇꜱ"))
    markup.row(types.KeyboardButton("💰 Dᴇᴘᴏsɪᴛ"), types.KeyboardButton("📜 Pʀɪᴄᴇ Iɴғᴏ"))
    markup.row(types.KeyboardButton("🎁 Rᴇꜰᴇʀ & Eᴀʀɴ"), types.KeyboardButton("👤 Mʏ Aᴄᴄᴏᴜɴᴛ"))
    markup.row(types.KeyboardButton("🛠 Sᴜᴘᴘᴏʀᴛ"))
    return markup

def service_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(types.KeyboardButton("🔵 Telegram Subscribers"))
    markup.row(types.KeyboardButton("🔴 YouTube Subscribers"))
    markup.row(types.KeyboardButton("🔵 Facebook Followers"))
    markup.row(types.KeyboardButton("🏠 Back to Main"))
    return markup

def cancel_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("❌ Cᴀɴᴄᴇʟ Oᴘᴇʀᴀᴛɪᴏɴ"))
    return markup

def admin_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(types.KeyboardButton("➕ Add Coins"), types.KeyboardButton("➖ Remove Coins"))
    markup.row(types.KeyboardButton("🗑 Delete User"), types.KeyboardButton("🧨 Reset All Data"))
    markup.row(types.KeyboardButton("📊 Stats"), types.KeyboardButton("🏠 Back to Main"))
    return markup

# --- স্টার্ট কমান্ড ---
@bot.message_handler(commands=['start'])
def start(message):
    user_id = str(message.chat.id)
    args = message.text.split()
    
    if user_id not in db["users"]:
        db["users"][user_id] = {
            "coins": 0,
            "referrals": 0,
            "referred_by": None,
            "is_new": True,
            "name": message.from_user.first_name,
            "temp_link": "",
            "temp_type": "",
            "pending_order": False
        }
        
        if len(args) > 1:
            ref_id = args[1]
            if ref_id in db["users"] and ref_id != user_id:
                db["users"][user_id]["referred_by"] = ref_id
        save_data(db)

    if not is_joined(message.chat.id):
        markup = types.InlineKeyboardMarkup()
        for ch in CHANNELS:
            markup.add(types.InlineKeyboardButton(f"🔗 Jᴏɪɴ {ch}", url=f"https://t.me/{ch[1:]}"))
        markup.add(types.InlineKeyboardButton("✅ I Hᴀᴠᴇ Jᴏɪɴᴇᴅ", callback_data="check_join"))
        
        bot.send_message(message.chat.id, f"✨ <b>Wᴇʟᴄᴏᴍᴇ, {message.from_user.first_name}!</b>\n\n📢 <b>Tᴏ ᴜsᴇ ᴛʜɪs ʙᴏᴛ ᴀɴᴅ ᴇɴᴊᴏʏ ᴏᴜʀ sᴇʀᴠɪᴄᴇs, ᴘʟᴇᴀsᴇ ᴊᴏɪɴ ᴏᴜʀ ᴏғғɪᴄɪᴀʟ ᴄʜᴀɴɴᴇʟs ғɪʀsᴛ.</b>", reply_markup=markup)
    else:
        if db["users"][user_id].get("is_new") and db["users"][user_id]["referred_by"]:
            ref_id = db["users"][user_id]["referred_by"]
            db["users"][ref_id]["coins"] += REF_BONUS
            db["users"][ref_id]["referrals"] = db["users"][ref_id].get("referrals", 0) + 1
            db["users"][user_id]["is_new"] = False
            save_data(db)
            try: bot.send_message(ref_id, f"🎉 <b>Nᴇᴡ Rᴇꜰᴇʀʀᴀʟ Jᴏɪɴᴇᴅ!</b>\n💰 <b>Yᴏᴜ Rᴇᴄᴇɪᴠᴇᴅ +{REF_BONUS} Taka!</b>")
            except: pass
            
        bot.send_message(message.chat.id, f"✨ <b>Wᴇʟᴄᴏᴍᴇ, {message.from_user.first_name}!</b>\n\n⚡ <b>Gᴇᴛ Hɪɢʜ-Qᴜᴀʟɪᴛʏ Sᴏᴄɪᴀʟ Sᴇʀᴠɪᴄᴇs Iɴsᴛᴀɴᴛʟʏ.</b>", reply_markup=main_menu())

# --- অ্যাডমিন প্যানেল ---
@bot.message_handler(commands=['admin'])
def admin_panel(message):
    if message.chat.id == ADMIN_ID:
        bot.send_message(ADMIN_ID, "🛠 <b>Wᴇʟᴄᴏᴍᴇ ᴛᴏ Aᴅᴍɪɴ Cᴏɴᴛʀᴏʟ Pᴀɴᴇʟ</b>", reply_markup=admin_menu())

# --- মেইন মেসেজ হ্যান্ডলার ---
@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    user_id = str(message.chat.id)
    text = message.text

    if not is_joined(message.chat.id) and text != "/start":
        start(message)
        return

    if text == "👤 Mʏ Aᴄᴄᴏᴜɴᴛ":
        user = db["users"][user_id]
        coins = user.get("coins", 0)
        refs = user.get("referrals", 0)
        bot.send_message(message.chat.id, f"👤 <b><u>Yᴏᴜʀ Aᴄᴄᴏᴜɴᴛ Dᴇᴛᴀɪʟs</u></b>\n\n🆔 <b>User ID:</b> <code>{user_id}</code>\n💰 <b>Balance:</b> <code>{coins} Taka</code>\n👥 <b>Total Referrals:</b> <code>{refs} Users</code>\n\n🏆 <b>Status:</b> <code>Premium User</code>")

    elif text == "🎁 Rᴇꜰᴇʀ & Eᴀʀɴ":
        bot_username = bot.get_me().username
        link = f"https://t.me/{bot_username}?start={user_id}"
        msg = (f"🎁 <b><u>Rᴇꜰᴇʀ & Eᴀʀɴ Sʏꜱᴛᴇᴍ</u></b>\n\n"
               f"🔗 <b>Yᴏᴜʀ Iɴᴠɪᴛᴇ Lɪɴᴋ:</b>\n{link}\n\n"
               f"👥 <b>Pᴇʀ Rᴇꜰᴇʀ:</b> <code>{REF_BONUS} Taka</code>\n"
               f"📊 <i>Sʜᴀʀᴇ ʏᴏᴜʀ ʟɪɴᴋ ᴛᴏ ᴇᴀʀɴ ʙᴀʟᴀɴᴄᴇ ᴀɴᴅ ʙᴜʏ sᴇʀᴠɪᴄᴇs!</i>")
        bot.send_message(message.chat.id, msg)

    elif text == "📜 Pʀɪᴄᴇ Iɴғᴏ":
        price_msg = (f"📜 <b><u>Oᴜʀ Sᴇʀᴠɪᴄᴇ Pʀɪᴄᴇ Lɪsᴛ</u></b>\n\n"
                     f"🔹 <b>100 Telegram Subs</b> = <code>{PRICE_TG} Taka</code>\n"
                     f"🔹 <b>100 YouTube Subs</b> = <code>{PRICE_YT} Taka</code>\n"
                     f"🔹 <b>100 FB Followers</b> = <code>{PRICE_FB} Taka</code>\n\n"
                     f"✅ <b>Minimum Order:</b> 100\n"
                     f"💰 <b>Minimum Deposit:</b> {MIN_DEPOSIT} Taka")
        bot.send_message(message.chat.id, price_msg)

    elif text == "🛠 Sᴜᴘᴘᴏʀᴛ":
        bot.send_message(message.chat.id, f"🛠 <b><u>Cᴏɴᴛᴀᴄᴛ Aᴅᴍɪɴ</u></b>\n\n<b>Iғ ʏᴏᴜ ʜᴀᴠᴇ ᴀɴʏ ɪssᴜᴇ, ᴍᴇssᴀɢᴇ ʜᴇʀᴇ:</b>\n🆔 <b>Username:</b> {SUPPORT_USER}")

    elif text == "💰 Dᴇᴘᴏsɪᴛ":
        dep_msg = (f"💳 <b><u>Dᴇᴘᴏsɪᴛ Mᴏɴᴇʏ (Bᴋᴀsʜ Manual)</u></b>\n\n"
                   f"1️⃣ <b>Send Money to:</b> <code>{BKASH_NUMBER}</code>\n"
                   f"2️⃣ <b>Minimum:</b> <code>{MIN_DEPOSIT} Taka</code>\n\n"
                   f"➡️ <b>Aғᴛᴇʀ sᴇɴᴅɪɴɢ, ᴇɴᴛᴇʀ ᴛʜᴇ ᴀᴍᴏᴜɴᴛ:</b>")
        bot.send_message(message.chat.id, dep_msg, reply_markup=cancel_keyboard())
        bot.register_next_step_handler(message, get_deposit_amount)

    elif text == "🚀 Gᴇᴛ Sᴇʀᴠɪᴄᴇꜱ":
        if db["users"][user_id].get("pending_order", False):
            bot.send_message(message.chat.id, "❌ <b>Yᴏᴜ ᴀʟʀᴇᴀᴅʏ ʜᴀᴠᴇ ᴀ ᴘᴇɴᴅɪɴɢ ᴏʀᴅᴇʀ!</b>\nᴘʟᴇᴀsᴇ ᴡᴀɪᴛ ᴜɴᴛɪʟ ɪᴛ's ᴀᴄᴄᴇᴘᴛᴇᴅ ᴏʀ ʀᴇᴊᴇᴄᴛᴇড.", reply_markup=main_menu())
            return
        bot.send_message(message.chat.id, "🚀 <b><u>Sᴇʟᴇᴄᴛ A Sᴇʀᴠɪᴄᴇ</u></b>\n\n<b>Cʜᴏᴏsᴇ ᴛʜᴇ ᴘʟᴀᴛғᴏʀᴍ ʏᴏᴜ ᴡᴀɴᴛ ᴛᴏ ʙᴏᴏsᴛ:</b>", reply_markup=service_menu())

    elif text == "🔵 Telegram Subscribers":
        start_order_flow(message, "tg")
    elif text == "🔴 YouTube Subscribers":
        start_order_flow(message, "yt")
    elif text == "🔵 Facebook Followers":
        start_order_flow(message, "fb")

    elif text == "🏠 Back to Main" or text == "❌ Cᴀɴᴄᴇʟ Oᴘᴇʀᴀᴛɪᴏɴ":
        bot.send_message(message.chat.id, "🏠 <b>Mᴀɪɴ Mᴇɴᴜ</b>", reply_markup=main_menu())

    if message.chat.id == ADMIN_ID:
        if text == "➕ Add Coins":
            msg = bot.send_message(ADMIN_ID, "🆔 Enter User ID to add Taka:")
            bot.register_next_step_handler(msg, process_add_id)
        elif text == "➖ Remove Coins":
            msg = bot.send_message(ADMIN_ID, "🆔 Enter User ID to remove Taka:")
            bot.register_next_step_handler(msg, process_rem_id)
        elif text == "🗑 Delete User":
            msg = bot.send_message(ADMIN_ID, "🆔 Enter User ID to delete:")
            bot.register_next_step_handler(msg, process_delete_user)
        elif text == "🧨 Reset All Data":
            msg = bot.send_message(ADMIN_ID, "⚠️ Type <b>CONFIRM</b> to reset all data:")
            bot.register_next_step_handler(msg, process_reset_all)
        elif text == "📊 Stats":
            bot.send_message(ADMIN_ID, f"📊 <b>Total Users:</b> {len(db['users'])}")

# --- ডিপোজিট লজিক ---
def get_deposit_amount(message):
    if message.text == "❌ Cᴀɴᴄᴇʟ Oᴘᴇʀᴀᴛɪᴏɴ":
        bot.send_message(message.chat.id, "🏠 <b>Oᴘᴇʀᴀᴛɪᴏɴ Cᴀɴᴄᴇʟʟᴇᴅ.</b>", reply_markup=main_menu())
        return
    if not message.text.isdigit():
        bot.send_message(message.chat.id, "❌ <b>Iɴᴠᴀʟɪᴅ Aᴍᴏᴜɴᴛ! Usᴇ ɴᴜᴍʙᴇʀs ᴏɴʟʏ.</b>", reply_markup=main_menu())
        return
    amount = int(message.text)
    if amount < MIN_DEPOSIT:
        bot.send_message(message.chat.id, f"❌ <b>Mɪɴɪᴍᴜᴍ ᴅᴇᴘᴏsɪᴛ ɪs {MIN_DEPOSIT} Taka.</b>", reply_markup=main_menu())
        return
    
    msg = bot.send_message(message.chat.id, "✅ <b>Nᴏᴡ sᴇɴᴅ ʏᴏᴜʀ Bkash TʀxID:</b>\n(Example: AKL4J5H6G7)", reply_markup=cancel_keyboard())
    bot.register_next_step_handler(msg, lambda m: submit_deposit(m, amount))

def submit_deposit(message, amount):
    if message.text == "❌ Cᴀɴᴄᴇʟ Oᴘᴇʀᴀᴛɪᴏɴ":
        bot.send_message(message.chat.id, "🏠 <b>Oᴘᴇʀᴀᴛɪᴏɴ Cᴀɴᴄᴇʟʟᴇᴅ.</b>", reply_markup=main_menu())
        return
    
    trx_id = message.text.strip()
    if not is_valid_trx(trx_id):
        bot.send_message(message.chat.id, "❌ <b>ভুল ট্রানজেকশন আইডি!</b>\nসঠিক ট্রানজেকশন আইডি ১০ অক্ষরের হয়। আবার চেষ্টা করুন।", reply_markup=main_menu())
        return

    user_id = str(message.chat.id)
    bot.send_message(message.chat.id, "⏳ <b>Dᴇᴘᴏsɪᴛ Pᴇɴᴅɪɴɢ!</b>\n<b>Wᴀɪᴛ ғᴏʀ ᴀᴅᴍɪɴ ᴀᴘᴘʀᴏᴠᴀʟ.</b>", reply_markup=main_menu())
    
    adm_markup = types.InlineKeyboardMarkup()
    adm_markup.add(types.InlineKeyboardButton("✅ Accept", callback_data=f"dep_acc:{user_id}:{amount}"),
                   types.InlineKeyboardButton("❌ Reject", callback_data=f"dep_rej:{user_id}"))
    
    bot.send_message(ADMIN_ID, f"📥 <b><u>Nᴇᴡ Dᴇᴘᴏsɪᴛ Rᴇǫᴜᴇsᴛ</u></b>\n\n👤 <b>User:</b> {message.from_user.first_name}\n🆔 <b>ID:</b> <code>{user_id}</code>\n💰 <b>Amount:</b> {amount} Taka\n🔑 <b>TrxID:</b> <code>{trx_id}</code>", reply_markup=adm_markup)

# --- অর্ডার প্রসেস ---
def start_order_flow(message, srv_type):
    user_id = str(message.chat.id)
    if db["users"][user_id].get("pending_order", False):
        bot.send_message(message.chat.id, "❌ <b>Yᴏᴜ ᴀʟʀᴇᴀᴅʏ ʜᴀᴠᴇ ᴀ ᴘᴇɴᴅɪɴɢ ᴏʀᴅᴇʀ!</b>", reply_markup=main_menu())
        return
    db["users"][user_id]["temp_type"] = srv_type
    save_data(db)
    msg = bot.send_message(message.chat.id, f"❯ <b>Pᴀsᴛᴇ ʏᴏᴜʀ {srv_type.upper()} Lɪɴᴋ:</b>", reply_markup=cancel_keyboard())
    bot.register_next_step_handler(msg, get_link)

def get_link(message):
    user_id = str(message.chat.id)
    if message.text == "❌ Cᴀɴᴄᴇʟ Oᴘᴇʀᴀᴛɪᴏɴ":
        bot.send_message(message.chat.id, "🏠 <b>Oᴘᴇʀᴀᴛɪᴏɴ Cᴀɴᴄᴇʟʟᴇᴅ.</b>", reply_markup=main_menu())
        return
    
    srv_type = db["users"][user_id]["temp_type"]
    link = message.text.strip()

    if not is_valid_link(link, srv_type):
        bot.send_message(message.chat.id, f"❌ <b>ভুল লিঙ্ক!</b>\nদয়া করে সঠিক {srv_type.upper()} লিঙ্ক দিন।", reply_markup=main_menu())
        return

    db["users"][user_id]["temp_link"] = link
    save_data(db)
    bot.send_message(message.chat.id, "❯ <b>Eɴᴛᴇʀ Qᴜᴀɴᴛɪᴛʏ (Mɪɴ 100):</b>", reply_markup=cancel_keyboard())
    bot.register_next_step_handler(message, get_quantity)

def get_quantity(message):
    if message.text == "❌ Cᴀɴᴄᴇʟ Oᴘᴇʀᴀᴛɪᴏɴ":
        bot.send_message(message.chat.id, "🏠 <b>Oᴘᴇʀᴀᴛɪᴏɴ Cᴀɴᴄᴇʟʟᴇᴅ.</b>", reply_markup=main_menu())
        return
    user_id = str(message.chat.id)
    
    if db["users"][user_id].get("pending_order", False):
        bot.send_message(message.chat.id, "❌ <b>Yᴏᴜ ᴀʟʀᴇᴀᴅʏ ʜᴀᴠᴇ ᴀ ᴘᴇɴᴅɪɴɢ ᴏʀᴅᴇʀ!</b>", reply_markup=main_menu())
        return

    if not message.text.isdigit():
        bot.send_message(message.chat.id, "⚠️ <b>Eɴᴛᴇʀ ᴀ ᴠᴀʟɪᴅ ɴᴜᴍʙᴇʀ!</b>", reply_markup=main_menu())
        return
    
    qty = int(message.text)
    user_coins = db["users"][user_id]["coins"]
    srv_type = db["users"][user_id]["temp_type"]

    rate = PRICE_TG if srv_type == "tg" else (PRICE_YT if srv_type == "yt" else PRICE_FB)
    total_cost = (qty / 100) * rate

    if qty < 100:
        bot.send_message(message.chat.id, "❌ <b>Mɪɴɪᴍᴜᴍ ᴏʀᴅᴇʀ 100!</b>", reply_markup=main_menu())
    elif total_cost > user_coins:
        bot.send_message(message.chat.id, f"❌ <b>Iɴsᴜғғɪᴄɪᴇɴᴛ Bᴀʟᴀɴᴄᴇ! Nᴇᴇᴅ {total_cost} Taka.</b>", reply_markup=main_menu())
    else:
        db["users"][user_id]["coins"] -= total_cost
        db["users"][user_id]["pending_order"] = True 
        link = db["users"][user_id]["temp_link"]
        save_data(db)
        
        bot.send_message(message.chat.id, f"✅ <b>Oʀᴅᴇʀ Pʟᴀᴄᴇᴅ!</b>\n\n📊 <b>Service:</b> {srv_type.upper()}\n💰 <b>Cost:</b> {total_cost} Taka\n⏳ <i>Wᴀɪᴛ ғᴏʀ ᴀᴅᴍɪɴ ᴀᴘᴘʀᴏᴠᴀʟ.</i>", reply_markup=main_menu())
        
        admin_markup = types.InlineKeyboardMarkup()
        admin_markup.add(types.InlineKeyboardButton("✅ Complete", callback_data=f"ord_acc:{user_id}:{qty}:{srv_type}"),
                         types.InlineKeyboardButton("❌ Reject & Refund", callback_data=f"ord_rej:{user_id}:{total_cost}"))
        bot.send_message(ADMIN_ID, f"📥 <b><u>Nᴇᴡ Oʀᴅᴇʀ Rᴇǫᴜᴇsᴛ</u></b>\n\n👤 <b>User:</b> {message.from_user.first_name}\n🆔 <b>ID:</b> <code>{user_id}</code>\n🔗 <b>Link:</b> {link}\n📊 <b>Qty:</b> {qty}\n💰 <b>Type:</b> {srv_type.upper()}", reply_markup=admin_markup)

# --- কলব্যাক হ্যান্ডলার ---
@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    if call.data == "check_join":
        if is_joined(call.message.chat.id):
            bot.delete_message(call.message.chat.id, call.message.message_id)
            start(call.message)
        else:
            bot.answer_callback_query(call.id, "❌ Yᴏᴜ ʜᴀᴠᴇɴ'ᴛ ᴊᴏɪɴᴇᴅ ʏᴇᴛ!", show_alert=True)

    elif call.data.startswith("dep_acc"):
        _, tid, amt = call.data.split(":")
        db["users"][tid]["coins"] += int(amt)
        save_data(db)
        bot.edit_message_text(f"✅ Deposit Approved for {tid}", ADMIN_ID, call.message.message_id)
        bot.send_message(tid, f"✅ <b>Dᴇᴘᴏsɪᴛ Aᴘᴘʀᴏᴠᴇᴅ!</b>\n<code>{amt}</code> <b>Taka added to your balance.</b>")

    elif call.data.startswith("dep_rej"):
        tid = call.data.split(":")[1]
        bot.edit_message_text(f"❌ Deposit Rejected for {tid}", ADMIN_ID, call.message.message_id)
        bot.send_message(tid, "❌ <b>Yᴏᴜʀ ᴅᴇᴘᴏsɪᴛ ʀᴇǫᴜᴇsᴛ ᴡᴀs ʀᴇᴊᴇᴄᴛᴇᴅ. Cᴏɴᴛᴀᴄᴛ sᴜᴘᴘᴏʀᴛ.</b>")

    elif call.data.startswith("ord_acc"):
        _, tid, qty, srv = call.data.split(":")
        db["users"][tid]["pending_order"] = False 
        save_data(db)
        bot.edit_message_text(f"✅ Order Marked as Done!", ADMIN_ID, call.message.message_id)
        bot.send_message(tid, f"🥳 <b>Yᴏᴜʀ ᴏʀᴅᴇʀ ғᴏʀ {qty} {srv.upper()} ɪs ɴᴏᴡ ᴄᴏᴍᴘʟᴇᴛᴇᴅ!</b>")

    elif call.data.startswith("ord_rej"):
        _, tid, cost = call.data.split(":")
        db["users"][tid]["coins"] += float(cost)
        db["users"][tid]["pending_order"] = False 
        save_data(db)
        bot.edit_message_text(f"❌ Order Rejected & Refunded!", ADMIN_ID, call.message.message_id)
        bot.send_message(tid, f"❌ <b>Yᴏᴜʀ ᴏʀᴅᴇʀ ᴡᴀs ʀᴇᴊᴇᴄᴛᴇᴅ.</b>\n<code>{cost}</code> <b>Taka refunded.</b>")

# --- অ্যাডমিন ফাংশনালিটি ---
def process_delete_user(message):
    target_id = message.text
    if target_id in db["users"]:
        del db["users"][target_id]
        save_data(db)
        bot.send_message(ADMIN_ID, f"✅ User {target_id} deleted!")
    else: bot.send_message(ADMIN_ID, "❌ Not found!")

def process_reset_all(message):
    if message.text == "CONFIRM":
        db["users"] = {}
        save_data(db)
        bot.send_message(ADMIN_ID, "🧨 Database Reset!")
    else: bot.send_message(ADMIN_ID, "❌ Cancelled.")

def process_add_id(message):
    target_id = message.text
    if target_id in db["users"]:
        msg = bot.send_message(ADMIN_ID, "💰 Amount to add:")
        bot.register_next_step_handler(msg, lambda m: process_add_final(m, target_id))
    else: bot.send_message(ADMIN_ID, "❌ Not found!")

def process_add_final(message, target_id):
    if message.text.isdigit():
        db["users"][target_id]["coins"] += int(message.text)
        save_data(db)
        bot.send_message(ADMIN_ID, "✅ Success!")
        bot.send_message(target_id, f"💰 <b>Aᴅᴍɪɴ ᴀᴅᴅᴇᴅ {message.text} Taka ᴛᴏ ʏᴏᴜʀ ʙᴀʟᴀɴᴄᴇ!</b>")
    else: bot.send_message(ADMIN_ID, "❌ Invalid.")

def process_rem_id(message):
    target_id = message.text
    if target_id in db["users"]:
        msg = bot.send_message(ADMIN_ID, "💰 Amount to remove:")
        bot.register_next_step_handler(msg, lambda m: process_rem_final(m, target_id))
    else: bot.send_message(ADMIN_ID, "❌ Not found!")

def process_rem_final(message, target_id):
    if message.text.isdigit():
        db["users"][target_id]["coins"] = max(0, db["users"][target_id]["coins"] - int(message.text))
        save_data(db)
        bot.send_message(ADMIN_ID, "✅ Success!")
    else: bot.send_message(ADMIN_ID, "❌ Invalid.")

# --- Render Deployment Logic ---
def run_flask():
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

if __name__ == "__main__":
    print("Bot is starting...")
    # Flask সার্ভারকে আলাদা থ্রেডে চালানো যাতে রেন্ডার কানেকশন পায়
    threading.Thread(target=run_flask).start()
    
    # টেলিগ্রাম বটের মেইন লুপ
    bot.infinity_polling()