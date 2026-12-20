# Esspressive OS appearance assets

This GitHub repository hosts the default manifest and batched font glyph data consumed by Esspressive OS over HTTPS.

- `appearance.json`: live default appearance manifest (schema 1).
- `font-clock.bmf`, `font-date.bmf`: CRC-checked BMF1 4-bit-alpha batches for only `0123456789:-`.
- `appearance.schema.json`, `appearance-v1.json`: schema and editable source template.
- `fonts/`: upstream Fantasque Sans Mono Regular/Bold source files; see `FantasqueSansMono-LICENSE.txt`.

## Regenerate

With Python and Pillow installed, from the repository root run:

```sh
python tools/build_appearance_assets.py appearance-v1.json --output generated-appearance
```

Set the generated manifest `clock.batch_url` and `date.batch_url` to the raw GitHub URLs for the generated batches, then publish the resulting manifest as `appearance.json` alongside both `.bmf` files. Preserve font-source licensing notices. Other fonts can be used by changing the source paths, family, weight and size in the source manifest.

In Esspressive OS set `appearance_manifest_url` to the raw HTTPS URL, e.g. `https://raw.githubusercontent.com/OWNER/EsspressiveOS-assets/main/appearance.json`, via the ignored `essos.conf`, setup WebUI or serial `manifest <https-url>` command.
