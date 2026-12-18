# Toolshop QA Automation

Проект проверяет чтение Products, Categories и Brands в API демонстрационного магазина Practice Software Testing. В Chromium проверяются переход из каталога в карточку товара и совпадение карточки с данными Products API.

## Установка на Windows

Понадобятся Python 3.14 x64 и Poetry 2.3.3, которую также использует CI. Чистая установка проверена на Windows с Python 3.14.10. Команды выполняются из корня проекта в PowerShell.

```powershell
py -3.14 --version
py -3.14 -m venv .venv
$env:POETRY_VIRTUALENVS_IN_PROJECT = "true"
poetry check --lock
poetry install --no-interaction
.\.venv\Scripts\python.exe -m pip check
```

Если Python 3.14 установлен отдельно от Windows Launcher, выполните `-m venv .venv` через установленный `python.exe` версии 3.14.

## Настройки

Для публичного стенда достаточно встроенных настроек. При необходимости скопируйте `.env.example` в `.env`. Переменные окружения имеют приоритет над файлом.

| Переменная | Значение по умолчанию |
|---|---|
| `TOOLSHOP_API_BASE_URL` | `https://api.practicesoftwaretesting.com` |
| `TOOLSHOP_UI_BASE_URL` | `https://practicesoftwaretesting.com` |
| `TOOLSHOP_CONNECT_TIMEOUT` | 5 секунд |
| `TOOLSHOP_READ_TIMEOUT` | 15 секунд |

Транспорт проверяет TLS и возвращает исходный `requests.Response`. Ошибки подключения, таймаута и проверки сертификата возникают до проверки HTTP-статуса и видны как ошибки выполнения.

Для API/UI E2E настройте `TOOLSHOP_API_BASE_URL` и `TOOLSHOP_UI_BASE_URL` на один стенд Toolshop, чтобы ID из API существовал в каталоге UI.

## Запуск API и проверка кода

Запуск `pytest` из корня проекта без указания пути собирает 16 API-кейсов. Явный сбор `tests/ui` находит 2 UI-кейса. Chromium нужен для выполнения UI-тестов.

```powershell
.\.venv\Scripts\python.exe -m pytest --collect-only
.\.venv\Scripts\python.exe -m pytest tests/ui --collect-only --browser chromium
.\.venv\Scripts\python.exe -m ruff check src tests
.\.venv\Scripts\python.exe -m ruff format --check src tests
```

Для согласованного прогона на публичном стенде задайте отдельный каталог Allure для каждого запуска.

```powershell
.\.venv\Scripts\python.exe -m pytest -n 0 --alluredir=allure-results/catalog-read-run
```

Полный набор из 16 кейсов отправляет до 24 GET-запросов. Из них до 18 приходятся на Products и до 6 на Categories & Brands. Тесты выбирают ID, поисковые значения и диапазон цен из каталога. Каталог `allure-results/` игнорируется Git. Шаги имеют фиксированные названия, автоматические вложения stdout, stderr и логов отключены.

В чистом окружении Windows проверены установка из lock-файла, обе проверки Ruff и сбор 16 API-кейсов и 2 UI-кейсов.

## GitHub Actions

Workflow `CI` запускается для PR в `main` и при push в `main`. На runner Ubuntu с Python 3.14 он проверяет `poetry.lock`, устанавливает зависимости, запускает `pip check`, обе проверки Ruff и сбор 16 API-кейсов и 2 UI-кейсов. Автоматическая проверка заканчивается сбором и работает без браузера. [Workflow CI](.github/workflows/ci.yml)

Публичный workflow запускайте только после отдельного согласования. В **Actions → Public UI smoke and API/UI E2E → Run workflow** выберите `main` и подтвердите `public_run_approved`. Job ограничен 15 минутами. Он устанавливает Chromium Headless Shell и один раз запускает `tests/ui` последовательно с `-n 0` на публичной паре API и UI. Код возврата pytest определяет статус шага. Снимки экрана, видео и трассировки выключены. [Ручной workflow](.github/workflows/public-ui.yml)

## UI smoke и API/UI E2E в Chromium

После `poetry install` установите управляемый Chromium Headless Shell и запустите тесты из корня проекта в PowerShell. Если установка и запуск выполняются в разных сессиях, задайте `PLAYWRIGHT_BROWSERS_PATH` в каждой из них.

```powershell
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path (Get-Location) '.local-tools/playwright-browsers'
.\.venv\Scripts\python.exe -m playwright install --only-shell chromium
.\.venv\Scripts\python.exe -m pytest tests/ui -n 0 --browser chromium
```

UI smoke выбирает видимый товар в наличии в каталоге и сверяет название с заголовком открытой карточки. API/UI E2E читает только первую страницу `GET /products`, выбирает товар с `in_stock: true`, непустыми ID и именем, открывает `/product/{id}` и проверяет URL и видимый заголовок. Оба теста сравнивают название без вложенного значка ECO. Пустая страница и нарушение схемы приводят к падению E2E. Непустая корректная страница без подходящего товара даёт `skip` с причиной.

В headless-режиме снимки экрана, видео и трассировки по умолчанию выключены. Playwright использует отдельный игнорируемый каталог `.local-tools/playwright-artifacts`. [Документация Playwright](https://playwright.dev/python/docs/browsers#chromium-headless-shell)

На Windows оба UI-кейса проверены в Chromium Headless Shell с подготовленными API- и HTML-ответами.

### Публичный стенд в GitHub Actions

В первом запуске Chromium показал страницу проверки Cloudflare. Во втором запуске на `main` (`82cd9cc`) оба теста получили **HTTP 403** с заголовком `cf-mitigated: challenge`. Cloudflare заблокировал открытие каталога в UI smoke и карточки товара в API/UI E2E. В E2E товар уже был выбран через Products API. Оба сценария завершились до сравнения названий. Из 2 тестов прошли 0, упали 2, пропущено 0. [Запуск №1](https://github.com/GrozniySekach/toolshop-qa-automation-public/actions/runs/50334932334) · [Запуск №2](https://github.com/GrozniySekach/toolshop-qa-automation-public/actions/runs/50337505168) · [Признак проверки Cloudflare](https://developers.cloudflare.com/cloudflare-challenges/challenge-types/challenge-pages/detect-response/)

### Локальный стенд Docker Compose

Для двух UI-тестов нужны Docker Desktop в режиме Linux-контейнеров, Compose с поддержкой `up --wait`, свободные порты 4200 и 8091 и установленный Chromium Headless Shell. На компьютере x64 требуется эмуляция ARM64 для образа веб-сервера. При первом запуске Docker загрузит четыре образа. Их версии закреплены по SHA-256 в [compose.yaml](compose.yaml). [Исходный проект Toolshop](https://github.com/testsmith-io/practice-software-testing)

После установки зависимостей и браузера выполните из корня проекта в PowerShell

```powershell
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path (Get-Location) '.local-tools/playwright-browsers'
.\.venv\Scripts\python.exe scripts/run_local_ui.py
```

[Скрипт](scripts/run_local_ui.py) создаёт отдельный проект Compose с временной MariaDB, применяет миграции и заполняет базу штатными данными Sprint 5. Он ждёт готовности API и UI, запускает `tests/ui` последовательно в Chromium и удаляет контейнеры, сеть и тома этого проекта при выходе. Каждый запуск получает новую базу. Идентификаторы могут меняться, поэтому тесты выбирают доступные товары из каталога.

Скрипт задаёт адреса только для своего процесса и дочерних процессов. Angular обращается к `http://localhost:8091`, UI доступен по `http://localhost:4200`. Оба порта опубликованы на `127.0.0.1`, база доступна только внутри сети Compose. Настройки разрешают HTTP только для этой пары. Для остальных адресов требуется HTTPS.

На Windows с Python 3.14.10 и Docker Desktop оба сценария прошли на двух независимо заполненных базах. В каждом прогоне прошли 2 теста, падений и пропусков не было.

## Проверки Products

| Запрос | Ожидание |
|---|---|
| `GET /products` | `200`, непустой каталог, первая и последняя валидные страницы. Фильтры по бренду, категории и диапазону цены. Сортировка по цене и имени в обоих направлениях. |
| `GET /products/search` | `200`, найденные имена содержат поисковую фразу, полученную из каталога. |
| `GET /products/{productId}` с ID из списка | `200`, совпадают идентификатор, имя и цена. |
| `GET /products/{productId}` с нулевым ULID | `404`, JSON с непустым полем `message`. |

Статусы, формат JSON и типы проверяемых полей взяты из Toolshop OpenAPI 5.0.0. Непустая выдача — предусловие для демокаталога. В матрице указаны параметры, ограничения, покрытые сценарии и открытые вопросы к контракту. [Матрица Products](docs/products-coverage.md) · [Swagger UI](https://api.practicesoftwaretesting.com/api/documentation)

Пустая страница сортировки приводит к падению теста. На непустой странице `skip` допустим, если сравнимых значений недостаточно. Полная сортировка имён и полнота фильтрованной выдачи остаются открытыми до появления контролируемого каталога. [План развития](docs/ROADMAP.md)

## Проверки Categories & Brands

| Запрос | Ожидание |
|---|---|
| `GET /brands` | `200`, JSON-массив брендов со строковыми непустыми `id`, `name` и `slug`. |
| `GET /brands/{brandId}` | `200`, объект бренда. `id`, `name` и `slug` совпадают с записью из списка. |
| `GET /categories` | `200`, JSON-массив категорий со строковыми `id`, `name` и `slug`. `parent_id` допускает строку или `null`. |
| `GET /categories/tree/{categoryId}` | `200`, объект категории с совпадающими `id`, `name` и `slug`. При наличии `sub_categories` проверяются типы массива и вложенных объектов. |

Для выбора ID тесты требуют хотя бы по одной записи в списках демокаталога. OpenAPI описывает форму массивов без ограничения их минимальной длины. Каждый детальный тест получает собственный список. [OpenAPI Toolshop 5.0.0](https://api.practicesoftwaretesting.com/docs?api-docs.json)

## Структура и происхождение

`src/toolshop_qa/` содержит настройки, HTTP-транспорт, ресурсные клиенты и схемы. В `tests/conftest.py` определены общие фикстуры настроек, транспорта и `products_api`. HTTP-сессия создаётся на тест и закрывается при выходе из фикстуры. В `tests/api/` находятся контрактные тесты и общая проверка JSON, в `tests/ui/` — оба сценария со штатной фикстурой `page`. Factory Boy и Faker доступны для будущих сценариев с генерацией данных.

Проект основан на шаблоне `template-test-automation-api` автора `altheone`. Сгенерированные фрагменты `.gitignore` распространяются на условиях CC0, указанных gitignore.io. Условия использования приложения Toolshop описаны в его собственной лицензии. [Условия gitignore.io](https://github.com/toptal/gitignore.io#license-of-the-generated-files) · [Лицензия Practice Software Testing](https://github.com/testsmith-io/practice-software-testing/blob/main/LICENSE)
