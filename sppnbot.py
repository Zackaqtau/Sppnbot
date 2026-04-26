#!/usr/bin/env python3
"""
SPPNbot — Telegram бот для поиска значений в Google Sheets
Использование: напиши боту "e1 205 35"
Бот найдёт значения для индексов 205 и 35 на листе e1 и вернёт разницу.
"""

import logging
import gspread
from google.oauth2.service_account import Credentials
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes

# ============================================================
# НАСТРОЙКИ — ИЗМЕНИ ЭТИ ЗНАЧЕНИЯ
# ============================================================

TELEGRAM_BOT_TOKEN = "ВАШ_ТОКЕН_БОТА"  # Токен от @BotFather

GOOGLE_SHEET_ID = "1ochTvDecMZOGQpsZdVFEtC1r_IGmABjFH767nZrZAXQ"

# Путь к JSON файлу сервисного аккаунта Google
SERVICE_ACCOUNT_FILE = "service_account.json"

# Доступные листы
AVAILABLE_SHEETS = ["e1", "e2", "e3", "e4"]

# ============================================================

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Подключение к Google Sheets
SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]
creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
gc = gspread.authorize(creds)


def get_value_from_sheet(sheet_name: str, index: int) -> float | None:
    """Ищет значение в колонке B по индексу в колонке A."""
    try:
        spreadsheet = gc.open_by_key(GOOGLE_SHEET_ID)
        worksheet = spreadsheet.worksheet(sheet_name)
        
        # Получаем все значения колонок A и B
        col_a = worksheet.col_values(1)  # Колонка A
        col_b = worksheet.col_values(2)  # Колонка B
        
        # Ищем нужный индекс
        for i, val in enumerate(col_a):
            try:
                if float(val) == float(index):
                    if i < len(col_b):
                        return float(col_b[i])
            except (ValueError, TypeError):
                continue
        return None
    except Exception as e:
        logger.error(f"Ошибка при чтении Google Sheets: {e}")
        return None


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает входящие сообщения."""
    text = update.message.text.strip()
    chat_id = update.message.chat_id

    # Парсим сообщение
    parts = text.split()

    if len(parts) != 3:
        await update.message.reply_text(
            "❌ Неверный формат.\n\nИспользуй: ИмяЛиста Индекс1 Индекс2\n\nПример: e1 205 35"
        )
        return

    sheet_name = parts[0].lower()
    
    # Проверяем числа
    try:
        key1 = int(parts[1])
        key2 = int(parts[2])
    except ValueError:
        await update.message.reply_text(
            "❌ Значения должны быть числами.\n\nПример: e1 205 35"
        )
        return

    # Проверяем лист
    if sheet_name not in AVAILABLE_SHEETS:
        await update.message.reply_text(
            f"❌ Неизвестный лист.\n\nДоступны: {', '.join(AVAILABLE_SHEETS)}"
        )
        return

    # Ищем значения в Google Sheets
    await update.message.reply_text("⏳ Ищу данные...")

    val1 = get_value_from_sheet(sheet_name, key1)
    val2 = get_value_from_sheet(sheet_name, key2)

    if val1 is None:
        await update.message.reply_text(
            f"❌ Индекс {key1} не найден на листе {sheet_name}."
        )
        return

    if val2 is None:
        await update.message.reply_text(
            f"❌ Индекс {key2} не найден на листе {sheet_name}."
        )
        return

    result = val1 - val2

    await update.message.reply_text(
        f"📊 Лист: {sheet_name}\n\n"
        f"🔑 Индекс {key1} → {val1}\n"
        f"🔑 Индекс {key2} → {val2}\n\n"
        f"✅ Результат: {result}"
    )


def main():
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    logger.info("Бот запущен!")
    app.run_polling()


if __name__ == "__main__":
    main()
