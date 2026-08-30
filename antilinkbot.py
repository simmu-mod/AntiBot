import logging
import re
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from flask import Flask
import threading
import asyncio

# Flask Server for Render Uptime (Anti-Sleep)
app_web = Flask('')

@app_web.route('/')
def home():
    return "Anti-Link Bot is alive and running!"

@app_web.route('/register')
def register():
    return "OK", 200

def run_web():
    app_web.run(host='0.0.0.0', port=10000)

TOKEN = "8921783814:AAHx6Z4gWzp0yXtmfSZLOPYNrtkb9BDCUQA"
CHANNEL_USERNAME = "@PointerLoader"  # Aapka channel username

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# Helper function to check if user joined the channel
async def is_user_member(bot, user_id):
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_USERNAME, user_id=user_id)
        if member.status in ["member", "administrator", "creator"]:
            return True
    except Exception:
        pass
    return False

# Start command with Force Subscribe
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    bot = context.bot
    
    # Check if user has joined the channel
    is_member = await is_user_member(bot, user_id)
    
    if not is_member:
        keyboard = [
            [InlineKeyboardButton("📢 Join Channel", url=f"https://t.me/PointerLoader".replace('@', ''))],
            [InlineKeyboardButton("🔄 Check Membership", callback_data="check_join")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            "❌ *You have not joined our channel yet!*\n\nPlease join our channel first to use this bot.",
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )
        return

    await update.message.reply_text(
        "🛡️ *Anti-Link Bot Activated!*\n\nAdd me as an admin in your group/channel with 'Delete Messages' permission, and I will block all links automatically.",
        parse_mode="Markdown"
    )

# Callback handler for checking join status via button (Optional extension or just re-run start)
async def check_join_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    bot = context.bot
    
    is_member = await is_user_member(bot, user_id)
    if is_member:
        await query.message.edit_text("✅ *Thank you for joining!* Now you can use the bot. Send /start again.", parse_mode="Markdown")
    else:
        await query.answer("❌ You still haven't joined the channel!", show_alert=True)

# Anti-Link Handler
async def check_links(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    if not message or not message.text:
        return
    
    chat = update.effective_chat
    user = update.effective_user

    # Agar private chat hai toh links delete nahi honge (sirf Group/Channel ke liye)
    if chat.type == "private":
        return

    # Check karein ki user group ka Admin toh nahi hai
    try:
        member = await chat.get_member(user.id)
        if member.status in ["administrator", "creator"]:
            return  # Admin ke links delete nahi honge
    except Exception:
        pass

    # Link detect karne ka pattern (HTTP, HTTPS, www, ya Telegram links jaise t.me)
    link_pattern = r"(https?://\S+|www\.\S+|t\.me/\S+)"

    if re.search(link_pattern, message.text):
        try:
            # Link milte hi message delete kar do
            await message.delete()
            
            # Warning message bhejna
            warn_msg = await chat.send_message(f"⚠️ Hey {user.mention_html()}, links are not allowed here!", parse_mode="HTML")
            
            # 5 second baad warning message bhi apne aap gayab ho jaye
            await asyncio.sleep(5)
            await warn_msg.delete()
        except Exception as e:
            print(f"Failed to delete link: {e}")

def main():
    # Flask server background thread start karein
    t = threading.Thread(target=run_web)
    t.daemon = True
    t.start()

    app = Application.builder().token(TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    from telegram.ext import CallbackQueryHandler
    app.add_handler(CallbackQueryHandler(check_join_callback, pattern="check_join"))
    
    # Text messages ko monitor karne ke liye handler
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, check_links))
    
    print("🛡️ Anti-Link Bot Started!")
    app.run_polling()

if __name__ == "__main__":
    main()
    
