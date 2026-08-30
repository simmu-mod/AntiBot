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
    return "Anti-Link Bot is alive and running!"

@app_web.route('/register')
def register():
    return "OK", 200

def run_web():
    app_web.run(host='0.0.0.0', port=10000)

TOKEN = "8921783814:AAFSd3YRVxQ0ql8d5lf4oo25sVWHGDahfOI"

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# Start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🛡️ *Anti-Link Bot is Active!*\n\nAdd me as an admin in any group or channel with 'Delete Messages' permission, and I will instantly delete all links.",
        parse_mode="Markdown"
    )

# Universal Link Cleaner Handler (Works in Groups & Channels where bot is admin)
async def check_links(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Support both group messages and channel posts
    message = update.message or update.channel_post
    if not message or not message.text:
        return
    
    chat = update.effective_chat
    user = update.effective_user

    # Agar private chat hai toh links delete nahi honge
    if chat.type == "private":
        return

    # Agar user chat ka admin ya creator hai, toh uske links delete nahi honge (optional)
    if user:
        try:
            member = await chat.get_member(user.id)
            if member.status in ["administrator", "creator"]:
                return
        except Exception:
            pass

    # Link detection pattern (HTTP, HTTPS, www, t.me links)
    link_pattern = r"(https?://\S+|www\.\S+|t\.me/\S+)"

    if re.search(link_pattern, message.text):
        try:
            # Turant message delete karein
            await message.delete()
            
            # Agar user available hai toh warning bhejein (Channel posts ke liye user None ho sakta hai)
            if user:
                warn_msg = await chat.send_message(f"⚠️ Hey {user.mention_html()}, links are not allowed here!", parse_mode="HTML")
                await asyncio.sleep(4)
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
    
    # Text messages (Groups ke liye) aur Channel Posts dono ko monitor karega
    app.add_handler(MessageHandler((filters.TEXT | filters.COMMAND) & ~filters.COMMAND, check_links))
    app.add_handler(MessageHandler(filters.UpdateType.CHANNEL_POST, check_links))
    
    print("🛡️ Universal Anti-Link Bot Started!")
    app.run_polling()

if __name__ == "__main__":
    main()
    
