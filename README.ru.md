# tg-stihiru

[🇬🇧 Read in English](README.md)

[![CI](https://github.com/AABur/tg-stihiru/actions/workflows/ci.yml/badge.svg)](https://github.com/AABur/tg-stihiru/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/AABur/tg-stihiru/branch/main/graph/badge.svg)](https://codecov.io/gh/AABur/tg-stihiru)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/AABur/tg-stihiru/blob/main/LICENSE)

Телеграм-бот, который автоматически публикует стихи с [stihi.ru](https://stihi.ru) в ваш канал по расписанию. Укажите список авторов и время публикаций — бот сам выбирает стихи, чередует авторов и следит за тем, что уже было опубликовано.

## Возможности

- **Публикация по расписанию** — посты в заданное время с поддержкой часовых поясов
- **Чередование авторов** — обход нескольких авторов по кругу
- **Умный выбор стихов** — сначала новые публикации, если нет — случайное неопубликованное
- **Без повторов** — бот помнит, что уже постил; когда все стихи исчерпаны — начинает сначала
- **Фото + текст** — если у стихотворения есть иллюстрация, публикует с картинкой
- **Сохранение состояния** — после перезапуска продолжает с того места, где остановился
- **Команда администратора** — `/post` отправляет пост немедленно (опционально, управляется через `admin_id`)

## Что нужно заранее

- **Python 3.12+** — [скачать](https://www.python.org/downloads/)
- **uv** — быстрый менеджер пакетов: `pip install uv` или [документация](https://docs.astral.sh/uv/)
- **Токен Telegram-бота** — создайте бота через [@BotFather](https://t.me/BotFather) и скопируйте токен
- **Telegram-канал** — создайте канал и добавьте бота как **администратора** с правом публикации
- **Логины авторов с stihi.ru** — часть URL после `/avtor/`, например `agnija2` из `stihi.ru/avtor/agnija2`

## Установка

```bash
git clone https://github.com/AABur/tg-stihiru.git
cd tg-stihiru
uv sync
```

## Настройка

Скопируйте пример конфига и заполните свои данные:

```bash
cp config.ini.example config.ini
```

Отредактируйте `config.ini`:

```ini
[bot]
token = YOUR_BOT_TOKEN        # токен от @BotFather
channel_id = @your_channel    # имя канала или числовой ID (например -1001234567890)
admin_id =                    # ваш Telegram ID (узнать у @userinfobot); оставьте пустым, чтобы /post работал для всех

[schedule]
time_zone = Europe/Moscow     # часовой пояс (например UTC, Asia/Yekaterinburg)
start_time = 09:00            # первый пост (ЧЧ:ММ, 24-часовой формат)
end_time = 21:00              # последний пост
interval = 3                  # интервал между постами в часах

[authors]
authors = sabul, poeziya1, ovbur   # логины авторов с stihi.ru через запятую
```

**Пример расписания:** `start_time=09:00`, `end_time=21:00`, `interval=3` → посты в 09:00, 12:00, 15:00, 18:00, 21:00.

## Запуск

```bash
uv run python -m tg_stihiru.main
```

Бот запустится, дождётся следующего слота по расписанию и будет публиковать автоматически. Остановить: `Ctrl+C`.

## Запуск через Docker

```bash
docker build -t tg-stihiru .
touch state.json && chmod 666 state.json
docker run -d \
  --name tg-stihiru \
  --restart unless-stopped \
  -v $(pwd)/config.ini:/app/config.ini:ro \
  -v $(pwd)/state.json:/app/state.json \
  tg-stihiru
```

## Как это работает

1. В каждый запланированный момент выбирается следующий автор (по кругу).
2. Бот загружает список стихов автора с stihi.ru.
3. Если с последней проверки появилось новое стихотворение — публикует его.
4. Иначе выбирает случайное из ещё не опубликованных.
5. Когда все стихи автора исчерпаны — история сбрасывается и цикл повторяется.
6. После каждого поста состояние сохраняется в `state.json`.

## Лицензия

Проект распространяется под лицензией MIT — подробности в файле [LICENSE](LICENSE).
