# Build and source reconstruction

Current PC source builds use shared CDC identity `16c0:05e1` and exact manufacturer/product matching. Update the PC server together with the firmware; see [USB identity and migration](USB-IDENTITY.md). The standalone mini application still initializes no USB data interface. These source changes do not replace previously published firmware/runtime files. The new identity passed direct-PC vendor OTA, enumeration, controls, preview and rotation checks on one Bootloader V1.1 unit; see the USB identity validation record.

The supported, tested workflow is Windows with PowerShell, Python 3.12, Rust's `stable-x86_64-pc-windows-gnu` toolchain, and LLVM-MinGW. The experiment used Rust 1.99.1 and LLVM-MinGW 20261020 UCRT x86_64. Those are recorded tool versions, not a claim that every newer or older toolchain works.

## 1. Install tools

- Git and Python 3.12, available on PATH or configured explicitly.
- Rustup, then the GNU host toolchain and ARM target:

```powershell
rustup toolchain install stable-x86_64-pc-windows-gnu
rustup target add --toolchain stable-x86_64-pc-windows-gnu thumbv7em-none-eabihf
python -m pip install -r requirements.txt
```

- Extract [LLVM-MinGW](https://github.com/mstorsjo/llvm-mingw/releases) with Clang, `llvm-ar`, `llvm-nm`, and `llvm-dlltool`. Either use `tools/llvm-mingw-20261020-ucrt-x86_64/` or set `APDO_LLVM_BIN` to its `bin` directory.

`scripts/env.ps1` uses standard Rustup/Cargo locations and respects existing environment variables. It does not depend on another project directory. Optional machine-local overrides:

```powershell
New-Item -ItemType Directory -Force local
Copy-Item config/tools.example.ps1 local/tools.ps1
# Edit local/tools.ps1 to point to your LLVM and Python executables.
. .\scripts\env.ps1
```

`KWS_PYTHON` is one Python executable path, without command-line arguments. `CARGO_HOME` and `RUSTUP_HOME` can be set for nonstandard installations. `local/` is ignored by Git.

## 2. Reconstruct fixed sources

```powershell
& $env:KWS_PYTHON scripts\prepare-sources.py
```

This obtains the exact board, DMC100-Doom, and doomgeneric revisions from `SOURCE_LOCK.json`, applies `patches/dmc100-doom.patch`, and stages the board adapters from `overlays/firmware/`. It refuses a different HEAD, a non-repository source directory, or conflicting edits. It never resets or deletes an existing checkout.

Board dependencies are fixed by `locks/board.Cargo.lock`. The staging script accepts the upstream version, its exact generated result, or the previous staged hash saved in `artifacts/staged-hashes.json`. The latter lets a later adapter revision replace the known previous revision while preserving unrelated edits.

Verify prepared sources without writing or fetching:

```powershell
& $env:KWS_PYTHON scripts\prepare-sources.py --check
```

Source preparation does not require a stock application, bootloader dump, device serial, recovery backup, or USB device.

## 3. Generate Freedoom data

```powershell
.\scripts\prepare-data.ps1
```

The converter obtains Freedoom 0.13.0 and checks the upstream release ZIP's SHA-256 before extraction. To use a local copy:

```powershell
.\scripts\prepare-data.ps1 -FreedoomZip C:\Downloads\freedoom-0.13.0.zip
```

It generates the engine's `gen/` files and `vendor/dmc100-doom/build/packs/E1M1/DOOM.DAT`. The final pack must be exactly **2,802,000 bytes** with SHA-256:

```text
6b25a4f1adb6f1f1f5f42226c272b93ccff4f356ac8d7034cf83712b2da70c08
```

The pinned 179-page subset is already included under `overlays/firmware/` with its Freedoom license and credits in `notices/`. Staging validates its size and hash. Normal builds do not reselect pages. `pin-assets.py` is an optimization-development tool: it uses a recorded host-engine trace, and changing its output requires updating the source lock and revalidating the firmware.

## 4. Build and audit

```powershell
.\scripts\build.ps1 -Name kws-x1-doom
```

The script:

1. Stages the board adapters and compiles the C engine for Cortex-M4 hard-float.
2. Builds the firmware, first-boot unpacker, packer, and flasher.
3. Creates `artifacts/kws-x1-doom.X1C` without replacing an existing output.
4. Audits the image against the linked ELFs and runs the flasher's `--dry-run`.
5. Saves the SHA-256 and matching firmware/unpacker ELFs alongside the image.

No build step opens USB. The firmware starts at `0x10000`; selected engine functions and pinned asset pages occupy the existing upper application region. The packer computes the earliest sector-aligned stream position that preserves unread compressed data during unpacking. It retains the upstream erase-margin guard, rehearses the same decoder used by the device, and compares the full decompressed output with both linked regions.

On the PC performance branch, the C engine defaults to `-O2`, a 4 KiB short-record cache and input sampling before simulation. Render functions use main flash to leave room for pinned assets in upper flash. The firmware package also uses Rust `opt-level=2` for asset decoding/page lookup; dependencies retain the upstream size profile. Comparison flags and measured size/replay results are documented in [PC-PERFORMANCE.md](PC-PERFORMANCE.md).

See [RECOVERY.md](RECOVERY.md) for the separate device-update procedure.

## 5. Offline validation

```powershell
.\scripts\test.ps1
```

This runs the real host engine for 140 frames, verifies asset protocol framing and failure handling, round-trips every Freedoom page through the Python encoder and Rust decoder, checks cache allocation/eviction, replays engine reads, and runs the board packer's/container tests. v4 also checks local HTTP input/session boundaries, queued/expired controls, BMP output, fragmented asset/control/preview traffic, and firmware preview sampling. The HTTP tests briefly listen and connect on loopback; USB is never opened. Cargo may download locked dependencies on the first run; after fetching them, `CARGO_NET_OFFLINE=true` can enforce offline dependency use.

A separate real-engine regression fills the tic-command buffer, queues a short forward press/release at the rejected-poll boundary, and verifies that the input survives and moves the player.

The performance branch also tests turn press/release after a simulated 100 ms draw, and checks the short-record cache against actual pack bytes at line/EOF boundaries and across 140 real game frames.

These checks do not emulate the MCU, panel, USB controller, or bootloader. See [VALIDATION.md](VALIDATION.md) for the actual hardware evidence and its limits.

## Startup logo and binary releases

The startup banner uses the original Freedoom 0.13.0 Phase 1 `M_DOOM` logo. `scripts/extract-splash.py` reproduces the checked-in indexed RGB565 asset from the hash-verified official release ZIP; use `--zip PATH --check` to verify it without changing files. Provenance is in `overlays/firmware/freedoom-banner.json`, and Freedoom notices remain in `notices/`. Source staging checks the asset hash. The host tests compare every rendered LCD pixel with the original logo, including its black margins and palette colors.

The 216×50 banner uses the existing 240×135 indexed frame, appears for at least 1.2 seconds, and remains visible during the PC server wait. The game clears its indices before engine initialization; there is no banner rendering in the gameplay loop.

`scripts/package-release.py` packages an already-audited image from a clean source commit, with checksums, bilingual risk/update instructions, licenses, complete prepared board/engine/doomgeneric source and cached Rust dependency sources. It also creates the PC runtime/data ZIP for the PC release. It neither opens USB nor publishes anything. Release assets are uploaded separately after hardware confirmation; manufacturer software and private recovery data are excluded. See [FIRMWARE.md](FIRMWARE.md).
