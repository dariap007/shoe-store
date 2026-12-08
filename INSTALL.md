# Установка комплекта ShoeStore в Windows

## Состав комплекта

- `application/ShoeStore/` — полная PyInstaller onedir-сборка. Не переносите отдельно `ShoeStore.exe`: рядом с ним должна оставаться папка `_internal`.
- `deployment/` — Docker Compose-файл, пример переменных окружения и контекст сборки проверки базы данных.
- `deployment/database/shoe_store.sql` — SQL-схема.
- `config.ini.example` — образец конфигурации приложения.

PostgreSQL не включён в EXE. Он запускается отдельным контейнером Docker и хранит данные в томе Compose.

## Требования

- Windows 10 или Windows 11;
- Docker Desktop с Linux containers;
- Docker Compose v2 (`docker compose version`);
- PowerShell.

Python для запуска готовой onedir-сборки не требуется.

## Запуск базы данных

Откройте PowerShell и перейдите в каталог `deployment` комплекта:

```powershell
Set-Location C:\путь\к\ShoeStore-release\deployment
```

Создайте локальный `.env` из шаблона, не перезаписывая уже существующий файл:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

Укажите собственный `POSTGRES_PASSWORD`. Не публикуйте `.env` и не помещайте пароль в архив комплекта.

Проверьте конфигурацию и запустите PostgreSQL:

```powershell
docker compose config --quiet
docker compose up --build -d
docker compose ps
```

Дождитесь состояния `healthy` у сервиса `db`.

## Создание схемы и первоначальных данных

Для новой пустой базы импортируйте SQL-схему один раз:

```powershell
docker compose cp .\database\shoe_store.sql db:/tmp/shoe_store.sql
docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -f /tmp/shoe_store.sql'
```

SQL-файл создаёт таблицы, но не содержит импортированных записей. При первом запуске приложения его встроенный импортёр заполнит полностью пустую схему данными из Excel-файлов, включённых в `_internal\resources\import-data`. Если база уже содержит записи в таблицах приложения, импортёр их не перезапускает.

Проверьте соединение:

```powershell
docker compose run --rm db-check
```

## Настройка и запуск приложения

Создайте конфигурацию рядом с EXE из примера:

```powershell
Copy-Item ..\config.ini.example ..\application\ShoeStore\config.ini
notepad ..\application\ShoeStore\config.ini
```

В `config.ini` укажите те же имя базы, имя пользователя и пароль, что и в `.env`. Для стандартного порта задайте:

```ini
host = 127.0.0.1
port = 5433
```

Если `POSTGRES_HOST_PORT` в `.env` изменён, укажите такой же порт в `config.ini`. Не копируйте настоящий `config.ini` обратно в распространяемый архив.

Запустите приложение, не отделяя EXE от каталога onedir:

```powershell
& ..\application\ShoeStore\ShoeStore.exe
```

## Остановка и безопасная проверка

Для остановки контейнера с сохранением данных:

```powershell
docker compose stop
```

Для следующего запуска:

```powershell
docker compose start
docker compose ps
docker compose run --rm db-check
```

При ошибке подключения проверьте, что `db` имеет состояние `healthy`, затем проверьте опубликованный порт:

```powershell
Test-NetConnection 127.0.0.1 -Port 5433
docker compose port db 5432
```

Сверьте `dbname`, `user`, `host` и `port` в `application\ShoeStore\config.ini` с `.env`. Не отправляйте пароль в отчётах или снимках экрана.

Не используйте `docker compose down -v`, если не хотите удалить том с данными базы. База и её том не являются частью EXE или ZIP-комплекта.
