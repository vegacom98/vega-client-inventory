## Scan a shared list of expected games

Use `--app-list` with a UTF-8 text file containing one Steam AppID per line. Blank lines and `#` comments are allowed. IDs combine with repeated `--app` values. Identical library folders referenced by different local paths now count once. Distinct libraries containing the same game still produce `unknown`.

```sh
python3 inventory.py ./steamapps --station desk-a --app-list examples/apps.txt
```

## Windows x64

Download `vega-client-inventory-0.3.0-windows-x64.zip`, extract it and double-click `Run demo.cmd`. Drop a `steamapps` folder onto `Scan Steam.cmd` to write a snapshot under a random alias. Use a stable `--station` on the command line for repeat scans. The unsigned portable build includes `vega-inventory.exe` and runs without a separate interpreter. No administrator access is required.

## По-русски

Список для `--app-list` задаётся в UTF-8, по одному AppID на строку. Поддерживаются пустые строки и комментарии с `#`. К списку можно добавить ключи `--app`. Два пути к одному каталогу теперь учитываются один раз. При двух разных библиотеках с одной игрой остаётся статус `unknown`.

Распакуйте архив для Windows x64 и запустите `Run demo.cmd`. Перетащите папку `steamapps` на `Scan Steam.cmd`. Снимок получит случайное имя. Для повторных сравнений указывайте постоянное имя ПК через `--station`. Сборка без цифровой подписи. [Инструкция на русском](https://github.com/vegacom98/vega-client-inventory/blob/v0.3.0/README.ru.md).

## Verification

The attached Windows and source packages contain VQS file manifests. Compare the downloaded ZIP against `SHA256SUMS` before use. The manifest checks consistency. It cannot authenticate the publisher. [Build and test history](https://github.com/vegacom98/vega-client-inventory/actions/workflows/ci.yml).
