# 🤖 Telegram Bot для финансового консультанта

Telegram-бот, который оборачивает OpenAI Assistant (финансового консультанта по проектному финансированию) в удобный интерфейс мессенджера.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![aiogram](https://img.shields.io/badge/aiogram-2C2C2C?logo=telegram&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-412991?logo=openai&logoColor=white)
![Telegram](https://img.shields.io/badge/Telegram-26A5E4?logo=telegram&logoColor=white)
![python-dotenv](https://img.shields.io/badge/python--dotenv-3776AB?logo=python&logoColor=white)

---

## 📋 Описание

Бот позволяет пользователям взаимодействовать с AI-ассистентом OpenAI для анализа финансовых показателей проектов через Telegram. Каждый пользователь имеет свой отдельный thread в OpenAI — контекстная беседа сохраняется.

### Основные возможности

- ✅ Работа с OpenAI Assistants API
- ✅ Отдельный thread для каждого пользователя
- ✅ Индикация обработки ("Обрабатываю запрос…")
- ✅ Асинхронная обработка сообщений (aiogram)
- ✅ Логирование операций

---

## 🚀 Быстрый старт

### Требования

* Python 3.10+
* Telegram Bot Token ([@BotFather](https://t.me/BotFather))
* OpenAI API Key ([platform.openai.com](https://platform.openai.com/account/api-keys))
* OpenAI Assistant ID ([OpenAI Dashboard](https://platform.openai.com/assistants))

### Установка

```bash
git clone https://github.com/andreyko75/tgbot_OpanAI_assist.git
cd tgbot_OpanAI_assist
pip install -r requirements.txt
```

Создайте `.env`:

```env
BOT_TOKEN=your_telegram_bot_token_here
OPENAI_API_KEY=your_openai_api_key_here
ASSISTANT_ID=your_assistant_id_here
```

Запуск:

```bash
python main.py
```

---

## 🎯 Использование

* **Команда:** `/start` — приветствие и инструкция
* **Ввод:** отправьте параметры проекта в формате `LTV=0.65, LLCR=0.9, DSCR=1.25, Balloon=40%` или опишите проект текстом — бот передаст данные ассистенту для анализа.

---

## 🛠 Технологии

* Python 3.10+, aiogram 3.x, OpenAI API (Assistants API), python-dotenv

---

## 📁 Структура проекта

```
tgbot_OpanAI_assist/
├── main.py # Основной файл бота
├── requirements.txt
├── .env
└── README.md
```

---

**Репозиторий:** [https://github.com/andreyko75/tgbot_OpanAI_assist](https://github.com/andreyko75/tgbot_OpanAI_assist)

_Создано с ❤️ для автоматизации финансового консультирования_
