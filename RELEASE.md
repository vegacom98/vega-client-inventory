## Find Steam libraries from a library index

Pass an explicit `--library-file` to include library folders listed in Steam’s quoted KeyValues index. Both nested `path` entries and older flat entries are supported. Paths refer to local drives or local absolute paths on the current system. Missing libraries make absence inconclusive. Use a trusted local file.

## Windows x64

Download `vega-client-inventory-0.2.0-windows-x64.zip`, extract it and double-click `Run demo.cmd`. Drop a `steamapps` folder onto `Scan Steam.cmd` to write a snapshot under a random alias. Use a stable `--station` on the command line for repeat scans. The unsigned portable build includes `vega-inventory.exe` and runs without a separate interpreter. No administrator access is required.

## По-русски

Передайте путь к `libraryfolders.vdf` через `--library-file`. Поддерживаются записи с полем `path` и старые записи со строковым путём. Используйте доверенный локальный файл с абсолютными путями. При недоступной библиотеке нельзя подтвердить отсутствие игры.

Распакуйте архив для Windows x64 и запустите `Run demo.cmd`. Перетащите папку `steamapps` на `Scan Steam.cmd`. Снимок получит случайное имя. Для повторных сравнений указывайте постоянное имя ПК через `--station`. Сборка без цифровой подписи. [Инструкция на русском](https://github.com/vegacom98/vega-client-inventory/blob/v0.2.0/README.ru.md).

## Verification

The attached Windows and source packages contain VQS file manifests. Compare the downloaded ZIP against `SHA256SUMS` before use. The manifest checks consistency. It cannot authenticate the publisher. [Build and test history](https://github.com/vegacom98/vega-client-inventory/actions/workflows/ci.yml).
