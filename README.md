# ClipTime

[![CI](https://github.com/serdfxe/cliptime-ci/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/serdfxe/cliptime-ci/actions/workflows/ci.yml)
[Pull Request](https://github.com/serdfxe/cliptime-ci/pull/1) · [Запуски](https://github.com/serdfxe/cliptime-ci/actions) · [Container Registry](https://github.com/serdfxe/cliptime-ci/pkgs/container/cliptime-ci)

HTTP-сервис на Python 3.13 переводит длительность видеоклипа в таймкод. Принимает целое число секунд от 0 до 999999. Внешних зависимостей во время работы нет.

| Запрос | Результат |
| --- | --- |
| `GET /duration?seconds=3661` | `{"seconds":3661,"timecode":"01:01:01"}` |
| `GET /duration?seconds=-1` | HTTP 400 |
| `GET /health` | Статус и SHA коммита запущенного образа |

## Запуск из реестра

```bash
docker run --rm -p 127.0.0.1:8000:8000 ghcr.io/serdfxe/cliptime-ci:stable
```

Во втором терминале

```bash
curl http://127.0.0.1:8000/health
curl 'http://127.0.0.1:8000/duration?seconds=3661'
```

## CI/CD

[GitHub Actions](.github/workflows/ci.yml) реализует этапы учебного Python-шаблона. Для слияния PR в защищённую ветку main должны пройти три обязательные проверки.

| Задание | Действие |
| --- | --- |
| lint | Ruff проверяет код и форматирование |
| test | pytest запускает тесты параллельно с заданием lint. JUnit и Cobertura XML доступны в артефакте reports в течение 7 дней |
| build-image | После двух успешных проверок собирает Docker-образ с полным SHA. Публикация из форков отключена |
| deploy-staging | В main запускает опубликованный образ на временном runner и проверяет по HTTP версию и таймкод |
| release-production | При ручном запуске из main присваивает проверенному образу тег stable без пересборки |

## Разбор сбоя

В [первом запуске](https://github.com/serdfxe/cliptime-ci/actions/runs/50635015468/job/156242183475) намеренно задано ошибочное ожидание для 3661 секунды. Линтер не выявляет логическую ошибку. Тест останавливает сборку до публикации образа.

```text
At index 1 diff: {'seconds': 3661, 'timecode': '01:01:01'} != {'seconds': 3661, 'timecode': '00:61:01'}
tests/test_server.py:11: AssertionError
1 failed, 10 passed in 0.12s
```

После переноса 60 минут в час получается 01:01:01. Исправлено ожидание и добавлен тест HTTP-ответа на том же примере.

## Локальная проверка

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
ruff check . && ruff format --check .
python -m pytest --cov=app --cov-report=term-missing
```
