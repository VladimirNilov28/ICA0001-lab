# ICA0001 lab notes

Личные заметки по лабораторным ICA0001 (TalTech) и Python-обвязка для запуска скриптов проверки на VM по SSH.

## Структура

```text
labs/lab01..06/   guide.md (задание), notes.md (мои заметки), evidence/ (выводы команд)
labs/00-front.md  титульная часть итогового документа
docs/             заметки по инфраструктуре Proxmox и VM
labcheck/         запуск скриптов по SSH, сохранение результатов
remote/           pytest-точка входа для проверок на VM
scripts/checks/   скрипты курса, по одному на лабу
scripts/lib/      библиотека, которую используют скрипты курса
config/           примеры настроек; локальные targets.toml и *.conf игнорируются git
tests/            локальные тесты раннера (с фейковым ssh)
```

## Установка

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
cp config/targets.example.toml config/targets.toml     # при необходимости
```

## Запуск

```bash
pytest                                           # только локальные тесты, к VM не подключается
pytest remote --target server --collect-only -q  # показать, что запустится, без подключения
pytest remote --target server --lab 1            # проверки лабы 1 на сервере
pytest remote --target client --lab 4 --sudo-check   # лаба 4 с sudo на чтение (пароль из .env)
```

Результаты пишутся в `results/` (не в git). `.env` с паролями не коммитится.

## CI

GitHub Actions запускает только локальные тесты (`python -m pytest`). К VM CI не подключается.
