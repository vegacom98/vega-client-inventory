# VegaClient Inventory

[![CI](https://github.com/vegacom98/vega-client-inventory/actions/workflows/ci.yml/badge.svg)](https://github.com/vegacom98/vega-client-inventory/actions/workflows/ci.yml) · [Windows x64](https://github.com/vegacom98/vega-client-inventory/releases/latest) · [Report a bug](https://github.com/vegacom98/vega-client-inventory/issues/new?template=bug.md)

[По-русски](README.ru.md) · [Interactive demo](https://vega-open-tools.hazyfirefly16384.chatgpt.site/?lang=en#client) · [Sample input](examples/appmanifest_101.acf) · [MIT](LICENSE)

Check which Steam games have local installation evidence on a shared computer. This standalone Python port of VegaClient's inventory logic reads explicitly chosen libraries and produces a single JSON snapshot. It never launches a game or contacts Steam.

## Scan a shared list of expected games

Use `--app-list` with a UTF-8 text file containing one Steam AppID per line. Blank lines and `#` comments are allowed. IDs combine with repeated `--app` values. Identical library folders referenced by different local paths now count once. Distinct libraries containing the same game still produce `unknown`.

```sh
python3 inventory.py ./steamapps --station desk-a --app-list examples/apps.txt
```

## Find Steam libraries from a library index

Pass an explicit `--library-file` to include library folders listed in Steam’s quoted KeyValues index. Both nested `path` entries and older flat entries are supported. Paths refer to local drives or local absolute paths on the current system. Missing libraries make absence inconclusive. Use a trusted local file.

```sh
python3 inventory.py --demo
python3 inventory.py --station desk-a --library-file "D:\Steam\steamapps\libraryfolders.vdf" --output desk-a.json
```

### Windows x64

Extract the `-windows-x64.zip` package from [Releases](https://github.com/vegacom98/vega-client-inventory/releases/latest) and double-click `Run demo.cmd`. Drop a `steamapps` folder onto `Scan Steam.cmd` to write a snapshot under a random alias. Use a stable `--station` on the command line for repeat scans. Use `vega-inventory.exe --help` for all options. The unsigned portable build needs neither admin rights nor an installed runtime.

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

## Replaying CI checks

GitHub Actions runs the regression suite and generated scenarios on Linux and Windows on pull requests, pushes to main and daily at 00:17 UTC. Set `VEGA_SEED` to the run ID in the job summary to reproduce a generated case with the same runtime. Failed test logs are retained for 14 days. The scheduled job has read-only access and never publishes a release.
