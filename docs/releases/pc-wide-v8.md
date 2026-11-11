[English](#english) · [日本語](#日本語)

## English

**PC-connected DOOM / Freedoom E1M1 for KOWSI KWS-X1. A PC and its server are required throughout play.** Download both the firmware and **[pc-runtime.zip](https://github.com/inuchanbt/apdo-doom-on-kws-x1/releases/download/pc-wide-v8/pc-runtime.zip)**, which contains the PC asset server, Web controller and matching game assets.

### What changed in v8

- The game application now uses Objective Development's **shared CDC-ACM ID `16c0:05e1`**, manufacturer `usb.pd.epr.240w@gmail.com`, product `KWS-X1 DOOM` and serial `KWSX1DOOM05`.
- The updated server checks the complete manufacturer/product strings. On Windows it reads actual English/US USB descriptors through the parent hub, rather than relying on the COM driver's manufacturer label. Automatic discovery and explicit COM selection use the same checks.
- **Update firmware and PC server together.** Older runtime ZIPs cannot discover the new ID. This runtime also recognizes known legacy `c0de:d00d` builds. The OS standard CDC driver is used; no custom driver or compiler is required.
- The 240×135 full-width view, natural proportions, approximately 106° horizontal FOV, complete HUD, Freedoom startup logo, local/PC controls, preview and LCD rotation are retained. No sound, saves or supported map progression.

### Required downloads and startup

1. Download these files from **Assets** below:
   - [kws-x1-doom-cdc-identity-v8.X1C](https://github.com/inuchanbt/apdo-doom-on-kws-x1/releases/download/pc-wide-v8/kws-x1-doom-cdc-identity-v8.X1C): firmware for the meter.
   - [pc-runtime.zip](https://github.com/inuchanbt/apdo-doom-on-kws-x1/releases/download/pc-wide-v8/pc-runtime.zip): matching PC server, browser controls and E1M1 assets.
   - `SHA256SUMS`: checksums for this release's files.
2. Read the [risks and vendor OTA instructions](https://github.com/inuchanbt/apdo-doom-on-kws-x1/blob/pc-wide-v8/docs/FIRMWARE.md), verify the firmware checksum, then update with your own **KWS-X1 OTA Tool V1.0**. Connect directly to the PC without a USB hub. Keep power connected through writing and the first boot.
3. Extract `pc-runtime.zip` completely. Install Python 3.12, open PowerShell in the extracted folder containing `requirements.txt`, and run:

   ```powershell
   python -m pip install -r ./requirements.txt
   ./scripts/play.ps1
   ```

4. Keep the meter connected with a data-capable USB cable and leave the server running. Open its printed local URL, then click **Enable keyboard** for PC controls. Physical buttons remain available. Do not run another asset server at the same time.

### Verified image and limits

The **exact attached firmware** was installed with the manufacturer OTA tool over direct USB on **one Bootloader V1.1 unit**. The tool reported `Upgrade successful!` and `KWS-X1:Write completed.Restart!`. New-ID discovery, actual English/US descriptor matching, explicit COM selection, 20/20 short taps, native input/release, CRC-checked preview and 180°/0° rotation passed. The user confirmed the logo, full-width scene/HUD, physical/PC controls, preview and rotation all normal, with no perceived slowdown. Performance feedback is qualitative, not a controlled FPS comparison. See the [hardware validation record](https://github.com/inuchanbt/apdo-doom-on-kws-x1/blob/pc-wide-v8/docs/validation/usb-cdc-identity.json).

**Risks:** this experimental, unofficial firmware can leave the meter unbootable or damage hardware. It replaces the stock measurement/PD/QC application; electrical behavior and protection functions are unqualified. Leave downstream equipment disconnected. Stock restoration, guaranteed recovery, long-duration stability and independent full flash readback are unverified. Use at your own risk, without warranty. Loss of the PC asset connection stops gameplay.

### Other assets

`README.EN.md` / `README.JA.md`: detailed instructions and risks. `licenses.zip`: license notices. **`corresponding-source.zip`**: tagged project, prepared engine/board/doomgeneric sources and Rust dependency source. Keep the notices with redistributed firmware/data. Manufacturer executables, stock firmware and private calibration/loader data are not included.

The original manufacturer HID loader and update procedure are unchanged. The power-only standalone mini firmware is a separate [v3 release](https://github.com/inuchanbt/apdo-doom-on-kws-x1/releases/tag/standalone-wide-v3); it initializes no USB data interface and needs no new-ID update. Earlier releases retain their original files and checksums.

Firmware SHA-256:

```text
ea3826aea3576ec1106592572115f1b10acf32cfa11e7f246f3c8f19dcb9a3ad
```

---

## 日本語

**KOWSI KWS-X1向けPC接続版DOOM / Freedoom E1M1です。プレイ中もPCとサーバーが必要です。** ファームと **[pc-runtime.zip](https://github.com/inuchanbt/apdo-doom-on-kws-x1/releases/download/pc-wide-v8/pc-runtime.zip)** を両方取得してください。ZIPにPC素材サーバー・Web操作画面・対応ゲーム素材が入っています。

### v8の変更点

- アプリのUSB識別情報を共有CDC-ACM用ID **`16c0:05e1`**へ変更しました。製造者は`usb.pd.epr.240w@gmail.com`、製品名は`KWS-X1 DOOM`、シリアルは`KWSX1DOOM05`です。
- 更新版サーバーは製造者・製品名を完全一致照合します。WindowsではCOMドライバーの製造元表示に頼らず、親USBハブ経由で本体の英語記述子を読み取ります。自動検出と手動COM指定の両方で確認します。
- **ファームとPCサーバーを併せて更新してください。** 古いサーバーZIPは新IDを認識できません。更新版サーバーは既知の旧`c0de:d00d`版も認識します。OS標準のCDCドライバーを使い、専用ドライバーやコンパイラーは不要です。
- 240×135の全幅画面、自然な比率、横の画角約106度、HUD、Freedoom起動ロゴ、本体／PC操作、プレビュー、液晶回転は維持します。音声・セーブ・対応済みのマップ遷移はありません。

### 必要なファイルと起動手順

1. 下の **Assets** から次を取得します。
   - [kws-x1-doom-cdc-identity-v8.X1C](https://github.com/inuchanbt/apdo-doom-on-kws-x1/releases/download/pc-wide-v8/kws-x1-doom-cdc-identity-v8.X1C)：本体へ書き込むファーム。
   - [pc-runtime.zip](https://github.com/inuchanbt/apdo-doom-on-kws-x1/releases/download/pc-wide-v8/pc-runtime.zip)：対応するPCサーバー・Web操作画面・E1M1素材一式。
   - `SHA256SUMS`：このリリースのチェックサム。
2. [リスクと純正OTA更新手順](https://github.com/inuchanbt/apdo-doom-on-kws-x1/blob/pc-wide-v8/docs/FIRMWARE.ja.md)を読み、ファームのハッシュを照合してから、手元の **KWS-X1 OTA Tool V1.0** で更新します。USBハブを避けてPCへ直接接続し、書き込み中と初回起動中は電源を抜かないでください。
3. `pc-runtime.zip`をすべて展開します。Python 3.12を用意し、`requirements.txt`がある展開先でPowerShellを開いて実行します。

   ```powershell
   python -m pip install -r ./requirements.txt
   ./scripts/play.ps1
   ```

4. 本体をデータ対応USBケーブルで接続し、サーバーを動かしたまま、表示されたローカルURLをブラウザーで開きます。**Enable keyboard**でPC操作を有効にしてください。本体ボタンでも遊べます。他の素材サーバーは同時に動かさないでください。

### 確認対象と範囲

**添付したファームそのもの**を、PC直結・純正OTAで **Bootloader V1.1の1台**へ書き込みました。`Upgrade successful!`と`KWS-X1:Write completed.Restart!`を確認し、新ID認識・英語USB記述子の完全一致照合・手動COM指定・短押し20/20回・入力／解除・CRC確認済み映像・180度／0度回転の検証を通過しました。ロゴ・全幅画面／HUD・本体／PC操作・映像・回転がすべて正常で、体感上の速度低下もないとユーザー確認済みです。FPSの比較測定ではありません。[実機検証記録](https://github.com/inuchanbt/apdo-doom-on-kws-x1/blob/pc-wide-v8/docs/validation/usb-cdc-identity.json)も参照してください。

**リスク：** 非公式・実験用で、起動不能やハードウェア損傷の可能性があります。純正の計測・PD/QCアプリを置き換え、電気的な挙動や保護機能は検証していません。下流の機器は接続しないでください。純正復帰、確実な復旧、長時間安定性、独立した全フラッシュ読み戻しは未検証です。無保証・自己責任での使用となり、PCの素材通信が止まるとゲームも停止します。

### その他の添付ファイル

`README.EN.md`／`README.JA.md`：詳細な説明書とリスク。`licenses.zip`：ライセンス表記。**`corresponding-source.zip`**：タグに対応するプロジェクト・準備済みエンジン／基板／doomgeneric・Rust依存コードの対応ソースです。再配布時は各ライセンス表記を保持してください。メーカー製実行ファイル・純正ファーム・個体の校正値／ローダーデータは含みません。

純正HIDローダーと更新手順は維持します。電源だけで動く完全単体ミニ版は別の[v3リリース](https://github.com/inuchanbt/apdo-doom-on-kws-x1/releases/tag/standalone-wide-v3)で、USBデータ通信を起動しないため今回の新ID更新は不要です。以前のリリースのファイル・チェックサムはそのまま保持します。

ファームのSHA-256：

```text
ea3826aea3576ec1106592572115f1b10acf32cfa11e7f246f3c8f19dcb9a3ad
```
