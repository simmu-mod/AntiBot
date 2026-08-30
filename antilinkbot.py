import logging
import re
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from flask import Flask
import threading
import asyncio

# Flask Server for Render Uptime (Anti-Sleep)
app_web = Flask('')

@app_web.route('/')
def home():
    return "Universal Anti-Link Bot is alive and running!"

@app_web.route('/register')
def register():
    return "OK", 200

def run_web():
    app_web.run(host='0.0.0.0', port=10000)

TOKEN = "8921783814:AAFSd3YRVxQ0q18d51f4oo25sVWHGDahf0I"

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🛡️ *Universal Anti-Link Bot is Active!*\n\nAdd me as an admin in any Group or Channel with 'Delete Messages' permission, and I will block all links automatically.",
        parse_mode="Markdown"
    )

async def check_links(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Group message, group media caption, ya Channel post sabhi ko pakadega
    message = update.message or update.channel_post
    if not message:
        return
    
    text = message.text or message.caption
    if not text:
        return
    
    chat = update.effective_chat
    user = update.effective_user

    # Private chat mein delete nahi karega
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

    # Link detect karne ka regular expression pattern (http, https, www, t.me)
    link_pattern = r"(https?://\S+|www\.\S+|t\.me/\S+)"

    if re.search(link_pattern, text):
        try:
            # Turant message delete kar do
            await message.delete()
            
            # Agar group mein hai toh warning bhejo (Channel mein user None hota hai)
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
    
    # Groups aur Channels dono ke sabhi messages/posts ko monitor karega
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, check_links))
    
    print("🛡️ Universal Anti-Link Bot Started!")
    app.run_polling()

if __name__ == "__main__":
    main()
    
