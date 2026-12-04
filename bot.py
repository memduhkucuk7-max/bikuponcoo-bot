import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# Loglama ayarları
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Token ve Kanal URL'si Render ortam değişkenlerinden alınacak
BOT_TOKEN = os.environ.get("BOT_TOKEN")
KANAL_URL = "https://t.me/bikuponcoo"

# Kategoriler ve kuponlar (senin verdiğin liste)
KATEGORILER = {
    "yemek": {
        "isim": "🍔 Yemek",
        "kuponlar": [
            "1) YS I Yemek'te Geçerli 450 TL'ye 400 TL İndirim I Seçili Restoranlarda Geçerli",
            "2) Trendyol I Yemek'te 550TL/400TL İndirim",
            "3) Trendyol I Getir I Yemek'te 200 TL AltLimitsiz İndirim",
            "4) Trendyol I Yemek'te 800TL/400TL İndirim",
            "5) Migros I Yemek'te 500TL/300 TL İndirim",
            "6) Migros I Yemek'te 600TL/400TL İndirim",
        ],
    },
    "market": {
        "isim": "🛒 Market",
        "kuponlar": [
            "1) YS I Market veya Mahalle'de 500 TL'ye 300 TL İndirim",
            "2) TY I Market'te Geçerli Flaş İndirimler",
            "3) MG I Hemen'de geçerli 600 TL'ye 300 TL İndirim",
            "4) MG I MONEY I Hemen'de geçerli 600'ye 200 TL İndirim",
            "5) MG I Sanalmarket'te geçerli 1250 TL'ye 300 TL İndirim",
            "6) MG I MONEY I Sanalmarket'te geçerli 1250 TL'ye 300 TL İndirim",
        ],
    },
    "sinema": {"isim": "🎬 Sinema", "kuponlar": ["1) Sinema Bileti I 1+1 Kupon Kodu"]},
    "kahve": {"isim": "☕ Kahve", "kuponlar": ["1) Kahve Dünyası I %50 İndirim Kuponu"]},
    "ulasim": {"isim": "🚕 Ulaşım", "kuponlar": ["1) UBER I Yolculuğunuzda 450 TL İndirim"]},
    "yakit": {"isim": "⛽ Yakıt", "kuponlar": ["1) Shell I 75 TL Yakıt Puanı"]},
    "muzik": {"isim": "🎵 Müzik", "kuponlar": ["1) Spotify I 4 Aylık Premium Üyeliği"]},
    "platform": {"isim": "📺 Platform", "kuponlar": ["1) Exxen I 3 Aylık Reklamsız Eğlence Paketi Üyeliği"]},
    "spor": {"isim": "⚽ Spor", "kuponlar": ["1) S Sport Plus I 1 Aylık Üyelik Kodu"]},
}

def ana_menu():
    klavye = [
        [InlineKeyboardButton("🍔 Yemek", callback_data="kat_yemek"),
         InlineKeyboardButton("🛒 Market", callback_data="kat_market"),
         InlineKeyboardButton("🎬 Sinema", callback_data="kat_sinema")],
        [InlineKeyboardButton("☕ Kahve", callback_data="kat_kahve"),
         InlineKeyboardButton("🚕 Ulaşım", callback_data="kat_ulasim"),
         InlineKeyboardButton("⛽ Yakıt", callback_data="kat_yakit")],
        [InlineKeyboardButton("🎵 Müzik", callback_data="kat_muzik"),
         InlineKeyboardButton("📺 Platform", callback_data="kat_platform"),
         InlineKeyboardButton("⚽ Spor", callback_data="kat_spor")],
    ]
    return InlineKeyboardMarkup(klavye)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Hoşgeldiniz 👋\n\nLütfen indirim almak istediğiniz kategoriyi seçin:",
        reply_markup=ana_menu(),
    )

async def kategori_sec(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    kat_key = query.data.replace("kat_", "")
    kat = KATEGORILER.get(kat_key)
    if not kat:
        return
    klavye = []
    for kupon in kat["kuponlar"]:
        klavye.append([InlineKeyboardButton(kupon, callback_data="noop")])
        klavye.append([InlineKeyboardButton("👉 TIKLA", url=KANAL_URL)])
    klavye.append([InlineKeyboardButton("🔙 Ana Menü", callback_data="ana_menu")])
    await query.edit_message_text(
        f"{kat['isim']} kategorisindeki güncel kuponlar:\n\nAşağıdaki kuponun altındaki TIKLA butonuna basarak kanalımıza ulaşabilirsiniz.",
        reply_markup=InlineKeyboardMarkup(klavye),
    )

async def ana_menu_don(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "Hoşgeldiniz 👋\n\nLütfen indirim almak istediğiniz kategoriyi seçin:",
        reply_markup=ana_menu(),
    )

async def noop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()

# Sağlık kontrolü için basit web sunucusu (Render'ın uyumasını engellemek için UptimeRobot buraya ping atacak)
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading

class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

def run_health_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthCheckHandler)
    server.serve_forever()

def main():
    # Sağlık sunucusunu ayrı bir thread'de başlat
    threading.Thread(target=run_health_server, daemon=True).start()
    
    # Bot uygulamasını oluştur
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(kategori_sec, pattern="^kat_"))
    app.add_handler(CallbackQueryHandler(ana_menu_don, pattern="^ana_menu$"))
    app.add_handler(CallbackQueryHandler(noop, pattern="^noop$"))
    
    # Render için WEBHOOK modunda çalıştır
    PORT = int(os.environ.get("PORT", 10000))
    RENDER_EXTERNAL_URL = os.environ.get("RENDER_EXTERNAL_URL")
    
    if RENDER_EXTERNAL_URL:
        # Render ortamında Webhook ile çalıştır
        webhook_url = f"{RENDER_EXTERNAL_URL}/{BOT_TOKEN}"
        logger.info(f"Webhook modunda başlatılıyor: {webhook_url}")
        app.run_webhook(
            listen="0.0.0.0",
            port=PORT,
            url_path=BOT_TOKEN,
            webhook_url=webhook_url,
            drop_pending_updates=True
        )
    else:
        # Yerel test için Polling
        logger.info("Polling modunda başlatılıyor (yerel test).")
        app.run_polling()

if __name__ == "__main__":
    main()
