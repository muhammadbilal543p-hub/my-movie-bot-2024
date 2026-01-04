import sqlite3
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# 1. اپنا ٹوکن اور ٹیلی گرام ID یہاں ڈالیں
TOKEN = '7996884159:AAFq8HP3Zs-pBsNRmqOUR93Tjb8WykyiqP4'
ADMIN_ID = 8208921286  # @userinfobot سے اپنی ID لے کر یہاں لکھیں

# ڈیٹا بیس سیٹ اپ
def init_db():
    conn = sqlite3.connect('movies.db')
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS movies (name TEXT PRIMARY KEY, link TEXT)')
    conn.commit()
    conn.close()

logging.basicConfig(format='%(asctime)s - %(levelname)s - %(message)s', level=logging.INFO)

# /start کمانڈ کا ڈیزائن
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_name = update.effective_user.first_name
    welcome_text = (
        f"👋 *Welcome, {user_name}*\n\n"
        "🎬 *ULTIMATE MOVIE SEARCH BOT*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🔍 Type movie name to get link\n"
        "📢 Updates: @YourChannel\n"
        "━━━━━━━━━━━━━━━━━━━━"
    )
    keyboard = [[InlineKeyboardButton("📢 Join Channel", url='https://t.me/moviesworld09k')]]
    
    # ایک خوبصورت پوسٹر امیج (آپ لنک بدل سکتے ہیں)
    poster = "https://images.unsplash.com/photo-1536440136628-849c177e76a1?q=80&w=1000"
    await update.message.reply_photo(photo=poster, caption=welcome_text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='Markdown')

# نئی مووی ایڈ کرنے کی کمانڈ (صرف آپ کے لیے)
# طریقہ: /add Joker https://t.me/link
async def add_movie(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Unauthorized!")
        return
    try:
        name = context.args[0].lower()
        link = context.args[1]
        conn = sqlite3.connect('movies.db')
        cursor = conn.cursor()
        cursor.execute('INSERT OR REPLACE INTO movies VALUES (?, ?)', (name, link))
        conn.commit()
        conn.close()
        await update.message.reply_text(f"✅ *Added:* {name}\n🔗 *Link:* {link}", parse_mode='Markdown')
    except:
        await update.message.reply_text("❌ Use format: `/add MovieName Link`", parse_mode='Markdown')

# مووی سرچ کرنے کا فنکشن
async def search_movie(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text.lower()
    conn = sqlite3.connect('movies.db')
    cursor = conn.cursor()
    cursor.execute('SELECT link FROM movies WHERE name=?', (query,))
    result = cursor.fetchone()
    conn.close()
    
    if result:
        res_text = f"🔍 *Results for:* {query.upper()}\n━━━━━━━━━━━━━━━━━━━━\n✅ Status: Available"
        keyboard = [[InlineKeyboardButton("📥 Download Now", url=result[0])]]
        await update.message.reply_text(res_text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='Markdown')
    else:
        await update.message.reply_text("❌ Movie not found in our database.")

if __name__ == '__main__':
    init_db()
    print("Bot is starting on Cloud...")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("add", add_movie))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), search_movie))
    app.run_polling()
