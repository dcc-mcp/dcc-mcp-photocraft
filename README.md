# DCC Buddy for PhotoCraft

<picture>
  <source media="(max-width: 540px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/dcc-mcp/artwork/93d5f7b55ddb6877c1e3857d3e64252e6b17d667/studio/adapters/photocraft/icon-dark.svg" width="32" height="32">
  <source media="(max-width: 540px)" srcset="https://raw.githubusercontent.com/dcc-mcp/artwork/93d5f7b55ddb6877c1e3857d3e64252e6b17d667/studio/adapters/photocraft/icon-light.svg" width="32" height="32">
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/dcc-mcp/artwork/93d5f7b55ddb6877c1e3857d3e64252e6b17d667/studio/adapters/photocraft/lockup-dark.svg">
  <img src="https://raw.githubusercontent.com/dcc-mcp/artwork/93d5f7b55ddb6877c1e3857d3e64252e6b17d667/studio/adapters/photocraft/lockup-light.svg" alt="DCC Buddy for PhotoCraft" width="600">
</picture>

[![PyPI version](https://img.shields.io/pypi/v/dcc-mcp-photocraft.svg)](https://pypi.org/project/dcc-mcp-photocraft/)
[![Python versions](https://img.shields.io/pypi/pyversions/dcc-mcp-photocraft.svg)](https://pypi.org/project/dcc-mcp-photocraft/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

PhotoCraft adapter for the [DCC-MCP](https://github.com/dcc-mcp/dcc-mcp-core) ecosystem: lets AI agents inspect and drive [PhotoCraft](https://github.com/storytold/photocraft), the open-source image editor.

<!-- dcc-mcp-coverage-pointer:start -->
<!-- Generated from dcc-mcp-catalog.yml by scripts/generate_adapter_pointer.py in dcc-mcp/dcc-mcp-core. Do not edit by hand. -->
## Part of the DCC Buddy host matrix

**dcc-mcp-photocraft** — Experimental PhotoCraft adapter with native CLI discovery and a
bounded headless image workflow; desktop and Web acceptance remain unqualified.

It is one of **49 host adapters** in the DCC Buddy catalog. Every adapter speaks the
same MCP protocol and builds on the same core runtime contract; each one exposes the
tools its own host needs on top of that.

- [All host adapters and install metadata](https://dcc-mcp.github.io/ecosystem)
- [Host matrix on the core README](https://github.com/dcc-mcp/dcc-mcp-core#readme)
- [Showcase](https://dcc-mcp.github.io/showcase)

This block is generated from the catalog entry in
[`dcc-mcp-catalog.yml`](https://github.com/dcc-mcp/dcc-mcp-core/blob/main/dcc-mcp-catalog.yml).
Re-run the generator after changing the catalog.
<!-- dcc-mcp-coverage-pointer:end -->

## Standard install and enablement

Install the official `dccmcp` CLI first. It is the standard control plane for
adapter discovery, skill loading, tool inspection and calls. The installer places
`dccmcp` on `PATH` and creates the `dcc-mcp-cli` compatibility alias for existing
automation. An AI agent can use the `dcc-mcp` Skill to drive the same CLI.

```bash
curl -fL https://raw.githubusercontent.com/dcc-mcp/dcc-mcp-cli/main/scripts/install-cli.sh -o install-cli.sh
cat install-cli.sh
sh ./install-cli.sh
dccmcp --version
```

```powershell
Invoke-WebRequest https://raw.githubusercontent.com/dcc-mcp/dcc-mcp-cli/main/scripts/install-cli.ps1 -OutFile .\install-cli.ps1
Get-Content -Raw .\install-cli.ps1
& .\install-cli.ps1
dccmcp --version
```

Windows users can also use `winget install --id DccMcp.DccMcpCli --exact`; macOS
users can use `brew tap dcc-mcp/tap && brew install dccmcp`. See the
[CLI repository](https://github.com/dcc-mcp/dcc-mcp-cli) for release details.

`dccmcp` is installed once as the control plane. The Python package below is the
host-side adapter runtime; installing it does not install a desktop integration
or register the adapter with a gateway.

The [Storytold product matrix](docs/storytold/products.md) separates 14 released
creative/document apps and the official Launcher from libraries, placeholders,
backends and older prototypes. This adapter remains the PhotoCraft integration;
existing FilmCraft and PdfCraft adapters retain their own ownership.
The [first integration slice](docs/storytold/integration-slice.md) records the
actual launcher/runtime/desktop boundaries and cross-application handoff gates.

## Why this adapter exists when PhotoCraft already ships an MCP server

**PhotoCraft includes its own MCP server** (`photocraft-cli mcp`), and its documentation shows how to register it directly with an agent. If that is all you need, use it — this package does not replace it.

This adapter adds the things a standalone MCP server does not provide:

- **One control plane across every DCC.** PhotoCraft becomes one entry in the same tool registry as Maya, Blender, Houdini, Nuke and the rest, so an agent discovers and calls it through the same `dccmcp` commands and the same gateway instead of managing a second set of per-app connections.
- **Cross-DCC orchestration.** A workflow can move from PhotoCraft to another host in one session — for example, compositing an edit here and exporting the result elsewhere.
- **Sidecar lifecycle and discovery.** The adapter registers the running instance, reports readiness, and exposes a doctor that distinguishes "PhotoCraft is not installed" from "PhotoCraft is installed but misconfigured".
- **Host detection without Rust.** It finds the `photocraft-cli` binary whether it arrived inside a GUI package or as a standalone archive, on Windows, macOS and Linux.

What it deliberately does **not** do is reimplement PhotoCraft's command set. The installed command table is discovered at runtime. Newly reported commands become visible to discovery without an adapter release; the bounded image workflow exposes only its reviewed typed operations.

## Requirements

- Python 3.9 or newer
- [PhotoCraft](https://github.com/storytold/photocraft) 0.2 or newer — only `photocraft-cli` is required; the desktop app is optional

Typed image editing currently requires POSIX descriptor-relative no-follow file
operations. Windows supports native catalog/document readback but rejects that
editing batch before starting the native engine. Desktop presence or configured
credentials do not establish a qualified live GUI session.

## Installation

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/dcc-mcp/artwork/93d5f7b55ddb6877c1e3857d3e64252e6b17d667/studio/adapters/photocraft/icon-dark.svg">
    <img src="https://raw.githubusercontent.com/dcc-mcp/artwork/93d5f7b55ddb6877c1e3857d3e64252e6b17d667/studio/adapters/photocraft/icon-light.svg" width="32" height="32" alt="" align="middle">
  </picture>
  Use <code>dcc-mcp-photocraft-install</code> to check the external host. The CLI supports headless editing without a desktop session.
</p>

The `dccmcp` CLI from the standard path above is installed separately from this
Python adapter package. Install the adapter runtime with:

```bash
pip install dcc-mcp-photocraft
```

After starting the adapter below, confirm it through the CLI:

```bash
dccmcp list
dccmcp search --query "photocraft document" --dcc-type photocraft
dccmcp describe <tool_slug>
```

Verify the host is reachable:

```bash
dcc-mcp-photocraft-install
```

## Usage

Run the adapter:

```bash
dcc-mcp-photocraft
```

Report the detected host:

```bash
dcc-mcp-photocraft status
```

Ask your agent to inspect a document:

```text
Use dcc-mcp to summarize poster.pcraft.
```

### Configuration

| Variable | Purpose |
| --- | --- |
| `PHOTOCRAFT_CLI` | Path to `photocraft-cli` when it is not on `PATH` |
| `PHOTOCRAFT_APP` | Path to the desktop app binary when it is not on `PATH` |
| `PHOTOCRAFT_LAUNCHER_DATA` | Optional data directory containing the official Launcher's `installed.json`, including portable installs |
| `PHOTOCRAFT_CONTROL_PORT` | The port passed to `photocraft --control <port>`; enables UI actions |
| `PHOTOCRAFT_CONTROL_TOKEN` | The control-channel bearer token |
| `PHOTOCRAFT_CONTROL_TOKEN_FILE` | Path to a file holding the token; preferred, since it keeps the credential off the process command line |
| `PHOTOCRAFT_READ_ROOT` | Read authority forwarded to `photocraft-cli --automation-read-root` |
| `PHOTOCRAFT_WRITE_ROOT` | Write authority forwarded to `photocraft-cli --automation-write-root` |

### Headless and live-UI paths

Most actions run through `photocraft-cli` and need no window, which is what makes them work on a headless server and in CI. The UI actions (`ui_screenshot`, `ui_inspect`) additionally need the desktop app started with:

```bash
photocraft --control 7878 --control-token-file /private/path/photocraft-control.token \
  --automation-read-root /work/project --automation-write-root /work/project
```

Then point `PHOTOCRAFT_CONTROL_PORT` at `7878` and supply the token through `PHOTOCRAFT_CONTROL_TOKEN_FILE`.

Two things about this channel are easy to get wrong:

- **A token is always required.** Upstream makes an `auth` frame the mandatory first request on every connection and refuses to dispatch anything before it succeeds. The port alone is not enough. If you did not pass a token at launch, upstream generated one and wrote it to standard error.
- **The port is yours to choose, and it is configured, not discovered.** Unlike the sibling PdfCraft adapter, PhotoCraft does not write its port to a file — it binds the port you give it. Because every Craft app listens on loopback, pick one that does not collide with the others.

Read and write authority are independent: a read fails without a read root and a write fails without a write root, so grant each one you need at launch.

### Confinement and connected-mode safety (RFC-0015 / RFC-0090)

- **Headless root flags.** `--automation-read-root` (repeatable) and `--automation-write-root` (single directory) apply to `photocraft-cli serve` and `photocraft-cli mcp`, never to one-shot subcommands (`commands`, `info`, `run`). `CliTransport.run` rejects those flags before spawning a subprocess.
- **Scoped adapter operations.** `document_info` requires `PHOTOCRAFT_READ_ROOT` and runs a fixed `serve` batch. `execute_photocraft_image_batch` requires both `PHOTOCRAFT_READ_ROOT` and `PHOTOCRAFT_WRITE_ROOT` and gives its owned native MCP child access only to a private staging directory.
- **Mutually exclusive credentials.** Never set both `PHOTOCRAFT_CONTROL_TOKEN` and `PHOTOCRAFT_CONTROL_TOKEN_FILE` together (upstream exits `2`; `control_channel.read_token` also rejects both without echoing credentials). An empty value counts as unset.
- **Bridge and live auto-connect caveats on `v0.24.6`.** In bridge mode, configure automation roots on the desktop app; passing root flags to `photocraft-cli mcp --bridge` is rejected upstream (exit `2`). However, live probing of `v0.24.6` confirmed two open upstream gaps against [RFC-0015](https://github.com/storytold/craft-contrib/blob/main/rfcs/0015-confined-file-access.md) and [RFC-0090](https://github.com/storytold/craft-contrib/blob/main/rfcs/0090-rule-18-connected-agents.md): `photocraft-cli mcp` (with or without `--headless`) still answers MCP `initialize` when one or both roots are omitted (enforcing denial per file operation instead of refusing startup), and `mcp --bridge` answers `initialize` lazily before confirming the desktop enforces roots.
- **`--headless` compatibility.** PhotoCraft `v0.24.6` added `--headless` on `photocraft-cli mcp` so clients can opt out of auto-connecting to an open window when the desktop app enables `AI-MCP`. The adapter intentionally omits `--headless` in `execute_photocraft_image_batch` to stay compatible with PhotoCraft `v0.2.0` through `v0.15.1` (which do not accept that flag).

## Headless coverage and known gaps (RFC-0052)

Qualified upstream baseline: [storytold/photocraft v0.24.6](https://github.com/storytold/photocraft/releases/tag/v0.24.6) (commit `3d66f4ef4448acd3ff969884df052d4b8cacf2f7`, published `2026-12-10`). Machine-readable receipts, verified checksums, and observed CLI behavior live in [`docs/runtime-qualification.json`](docs/runtime-qualification.json).

- **Menu parity (`v0.24.6`):** `672 / 672` menu items live (`100.0%`).
- **Headless reach (`v0.24.6`, [RFC-0052](https://github.com/storytold/photocraft/blob/v0.24.6/docs/parity-checklist.md)):** `521 yes`, `48 no` (`48 window`, `0 os`, `0 engine-gap`), `0 partial`, `103 unknown`.
- **Unreleased `main` snapshot (not qualified):** commit `a32853ca32c6495efde43f462f4521f61a9d4048` (`2026-12-25`) reports `714 / 718` live menu items and `557 yes`, `57 no` (`53 window`, `0 os`, `4 engine-gap`), `0 partial`, `104 unknown`.
- **Observed `v0.24.6` discovery:** `1,040` commands via `photocraft-cli commands --json`, `961` via MCP `command_list`, `19` `serve` methods, and `20` native MCP tools; all `9` MCP tools and `7` engine commands required by `execute_photocraft_image_batch` passed schema/parameter preflight.
- **Verification boundary:** Windows x64 `v0.24.6` CLI readback passed `14 / 14` checks via `scripts/native_readback.py` (`dcc-mcp-core 0.22.6`). Linux x86_64 bounded round-trip editing is wired into the `Official Linux native image workflow` CI job for `v0.24.6` and should not be treated as qualified until that CI run passes. Windows bounded editing remains disabled by design because POSIX `dir_fd` / `O_NOFOLLOW` publication is unavailable. Desktop GUI control and Web/WASM remain unqualified.

## Promotion readiness criteria

Moving from `Experimental` to a production-supported headless adapter requires:

1. Green `Official Linux native image workflow` CI against the qualified upstream release (`v0.24.6` or newer), covering round-trip save/close/reopen, mask and Curves readback, pixel/container checks, rejection recovery, and process cleanup.
2. Verified Windows and Linux CLI discovery across official portable/installer layouts and Craft Launcher manifest hints.
3. Deterministic error handling for missing binaries, invalid/missing roots, mutually exclusive control credentials, timeouts, and non-replayed partial failures.
4. Closure of upstream RFC-0015 / RFC-0090 startup and connected-mode confinement gaps before qualifying bridged or default live MCP modes.
5. No unexplained regression across bounded round-trip fixtures on supported Python 3.9+ and `dcc-mcp-core >=0.22.2`.

## Host maturity

PhotoCraft is **pre-1.0 software** and upstream describes it as early alpha. Expect the command table to keep changing; discover it at runtime rather than relying on a fixed list.

## Development

```bash
python -m pip install -e ".[dev]"
python -m pytest
ruff check src tests
ruff format --check src tests
```

## License

MIT — see [LICENSE](LICENSE).

## Bounded native image editing

The `photocraft-core` Skill now also exposes `execute_photocraft_image_batch`.
One call owns one fresh headless native MCP process for a typed sequence of:

- `open_png`, `place_png` as an embedded editable Smart Object
- `set_layer`, `mask_rectangle`, `set_mask`, non-destructive `curves`
- `inspect`, `save_project`, `close`, `reopen_project`, `export_png`

The existing five discovery/document/UI tools are retained. This workflow uses
reviewed typed translations, not arbitrary commands or a copy of the complete
upstream catalog. Required command availability and native MCP tool schemas are
checked against the installed host. Engine command parameter documentation is
prose; those arguments use adapter-owned typed checks, not purported live JSON
Schema validation. A new upstream command is not automatically exposed by this
bounded editing tool.

Set `PHOTOCRAFT_CLI`, `PHOTOCRAFT_READ_ROOT` and `PHOTOCRAFT_WRITE_ROOT` before
starting the adapter. Read and write roots may be different. All workflow file
names are relative to their applicable root. The adapter stages original PNGs
without changing them and gives its owned native process access only to its own
staging directory. Output publication never replaces an existing destination.

```json
{
  "steps": [
    {"op":"open_png","document":"poster","input":"original.png","base_layer":"base"},
    {"op":"curves","document":"poster","layer":"tone","points":[[0,0],[128,160],[255,255]]},
    {"op":"save_project","document":"poster","output":"poster.pcraft"},
    {"op":"close","document":"poster"},
    {"op":"reopen_project","document":"poster","output":"poster.pcraft"},
    {"op":"export_png","document":"poster","output":"poster.png"}
  ]
}
```

A batch is not an atomic transaction. On failure or timeout, completed native
steps may have applied; never automatically replay it. Unsaved session state does
not continue across calls. Only unchanged native saves from this same batch may
be reopened; arbitrary external `.pcraft`/PSD imports and general resume are not
exposed. Caller cancellation does not promise rollback. Publication errors report
already-published outputs so they can be inspected rather than overwritten.

Input is bounded RGB/RGBA 8-bit non-interlaced PNG. The initial workflow permits
one open document at a time, up to 48 steps, 16 layers, 4096 pixels per side and
4,194,304 pixels per image, with a 16,777,216 aggregate layer-pixel budget. Input,
output, response and native-session time limits are enforced separately. Secure
file publication requires descriptor-relative no-follow support; unsupported
platforms fail before native editing rather than weakening these guards.

Core 0.22.2 is the tested minimum. The default adapter remains Python 3.9+;
optional live showcase tooling uses Python 3.10+ dependencies. The CLI is
headless native, not the desktop GUI. The current qualification target is
official PhotoCraft `v0.24.6` (Windows x64 readback verified `14 / 14`; Linux
x86_64 bounded round-trip CI updated to `v0.24.6`, pending CI confirmation);
historical `v0.8.2` and `v0.15.1` acceptance records remain linked for
provenance. Other versions are discovered at runtime and are not claimed tested
merely because their schemas are compatible.
See [`docs/runtime-qualification.json`](docs/runtime-qualification.json) and
[native workflow and qualification](docs/native-image-workflow.md).

### Web mode

The released [v0.24.6 web shell](https://github.com/storytold/photocraft/blob/3d66f4ef4448acd3ff969884df052d4b8cacf2f7/apps/photocraft-web/src/web.rs)
provides UI and file flows, but no reviewed exported live-document editing
command dispatcher was found. No Web adapter or maintained source overlay is
introduced here. Native MCP success does not qualify Web/WASM or desktop GUI.
