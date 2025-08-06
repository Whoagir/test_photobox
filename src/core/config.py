import os
from dotenv import load_dotenv
from src.services.providers.email_provider import EmailProvider
from src.services.providers.sms_provider import SmsProvider
from src.services.providers.telegram_provider import TelegramProvider

# Загружаем переменные из .env файла
load_dotenv()

def get_providers():
    """
    Инициализирует и возвращает словарь с доступными провайдерами уведомлений.
    Конфигурация загружается из переменных окружения.
    """
    providers = {}

    # Email провайдер (SendGrid)
    if os.getenv("SENDGRID_API_KEY") and os.getenv("SENDGRID_FROM_EMAIL"):
        providers["email"] = EmailProvider({
            "api_key": os.getenv("SENDGRID_API_KEY"),
            "from_email": os.getenv("SENDGRID_FROM_EMAIL")
        })

    # Telegram провайдер
    if os.getenv("TELEGRAM_BOT_TOKEN"):
        providers["telegram"] = TelegramProvider({
            "bot_token": os.getenv("TELEGRAM_BOT_TOKEN")
        })

    # SMS провайдер (Мок)
    # Для реального провайдера здесь была бы похожая логика с os.getenv
    providers["sms"] = SmsProvider({})
    
    return providers
