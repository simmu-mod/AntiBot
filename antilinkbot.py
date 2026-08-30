import logging
import re
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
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

TOKEN = "8921783814:AAFSd3YRVxQ0ql8d5lf4oo25sVWHGDahfOI"
CHANNEL_USERNAME = "@PointerLoader"  # Aapka channel username

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# Helper function to check channel membership
async def is_user_member(bot, user_id):
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_USERNAME, user_id=user_id)
        if member.status in ["member", "administrator", "creator"]:
            return True
    except Exception as e:
        print(f"Error checking membership: {e}")
    return False

# Start command with Channel Force-Subscribe
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    bot = context.bot
    
    is_member = await is_user_member(bot, user_id)
    
    if not is_member:
        keyboard = [
            [InlineKeyboardButton("📢 Join Channel", url="https://t.me/PointerLoader")],
            [InlineKeyboardButton("🔄 Check Membership", callback_data="check_join")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            "🚀 *To use this bot, you must join our channel:* https://t.me/PointerLoader",
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )
        return

    await update.message.reply_text(
        "🛡️ *Anti-Link Bot Activated!*\n\nAdd me as an admin in your group or channel with 'Delete Messages' permission, and I will block all links automatically.",
        parse_mode="Markdown"
    )

# Callback handler for membership check button
async def check_join_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    bot = context.bot
    
    is_member = await is_user_member(bot, user_id)
    if is_member:
        try:
            await query.message.edit_text("✅ *Thank you for joining!* Now send /start again.", parse_mode="Markdown")
        except Exception:
            await query.message.reply_text("✅ *Thank you for joining!* Now send /start again.", parse_mode="Markdown")
    else:
        await query.answer("❌ You still haven't joined the channel!", show_alert=True)

# Universal Link Deletion Handler
async def check_links(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message or update.channel_post
    if not message:
        return
    
    text = message.text or message.caption
    if not text:
        return
    
    chat = update.effective_chat
    user = update.effective_user

    # Private chat mein links delete nahi honge
    if chat.type == "private":
        return

    # Agar sender group ka admin ya creator hai, toh delete nahi hoga
    if user:
        try:
            member = await chat.get_member(user.id)
            if member.status in ["administrator", "creator"]:
                return
        except Exception:
            pass

    # Link detection pattern (http, https, www, t.me)
    link_pattern = r"(https?://\S+|www\.\S+|t\.me/\S+)"

    if re.search(link_pattern, text):
        try:
            await message.delete()
            if user:
                warn_msg = await chat.send_message(f"⚠️ Hey {user.mention_html()}, links are not allowed here!", parse_mode="HTML")
                await asyncio.sleep(4)
                await warn_msg.delete()
        except Exception as e:
            print(f"Failed to delete link: {e}")

def main():
    t = threading.Thread(target=run_web)
    t.daemon = True
    t.start()

    app = Application.builder().token(TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(check_join_callback, pattern="check_join"))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, check_links))
    
    print("🛡️ Bot Started Successfully!")
    app.run_polling()

if __name__ == "__main__":
    main()
    
