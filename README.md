# DentalCare-promo

V4.14 — шесть статических рекламных лендингов DentalCare161.
Предпросмотр: https://promodentalcare.duckdns.org/

## Сборка
Требуются Python 3 и ImageMagick (`identify`, `convert`).
```sh
python3 v4/build.py
python3 -m http.server 8080 --directory dist-v414
```
Результат — `dist-v414/`. Исходники изображений и шрифтов включены; доступ к сети при сборке не требуется.

## Проверка
Требуются Node.js, Playwright Core и Chromium:
```sh
npm install --no-save playwright-core
npx playwright-core install chromium
node v4/verify.cjs
```
`CHROMIUM_EXECUTABLE` и `PLAYWRIGHT_CORE_PATH` позволяют использовать отдельные установки. `QA_CAPTURE=0` отключает скриншоты, `QA_ROUTE=/implantation/all-on-4/` ограничивает проверку одним маршрутом.

## Состав
- `content.json` — содержимое страниц и цены.
- `DESIGN_ROUTE_MAP.json` — маршруты, предложения и привязки рекламных страниц.
- `v4/` — актуальные шаблон, стили, сценарии, юридические фрагменты и проверка.
- `build.py` — общие функции и проверка исходных ресурсов.
- `art/`, `v3-pilot/fonts/` — исходная графика и шрифты Onest (OFL).

Это версия предпросмотра: формы отключены, аналитика и чат не подключены, индексация запрещена. Основной сайт и настройки Директа не изменяются этой сборкой. Исторические сборки и скриншоты QA не хранятся в Git.
