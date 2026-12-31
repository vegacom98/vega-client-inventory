# VegaClient Inventory

[![CI](https://github.com/vegacom98/vega-client-inventory/actions/workflows/ci.yml/badge.svg)](https://github.com/vegacom98/vega-client-inventory/actions/workflows/ci.yml) · [Windows x64](https://github.com/vegacom98/vega-client-inventory/releases/latest) · [Сообщить об ошибке](https://github.com/vegacom98/vega-client-inventory/issues/new?template=bug.md)

[English](README.md) · [Демо в браузере](https://vega-open-tools.hazyfirefly16384.chatgpt.site/?lang=ru#client) · [Пример](examples/appmanifest_101.acf) · [MIT](LICENSE)

Модуль проверяет признаки установки игр Steam на общем ПК и сохраняет результат в JSON. Это самостоятельная версия логики VegaClient на Python. Она читает только указанные библиотеки, не запускает игры и не обращается к Steam.

## Проверка по общему списку игр

Список для `--app-list` задаётся в UTF-8, по одному AppID на строку. Поддерживаются пустые строки и комментарии с `#`. К списку можно добавить ключи `--app`. Два пути к одному каталогу теперь учитываются один раз. При двух разных библиотеках с одной игрой остаётся статус `unknown`.

```sh
python3 inventory.py ./steamapps --station desk-a --app-list examples/apps.txt
```

## Поиск библиотек по списку Steam

Передайте путь к `libraryfolders.vdf` через `--library-file`. Поддерживаются записи с полем `path` и старые записи со строковым путём. Используйте доверенный локальный файл с абсолютными путями. При недоступной библиотеке нельзя подтвердить отсутствие игры.

```sh
python3 inventory.py --demo
python3 inventory.py --station desk-a --library-file "D:\Steam\steamapps\libraryfolders.vdf" --output desk-a.json
```

### Windows x64

В разделе [Releases](https://github.com/vegacom98/vega-client-inventory/releases/latest) скачайте архив с окончанием `-windows-x64.zip`. Распакуйте и дважды нажмите `Run demo.cmd`. Перетащите папку `steamapps` на `Scan Steam.cmd`. Снимок получит случайное имя. Для повторных сравнений указывайте постоянное имя ПК через `--station`. В архиве есть `vega-inventory.exe`. Установка интерпретатора и права администратора не нужны. Сборка без цифровой подписи.

## Быстрый старт

Нужен Python 3.10 или новее. Достаточно стандартной библиотеки. В Windows вместо `python3` можно использовать `py -3`.

```sh
python3 demo.py
```

Пример создаёт и удаляет временную библиотеку. В ней у игры 101 обнаружена сборка 402, а игра 202 отсутствует. Все данные вымышлены.

## Сбор данных на ПК

```sh
py -3 inventory.py --station desk-a --app 101 --app 202 --output desk-a.json "D:\SteamLibrary\steamapps"
```

Подставьте свой путь и номера приложений Steam. Можно указать несколько папок `steamapps` через пробел. Без `--app` проверяются только найденные манифесты. Без `--output` результат выводится в консоль. Существующий файл не перезаписывается.

В `vega.inventory/1` входят условное имя ПК, время UTC, количество недоступных библиотек и данные по каждой игре. Выберите нейтральное имя ПК. Пути, данные владельца и имена исполняемых файлов в JSON не попадают. Список игр тоже может быть личной информацией.

| Статус | Как его читать |
| --- | --- |
| `installed` | Совпали AppID, признак установки, общедоступная ветка и наличие подходящего исполняемого файла |
| `update` | Лаунчер сообщает об обновлении или загрузке, файлы найдены |
| `missing` | Манифеста запрошенной игры нет во всех указанных библиотеках, каждая доступна |
| `unknown` | Данных мало или они противоречат друг другу, например при дубликате или неизвестной ветке |

Поддерживаются манифесты UTF-8 с полями в кавычках до 2 МиБ. Поиск ограничен пятью уровнями вложенности и 12 000 записей на игру. Проверка имени и размера файла не гарантирует, что игра запустится или что сборка самая свежая.

Код возврата `0` означает завершённую проверку, `1` — неполные данные, `2` — ошибку ввода или записи. Для сравнения ПК передайте по одному файлу с каждого компьютера в [VegaServer Inventory](https://github.com/vegacom98/vega-server-inventory).

## Тесты и участие в разработке

```sh
python3 -m unittest -v
```

В сообщении об ошибке укажите версию среды, ожидаемый результат и пример с вымышленными данными. Для исправления добавьте тест, который можно запустить без сети.

## Другие открытые инструменты

[VegaServer Inventory](https://github.com/vegacom98/vega-server-inventory) · [AutoPilotVPN Selector](https://github.com/vegacom98/autopilotvpn-selector) · [Vega Network Monitor](https://github.com/vegacom98/vega-network-monitor) · [VQS Release Check](https://github.com/vegacom98/vqs-release-check)

## Как повторить автоматические проверки

GitHub Actions запускает тесты и сгенерированные сценарии на Linux и Windows при изменениях в main, в запросах на слияние и ежедневно в 00:17 UTC. Для повтора с той же версией среды укажите идентификатор запуска из отчёта в `VEGA_SEED`. Журналы упавших тестов хранятся 14 дней. Ежедневный запуск имеет доступ только на чтение и не публикует релизы.
