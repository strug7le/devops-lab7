# Лабораторная работа №7

Автоматизация сборки и тестирования (CI/CD, GitHub Actions)

## Структура репозитория

Проект перенесён из лабораторной работы №6.

- `backend/` — приложение FastAPI (Python 3.12, PDM), Dockerfile и тесты:
  - `backend/tests/test_user.py` — регрессионные тесты REST API (адаптированы из ЛР №4);
  - `backend/src/user_backend/` — исходный код приложения.
- `nginx/`, `frontend/`, `java/`, `docker-compose.yml` — материалы ЛР №6.
- `.github/workflows/` — рабочие процессы GitHub Actions:
  - `regression.yml` — **Regression test**: запускается при открытии/обновлении Pull Request в `main`, выполняет только `backend/tests/test_user.py`;
  - `tests.yml` — **Full tests**: запускается при любом push в `main`, выполняет все тесты из `backend/tests/`;
  - `build-and-delivery.yml` — **Build and Delivery**: запускается после успешного завершения **Full tests** в `main`, собирает образ `backend` и публикует его в реестр.

## Локальный запуск тестов

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e . pytest httpx
python -m pytest tests/test_user.py -v
```

## Реестр образов

Образ публикуется в GitHub Container Registry: `ghcr.io/strug7le/my-app:latest`.

Для публикации в Docker Hub достаточно задать в настройках репозитория
(`Settings → Secrets and variables → Actions`) переменную `DOCKERHUB_USERNAME`
и секрет `DOCKERHUB_TOKEN` — соответствующие шаги рабочего процесса
`build-and-delivery.yml` включатся автоматически.

## Защита главной ветки

В `Settings → Branches` для ветки `main` включена опция
«Require status checks to pass before merging» с обязательной проверкой
**Regression test**. Без успешного прохождения регрессионного теста
Pull Request не может быть влит в `main`.

## Запуск приложения из опубликованного образа

```bash
docker run ghcr.io/strug7le/my-app:latest
```
