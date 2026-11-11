# USB identity and migration

[English](#english) · [日本語](#日本語)

## English

Implementation paths below refer to the [pc-wide-v8 source tag](https://github.com/inuchanbt/apdo-doom-on-kws-x1/tree/pc-wide-v8); the default branch retains the earlier game-source baseline.

PC release v8, verified on 2026-11-11, uses Objective Development's shared
**CDC-ACM** identity for the PC-connected DOOM application:

| Descriptor | Exact value |
| --- | --- |
| VID:PID | `16c0:05e1` |
| Manufacturer, English/US (`0409`) | `usb.pd.epr.240w@gmail.com` |
| Product | `KWS-X1 DOOM` |
| Serial | `KWSX1DOOM05` |
| Driver and application protocol | OS standard CDC-ACM / `usbser`, existing protocol 5 |

This follows the same shared-ID policy as T3P/KM003C. Their generic HID
interfaces use `16c0:05df`; the KWS-X1 keeps its existing CDC byte-stream
transport and uses the ID reserved for that class. No HID conversion,
custom kernel driver or application framing change is needed.

The [shared-ID conditions](https://github.com/obdev/v-usb/blob/master/usbdrv/USB-IDs-for-free.txt)
require manufacturer/product descriptors, a controlled email/domain retained
while devices remain in use, full string matching by the host and the OS's
default class driver. The maintainer uses the same controlled email as the
T3P/KM003C projects, with a distinct product name. Their
[FAQ](https://github.com/obdev/v-usb/blob/master/usbdrv/USB-ID-FAQ.txt)
also permits other USB implementations. This is a shared identity, not an
exclusive allocation, USB-IF certification or manufacturer endorsement.

### Both sides must match

The firmware strings and ID are in `overlays/firmware/usb_identity.rs`;
the host matcher is in `scripts/usb_identity.py`. New shared-ID applications
are admitted only when VID/PID, both complete strings and the protocol serial
match. Missing strings, prefix/substring matches and other products are rejected.
The check applies to automatic discovery **and explicit COM selection**, and is
repeated before opening the serial connection. Descriptors select an application;
they do not authenticate physical hardware.

On Windows, pySerial's manufacturer field can be the driver's registry value,
rather than USB `iManufacturer`. `scripts/usb_windows.py` maps the selected COM
port to its USB device and reads the actual English/US descriptors through its
parent USB hub. It checks the device VID/PID and serial again and closes the hub
handle after the read. Only standard descriptor requests are sent: no driver
replacement, application command, firmware update or registry write. Failure to
read or uniquely map descriptors rejects the connection rather than weakening
the match. Linux/macOS use pySerial's USB manufacturer/product properties;
those platforms are not qualified by this Windows build check.

### Migration and scope

Build/install the new PC firmware **and update the PC server files together**.
An older `pc-runtime.zip` only searches for the old ID and cannot discover a
new-ID device. The updated runtime requires `usb_identity.py` and
`usb_windows.py` alongside `usb_link.py`; `requirements.txt` is unchanged.
Web controls, preview, rotation and the protocol-5 byte stream are unchanged.
No performance improvement or equivalent measured performance is claimed until
hardware testing.

The updated host retains a **host-only compatibility path** for already installed
`c0de:d00d` builds, selected by their exact known serials: `KWSX1DOOM01` for
protocols 1–3, `KWSX1DOOM04` for protocol 4 and `KWSX1DOOM05` for protocol 5.
New firmware no longer advertises that development ID. Multiple matching meters
require explicit COM selection; unknown applications and the native update
loader are not probed with game packets.

The original manufacturer HID loader (`1105:000a`), X1C format, OTA procedure,
protected flash boundaries and game assets are unchanged. The fully standalone
mini application initializes no USB data interface, so it needs no VID/PID
change. The new PC release is v8; already published v7r2/v3 assets remain historical
builds and retain their original checksums.

### Verification status

Offline checks cover exact shared identity, cross-project/prefix rejection,
legacy migration, explicit-port validation, ambiguity, missing English strings,
malformed descriptors, COM-to-device mapping and handle cleanup, plus the existing
controller/protocol tests.

The exact v8 release image was installed through **KWS-X1 OTA Tool V1.0**
on one directly connected **Bootloader V1.1** unit. The tool showed
`Upgrade successful!` and `KWS-X1:Write completed.Restart!`. Windows enumerated
`16c0:05e1` on `COM16`. The driver's manufacturer label was `Microsoft`, while
standard descriptor reads through the parent hub returned the exact controlled
email, `KWS-X1 DOOM` and `KWSX1DOOM05` in English/US. Automatic discovery,
explicit COM selection and the pre-open recheck all passed.

Native/API checks acknowledged **20/20** 10 ms menu taps (187–438 ms observed
API-to-menu delays), movement/turn/fire/use and release, CRC-checked 160×90
captures, and 180°/0° rotation. The checks ended with menu closed, applied input
zero and preview enabled. The user then confirmed the logo, full-width scene/HUD,
physical buttons, PC controls, preview and rotation, and reported no noticeable
slowdown. This feedback is qualitative; no controlled FPS comparison or endurance
qualification was performed. Stock restoration and independent full flash readback
remain outside this test's scope.

All 24 Python controller/identity tests, 16 Rust optimization/mapper tests,
140 real engine frames, the complete 2,737-page decoder check and nine container
regressions passed. The `kws-x1-doom-cdc-identity-v8.X1C` release image passed its
exact decompression/layout audit and flasher dry-run. Its linked main/upper sizes
are 184,140 / 150,944 bytes, within the existing write bounds. Image hash and
explicit hardware limitations are in [the validation record](validation/usb-cdc-identity.json).

## 日本語

2026-11-11のソース更新では、PC接続版を共有CDC-ACM用ID **`16c0:05e1`**へ変更します。
T3P／KM003Cと同じ共有IDの利用条件に従い、KWS-X1の既存CDC通信を維持する方針です。
両機種の汎用HID用`16c0:05df`とは、USBのクラスに応じて使い分けます。

製造者文字列は`usb.pd.epr.240w@gmail.com`、製品名は`KWS-X1 DOOM`、
シリアルは`KWSX1DOOM05`です。製造者のメールアドレスはビルドが使われている間、
管理者が継続して管理します。PC側ではVID/PIDだけでなく文字列全体を照合し、
欠落・前方一致・他機種を拒否します。手動COM指定も同じ照合を通します。

WindowsのCOMポートの製造元表示がUSB記述子と異なる場合に対応し、親USBハブ経由で
実際の英語記述子を読み取ります。ドライバーの置き換えやレジストリーの変更は行わず、
読み取れない場合は照合を緩めず接続を拒否します。

新ファームと新しいPCサーバーを組み合わせて使用してください。従来配布の
`pc-runtime.zip`は新IDを見つけられません。更新版サーバーには`usb_identity.py`と
`usb_windows.py`も必要です。更新版サーバーは旧`c0de:d00d`の既知シリアルを認識し、
既存インストールにも対応します。Web操作・プレビュー・回転・プロトコル5は維持します。

純正HID更新ローダー、OTA手順、X1C形式、保護領域は変更しません。完全単体ミニ版は
USBデータ通信を起動しないため、ID変更は不要です。公開済みのv7r2／v3ファイルは
過去の検証対象として保持し、今回のソース変更で差し替えません。

机上テストとARMビルド後、PC直結・純正OTAで新ID版を書き込み、Bootloader V1.1の
実機1台で認識・操作・映像・回転を確認しました。Windowsの製造元表示はMicrosoft
でしたが、親ハブから本体の英語記述子を正しく読み、メール・製品名・シリアルを完全
一致照合できました。10msの短押し20回はすべてネイティブのメニュー状態へ反映しました。
本体画面・本体ボタン・PC操作・映像・回転がすべて正常で、体感上の速度低下もないと
ユーザー確認済みです。FPS比較・長時間安定性・純正復帰・独立した全フラッシュ読み戻し
の検証ではありません。[実機検証記録](validation/usb-cdc-identity.json)も参照してください。
