# VegaClient Inventory

[По-русски](README.ru.md) · [Sample input](examples/appmanifest_101.acf) · [MIT](LICENSE)

Check which Steam games have local installation evidence on a shared computer. This standalone Python port of VegaClient's inventory logic reads explicitly chosen libraries and produces a single JSON snapshot. It never launches a game or contacts Steam.

## Try the example

Use Python 3.10 or later with the standard library. On Windows, replace `python3` with `py -3` if needed.

```sh
python3 demo.py
```

The demo creates a temporary library and removes it afterwards. It reports app 101 as installed with build 402 and app 202 as missing. All sample data is synthetic.

## Collect a snapshot

```sh
python3 inventory.py --station desk-a --app 101 --app 202 --output desk-a.json "D:\SteamLibrary\steamapps"
```

Use your own library path and Steam AppIDs. Supply additional `steamapps` directories as separate arguments. Without `--app`, the scan covers only manifests it finds. Without `--output`, JSON goes to standard output. Existing files are never overwritten.

The `vega.inventory/1` snapshot includes a station alias, UTC timestamp, number of inaccessible libraries and results by AppID. Choose a non-personal alias. Local paths, account fields and executable names are omitted. Treat game lists as private when sharing reports.

| Result | Evidence |
| --- | --- |
| `installed` | Public branch, matching ID, installed flag and a plausible executable |
| `update` | Launcher flags indicate an update or download, with files present |
| `missing` | A requested AppID has no manifest in any supplied library and every library was accessible |
| `unknown` | Inconclusive evidence, such as a duplicate, unreadable file or unsupported branch |

The parser accepts quoted UTF-8 KeyValues manifests up to 2 MiB. The file check searches up to five subdirectory levels and 12,000 entries per game. It checks filenames and size, so a positive result cannot establish playability or the latest Steam build.

Exit codes are `0` for a completed scan, `1` for an incomplete scan or unknown state, and `2` for an input or output error. Use [VegaServer Inventory](https://github.com/vegacom98/vega-server-inventory) to compare one file per computer.

## Tests and contributions

```sh
python3 -m unittest -v
```

For a bug report, include the runtime version, the expected result and a small synthetic example. Add an offline regression test with a fix.

## Related open-source tools

[VegaServer Inventory](https://github.com/vegacom98/vega-server-inventory) · [AutoPilotVPN Selector](https://github.com/vegacom98/autopilotvpn-selector) · [Vega Network Monitor](https://github.com/vegacom98/vega-network-monitor) · [VQS Release Check](https://github.com/vegacom98/vqs-release-check)
