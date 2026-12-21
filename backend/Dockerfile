# Базовый образ Python 3.12
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PDM_CHECK_UPDATE=false

WORKDIR /app

# Устанавливаем PDM для управления зависимостями
RUN pip install --no-cache-dir pdm

# Копируем файлы PDM (манифест, lock-файл и README, указанный в pyproject.toml)
COPY pyproject.toml pdm.lock README.md ./

# Копируем исходный код приложения
COPY src ./src

# Устанавливаем зависимости и приложение без dev-зависимостей
RUN pdm install --prod --no-editable

# Добавляем виртуальное окружение PDM в PATH
ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8080

# Точка входа: модуль user_backend
ENTRYPOINT ["python", "-m", "user_backend"]
