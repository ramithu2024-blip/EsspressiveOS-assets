# Esspressive OS appearance assets

This repository is a standalone, HTTPS-hosted appearance pack for Esspressive
OS. A schema-1 JSON manifest describes the wallpaper and clock/date appearance;
the device downloads that manifest and compact BMF1 glyph batches from the
URLs in it. Fork this repository to host and customize your own assets without
changing firmware.

The repository also contains the normal setup WebUI in `webui/`. Firmware
should keep its small embedded recovery portal for recovery/network setup;
normal UI files belong here and are fetched from a configured HTTPS source.
Treat downloaded HTML, CSS, scripts, and manifests as untrusted input unless
the user has explicitly selected a source they trust. HTTPS protects transport,
not the publisher or the contents.

## Fork and publish

1. Choose an HTTPS static host you trust (a Git hosting raw-content endpoint
   is one option), or fork this repository there.
2. Clone your fork and make the appearance changes described below.
3. Publish the manifest and all of its referenced files on the fork's branch.
   A generic static HTTPS URL has the form:

   ```text
    https://HOST/PATH/FILE
   ```

   The manifest and every resource it references must be reachable over HTTPS.
   For this repository on GitHub, for example, the URL is
   `https://raw.githubusercontent.com/OWNER/EsspressiveOS-assets/main/appearance.json`.
4. Put the fork manifest URL in the device's central `essos.conf` as
   `appearance_manifest_url` (see [Configure the device](#configure-the-device)).

## Manifest and appearance options

Use `appearance.schema.json` as the normative schema. Resource names should
identify their format and role (for example, `wallpaper-<sha256>.rgb565be` and
`clock-<sha256>.bmf`). Compute SHA-256 over the exact published bytes and use
the full lowercase 64-character digest in both the filename and any manifest
identifier field. Content-addressed names avoid stale-cache ambiguity; when
updating bytes, publish a new name and update all referring URLs. Existing
`appearance.json`, `font-clock.bmf` and `font-date.bmf` are retained for
compatibility with current firmware/BMF1 consumers.

### WebUI files

`webui/index.html` and `webui/style.css` are the normal setup UI source assets.
The checked-in `index-20627cf5f867fdbf747bda736aa4a7bc63f8a84dd6314fc953dbf7cafa2ba1b1.html`
and `style-bf432bbdc9a8bfcc13c0d12ff1ec47de5054d3bcf1c29442ffc1fa494c1ac843.css`
files are content-addressed snapshots (SHA-256 of exact file bytes); their HTML
links to the matching stylesheet. Keep unhashed source names in this
repository for editing, and regenerate the snapshots and digest suffixes
whenever source bytes change. Serve files as `text/html; charset=utf-8` and
`text/css; charset=utf-8`.
The embedded recovery page remains firmware-owned and should not be replaced
by a downloaded UI when the configured source is unavailable or untrusted.

The UI form currently exposes Wi-Fi credentials and the asset repository,
branch, manifest URL, and wallpaper URL. Clock/date font, colour, size,
position, and cache budget are appearance-manifest settings (see below).
Firmware integration must validate inputs and must not treat downloaded
content as trusted executable code merely because it arrived over HTTPS.

### Settings API used by the hosted UI

The UI uses the versioned device endpoint `https://DEVICE/api/v1/settings`:

* `GET` returns a JSON settings object; it must never include Wi-Fi passwords
  or other secret values.
* `PUT` accepts the complete settings object and returns the updated object
  (or `204 No Content`). Fields unknown to this UI are preserved on save.
* If protected, the device challenges with `401`/`403`. The page then prompts
  for the device API password and retries using
  `Authorization: Bearer <password>`. Do not put credentials in URLs, settings
  JSON, local storage, cookies, or the hosted static files. The password is
  kept in page memory only while a request is made and is cleared after save
  or disconnect. It is cleared after every request, so a later save prompts
  again.

The UI rejects non-HTTPS device origins and sends no cross-origin credentials.
The device must allow the hosted origin via CORS when serving it from a
different host. Firmware implementations should enforce authentication on
both methods and return secrets neither in GET nor in errors. This repository
documents the frontend contract; it does not implement the device API.

`webui/assets-manifest.json` lists the published HTML/CSS filenames and their
SHA-256 digests. Verify each downloaded file against its manifest digest before
trusting a cached copy. The index snapshot links directly to the hashed CSS.

## Related repositories

* [EsspressiveOS firmware](https://github.com/ramithu2024-blip/EsspressiveOS)
  owns the device, configuration workflow, and embedded recovery portal.
* [EsspressiveOS app](https://github.com/ramithu2024-blip/EsspressiveOS-app)
  contains the companion application.

`appearance-v1.json` is the editable source template. `appearance.json` is the
published manifest consumed by the device. Both use schema version 1; the
published manifest has no local font `source` entries. Keep the fields and
types aligned with `appearance.schema.json`.

The top-level fields are:

| Field | Meaning |
| --- | --- |
| `schema` | Must be `1`. |
| `wallpaper_url` | HTTPS URL of the wallpaper asset. |
| `font_cache_limit_bytes` | Device cache budget, from 49,152 through 1,048,576 bytes. |
| `clock` | Clock font and placement settings. |
| `date` | Date font and placement settings. |

Each `clock` and `date` object has `family`, `weight`, `size`, `color`,
`center_x`, `baseline_y`, and `batch_url`. The source template additionally
has `source`, used only by the generator.

* **Colour:** Set `color` to a six-digit RGB hex string such as `"#cdd6f4"`.
* **Font family and weight:** Set the descriptive `family` and `weight` fields
  to match the font file you choose. The generator selects the actual face
  using `source`; these descriptive fields do not load a font on-device.
* **Font size:** Set `size` to an integer from 1 through 64. It is the raster
  size in pixels and affects the generated glyphs, so rerun the generator after
  changing it.
* **Position/layout:** `center_x` is the horizontal center coordinate and
  `baseline_y` is the text baseline. Coordinates are integer pixels from 0 to
  239 on the 240×240 display. Adjust clock and date independently.
* **Wallpaper:** Change `wallpaper_url` to an HTTPS URL for the wallpaper
  binary supported by the firmware. The bundled
  `storm-240x240-rgb565be.bin` is a 240×240 RGB565 big-endian image; use a
  compatible 240×240 RGB565 big-endian asset for a replacement.

## Generate optimized BMF1 font batches

The included `tools/build_appearance_assets.py` uses Python 3 and Pillow. It
reads local font files referenced by `source` in the input manifest and emits
only the characters `0123456789:-`, which cover the clock and date. Coverage is
quantized to 4-bit alpha and packed into BMF1 records with a CRC-32, keeping the
downloaded batches small.

Install Pillow in your Python environment if needed, then run from the
repository root:

```sh
python -m pip install Pillow
python tools/build_appearance_assets.py appearance-v1.json --output generated-appearance
```

The output directory contains:

* `font-clock.bmf`
* `font-date.bmf`
* `appearance-v1.json`

The generated manifest removes the local `source` fields and sets each
`batch_url` to the corresponding relative filename. Before publishing, copy
the two `.bmf` files into the directory where the public manifest will live,
and copy the generated manifest there as `appearance.json`. In that published
manifest, replace each relative `batch_url` with the complete raw HTTPS URL of
the matching batch in your fork, for example:

```json
"batch_url": "https://raw.githubusercontent.com/OWNER/EsspressiveOS-assets/main/font-clock.bmf"
```

Do this separately for `clock` and `date`, using `font-date.bmf` for the date.
Also set `wallpaper_url` to the raw HTTPS URL of the wallpaper in your fork if
you are hosting a custom one. Keep the source template (`appearance-v1.json`)
with valid local `source` paths so you can reproduce the BMF1 files later.

### Font source licensing

Only publish fonts you are permitted to use and redistribute. Keep the source
font and its license/notices in the fork when required by that license; include
attribution or other required notices with your assets. The bundled
Fantasque Sans Mono Regular and Bold files are from upstream v1.8.0 and are
covered by the SIL Open Font License 1.1; see
[`FantasqueSansMono-LICENSE.txt`](FantasqueSansMono-LICENSE.txt) and
[`ASSET_NOTICES.md`](ASSET_NOTICES.md). Custom fonts remain subject to their
own terms. The bitmap batches are generated from the fonts, so preserve
applicable license notices when distributing those batches as well.

## Configure the device

In your **firmware repository**, copy `essos.conf.example` to the local,
central `essos.conf` if you do not already have one. Set the owner/repository
and branch of your fork:

```ini
assets_repository=OWNER/REPOSITORY
assets_branch=BRANCH
```

The firmware resolves the manifest automatically as
`https://raw.githubusercontent.com/OWNER/REPOSITORY/BRANCH/appearance.json`.
You normally do not need to set a manifest URL directly. If you need a
different manifest location, `appearance_manifest_url=https://...` is an
optional explicit override. The setup WebUI exposes the repository and branch
settings too; the serial `manifest <https-url>` command can set an explicit
URL override.

The `essos.conf` file is local configuration and should not be committed; it
may contain Wi-Fi credentials. Stage/install it using the firmware
repository's documented configuration workflow. Do not add these device
settings to this assets repository: use the firmware repository's central
`essos.conf` to select your fork and branch.

## Files

* `appearance.json` — currently published default manifest.
* `appearance-v1.json` — editable generator input template.
* `appearance.schema.json` — schema-1 manifest schema.
* `font-clock.bmf`, `font-date.bmf` — default BMF1 4-bit-alpha batches.
* `tools/build_appearance_assets.py` — BMF1 batch generator.
* `fonts/`, `FantasqueSansMono-LICENSE.txt`, `ASSET_NOTICES.md` — font sources
  and asset notices.
