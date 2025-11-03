"""Основной файл Telegram-бота финансового консультанта."""
import asyncio
import logging
import os
from typing import Dict

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message
from dotenv import load_dotenv
from openai import OpenAI

# Загружаем переменные из .env (файл должен быть в корне проекта)
load_dotenv()

# Получаем переменные окружения и очищаем от пробелов/кавычек
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip().strip('"').strip("'")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip().strip('"').strip("'")
ASSISTANT_ID = os.getenv("ASSISTANT_ID", "").strip().strip('"').strip("'")

# Проверяем, что все необходимые переменные заданы
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не найден в .env файле")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY не найден в .env файле")
if not ASSISTANT_ID:
    raise ValueError("ASSISTANT_ID не найден в .env файле")

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

def get_openai_client() -> OpenAI:
    """
    Создает новый OpenAI клиент при каждом вызове.
    Это гарантирует, что клиент всегда использует актуальный API ключ.
    """
    return OpenAI(api_key=OPENAI_API_KEY)

# Словарь для хранения thread_id для каждого пользователя
user_threads: Dict[int, str] = {}

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


async def get_or_create_thread(user_id: int) -> str:
    """
    Получает существующий thread для пользователя или создает новый.
    
    Args:
        user_id: ID пользователя Telegram
        
    Returns:
        thread_id: ID thread в OpenAI
    """
    if user_id not in user_threads:
        logger.info(f"Создание нового thread для пользователя {user_id}")
        # Запускаем синхронный вызов в executor, чтобы не блокировать event loop
        loop = asyncio.get_event_loop()
        client = get_openai_client()
        thread = await loop.run_in_executor(None, client.beta.threads.create)
        user_threads[user_id] = thread.id
        logger.info(f"Создан thread {thread.id} для пользователя {user_id}")
    return user_threads[user_id]


async def process_user_message(user_id: int, message_text: str) -> str:
    """
    Обрабатывает сообщение пользователя через OpenAI Assistants API.
    
    Args:
        user_id: ID пользователя Telegram
        message_text: Текст сообщения от пользователя
        
    Returns:
        Ответ от ассистента
    """
    try:
        # Получаем или создаем thread для пользователя
        thread_id = await get_or_create_thread(user_id)
        
        # Получаем клиент
        client = get_openai_client()
        
        # Добавляем сообщение пользователя в thread
        logger.info(f"Добавление сообщения пользователя {user_id} в thread {thread_id}")
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            lambda: client.beta.threads.messages.create(
                thread_id=thread_id,
                role="user",
                content=message_text
            )
        )
        
        # Запускаем ассистента
        logger.info(f"Запуск ассистента для thread {thread_id}")
        run = await loop.run_in_executor(
            None,
            lambda: client.beta.threads.runs.create(
                thread_id=thread_id,
                assistant_id=ASSISTANT_ID
            )
        )
        
        # Ожидаем завершения run
        logger.info(f"Ожидание завершения run {run.id}")
        while True:
            run_status = await loop.run_in_executor(
                None,
                lambda: client.beta.threads.runs.retrieve(
                    thread_id=thread_id,
                    run_id=run.id
                )
            )
            
            if run_status.status == "completed":
                logger.info(f"Run {run.id} завершен успешно")
                break
            elif run_status.status == "failed":
                logger.error(f"Run {run.id} завершился с ошибкой")
                return "Произошла ошибка при обработке запроса. Попробуйте позже."
            elif run_status.status in ["cancelled", "expired"]:
                logger.warning(f"Run {run.id} был отменен или истек")
                return "Запрос был отменен или истек. Попробуйте снова."
            
            # Небольшая задержка перед следующей проверкой
            await asyncio.sleep(1)
        
        # Получаем сообщения из thread
        logger.info(f"Получение сообщений из thread {thread_id}")
        messages = await loop.run_in_executor(
            None,
            lambda: client.beta.threads.messages.list(thread_id=thread_id)
        )
        
        # Ищем последнее сообщение ассистента
        for msg in messages.data:
            if msg.role == "assistant" and msg.content:
                part = msg.content[0]
                if hasattr(part, "text"):
                    response_text = part.text.value
                    logger.info(f"Получен ответ от ассистента для пользователя {user_id}")
                    return response_text
        
        return "Не удалось получить ответ от ассистента."
        
    except Exception as e:
        error_str = str(e)
        logger.error(f"Ошибка при обработке сообщения для пользователя {user_id}: {e}", exc_info=True)
        
        # Если ошибка связана с API ключом, даем более понятное сообщение
        if "401" in error_str or "invalid_api_key" in error_str.lower():
            logger.error("Ошибка аутентификации OpenAI API. Проверьте API ключ в .env файле.")
            return "Произошла ошибка аутентификации. Проверьте настройки API ключа."
        
        return f"Произошла ошибка: {str(e)}"


@dp.message(CommandStart())
async def cmd_start(message: Message):
    """Обработчик команды /start."""
    welcome_text = (
        "👋 Привет! Я бот-финконсультант.\n\n"
        "Для проверки проекта отправь мне параметры в следующем формате:\n\n"
        "• LTV (Loan-to-Value) - коэффициент займа к стоимости\n"
        "• LLCR (Loan Life Coverage Ratio) - коэффициент покрытия займа\n"
        "• DSCR (Debt Service Coverage Ratio) - коэффициент покрытия долгового обслуживания\n"
        "• Balloon Payment - финальный платеж (в процентах)\n\n"
        "Пример:\n"
        "LTV=0.65, LLCR=0.9, DSCR=1.25, Balloon=40%\n\n"
        "Или просто опиши проект, и я передам данные ассистенту для анализа."
    )
    await message.answer(welcome_text)
    logger.info(f"Пользователь {message.from_user.id} запустил бота")


@dp.message()
async def handle_text_message(message: Message):
    """Обработчик всех текстовых сообщений."""
    user_id = message.from_user.id
    message_text = message.text
    
    if not message_text:
        await message.answer("Пожалуйста, отправьте текстовое сообщение.")
        return
    
    logger.info(f"Получено сообщение от пользователя {user_id}: {message_text[:50]}...")
    
    # Отправляем временное сообщение
    temp_message = await message.answer("Обрабатываю запрос…")
    
    try:
        # Обрабатываем сообщение через OpenAI
        response = await process_user_message(user_id, message_text)
        
        # Редактируем временное сообщение на итоговый ответ
        await temp_message.edit_text(response)
        logger.info(f"Ответ отправлен пользователю {user_id}")
        
    except Exception as e:
        logger.error(f"Ошибка при отправке ответа пользователю {user_id}: {e}", exc_info=True)
        await temp_message.edit_text(
            "Произошла ошибка при обработке вашего запроса. Попробуйте позже."
        )


async def main():
    """Основная функция запуска бота."""
    logger.info("Запуск бота...")
    try:
        # Запускаем polling
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}", exc_info=True)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())

