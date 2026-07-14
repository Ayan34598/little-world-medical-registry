# Медицинский реестр фонда «Маленький мир»

Защищенное Django-приложение для ведения пациентов, законных представителей, назначений врачей, медицинской истории и приватных документов.

## Реализовано

- отдельная учетная запись пользователя и карточка пациента;
- роли через группы и разрешения Django;
- доступ пациента, представителя и назначенного сотрудника только к связанным карточкам;
- адресный справочник «область → район → населенный пункт»;
- медицинские организации и специальности;
- диагнозы, реабилитация, восоритид, измерения, осмотры, генетические анализы и инвалидность как история записей;
- поиск с фильтрацией, пагинацией и маскированием ИИН;
- аудит поиска, просмотра, создания, изменения и скачивания;
- приватные документы, которые не раздаются Nginx напрямую;
- адаптивный frontend без внешнего CDN;
- Docker, PostgreSQL, CI и health checks;
- публикация production-образа в GitHub Container Registry после обновления `main`.

## Требования

- Python 3.13;
- uv;
- PostgreSQL для staging/production; локально по умолчанию используется SQLite;
- Docker Compose — необязательно, но рекомендуется для проверки PostgreSQL.

## Локальный запуск в текущей папке Windows

Переносимые `uv` и Python уже находятся в локальной `.tools` и исключены из Git.

```powershell
$env:UV_CACHE_DIR = (Join-Path $PWD '.tools\uv-cache')
$env:UV_PYTHON_INSTALL_DIR = (Join-Path $PWD '.tools\python')
& '.tools\uv\uv.exe' sync --all-groups --python 3.13
& '.venv\Scripts\python.exe' manage.py migrate
& '.venv\Scripts\python.exe' manage.py bootstrap_roles
& '.venv\Scripts\python.exe' manage.py loaddata regions_kz
& '.venv\Scripts\python.exe' manage.py createsuperuser
& '.venv\Scripts\python.exe' manage.py runserver
```

Для локального визуального просмотра можно добавить только синтетические записи:

```powershell
& '.venv\Scripts\python.exe' manage.py seed_demo --username preview --password '<временный-пароль>'
```

Команда откажется выполняться при `APP_ENV=production`.

Открыть:

- публичный сайт: <http://127.0.0.1:8000/>;
- закрытый реестр: <http://127.0.0.1:8000/registry/>;
- административный интерфейс: <http://127.0.0.1:8000/admin/>;
- readiness: <http://127.0.0.1:8000/health/ready/>.

## Проверки

```powershell
& '.venv\Scripts\ruff.exe' format --check apps config manage.py tests
& '.venv\Scripts\ruff.exe' check apps config manage.py tests
& '.venv\Scripts\python.exe' manage.py makemigrations --check --dry-run
& '.venv\Scripts\pytest.exe'
```

## Docker development

Скопировать `.env.example` в `.env`, заменить значения и выполнить:

```bash
docker compose up --build
```

## Production

`compose.production.yaml` — базовый single-server вариант. Перед запуском требуются реальные секреты, домен, TLS-терминация, внешние зашифрованные резервные копии и согласованное размещение данных.

```bash
docker compose -f compose.yaml -f compose.production.yaml up -d --build
```

В production не следует хранить документы только в локальном Docker volume. Подключите приватное S3-совместимое хранилище в разрешенном регионе и антивирусный pipeline. Миграции в `entrypoint.sh` допустимы для одного экземпляра; при горизонтальном масштабировании их нужно вынести в единственную release-задачу.

### Развертывание опубликованного образа на сервере

После успешного workflow `Publish container` образ доступен в GHCR. На сервер нужно перенести `compose.server.yaml`, каталог `deploy`, создать закрытый файл окружения по примеру `deploy/server.env.example` и выполнить:

```bash
docker compose --env-file deploy/server.env -f compose.server.yaml pull
docker compose --env-file deploy/server.env -f compose.server.yaml up -d
```

TLS должен завершаться на доверенном reverse proxy или балансировщике перед Nginx. Перед пилотом обязательны зашифрованные резервные копии PostgreSQL и документов с проверенной процедурой восстановления.

## Работа с данными

- В репозиторий запрещено добавлять реальные персональные или медицинские данные.
- `regions_kz.json` содержит только публичный справочник областей.
- Staging и тесты используют синтетические данные.
- Права интерфейса не заменяют проверку доступа на backend — все выборки пациентов ограничиваются в `apps/registry/services.py`.

## Следующие этапы

1. Утвердить матрицу ролей и жизненный цикл согласий.
2. Подключить MFA сотрудников.
3. Подключить приватное объектное хранилище и антивирусную проверку.
4. Добавить пошаговую регистрацию ребенка и представителя.
5. Загрузить проверенные справочники районов, населенных пунктов и диагнозов.
6. Провести security review и restore drill перед пилотом.
