# Esspressive OS appearance assets

This repository is a standalone, HTTPS-hosted appearance pack for Esspressive
OS. A schema-1 JSON manifest describes the wallpaper and clock/date appearance;
the device downloads that manifest and compact BMF1 glyph batches from the
URLs in it. Fork this repository to host and customize your own assets without
changing firmware.

## Fork and publish

1. Fork this repository on GitHub.
2. Clone your fork and make the appearance changes described below.
3. Publish the manifest and all of its referenced files on the fork's branch.
   GitHub's raw-content URLs have this form:

   ```text
   https://raw.githubusercontent.com/OWNER/EsspressiveOS-assets/BRANCH/FILE
   ```

   Replace `OWNER`, `BRANCH`, and `FILE` with your GitHub username or
   organization, the branch containing the files (usually `main`), and the
   file path. The manifest and every resource it references must be reachable
   over HTTPS. For example, a fork named `my-clock` on branch `main` can use
   `https://raw.githubusercontent.com/your-name/my-clock/main/appearance.json`.
4. Put the fork manifest URL in the device's central `essos.conf` as
   `appearance_manifest_url` (see [Configure the device](#configure-the-device)).

## Manifest and appearance options

`appearance-v1.json` is the editable source template. `appearance.json` is the
published manifest consumed by the device. Both use schema version 1; the
published manifest has no local font `source` entries. Keep the fields and
types aligned with `appearance.schema.json`.

The top-level fields are:

| Field | Meaning |
| --- | --- |
| `schema` | Must be `1`. |
| `wallpaper_url` | HTTPS URL of the wallpaper asset. |
| `font_cache_limit_bytes` | Device cache budget, from 49,152 through 1,572,864 bytes. |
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
