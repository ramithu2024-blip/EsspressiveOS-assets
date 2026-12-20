# System asset notices

## Fantasque Sans Mono

The bitmap clock glyphs in `fantasque-clock-font.bin` are rasterized from
Fantasque Sans Mono Bold at 64px; the 16px date glyphs use Fantasque Sans Mono
Regular. Both are from upstream release v1.8.0:
<https://github.com/belluzj/fantasque-sans/releases/tag/v1.8.0>.
The upstream SIL Open Font License 1.1 notice is preserved in
`FantasqueSansMono-LICENSE.txt`. The host generator includes only the glyphs
used by the on-device clock and date and converts them to compact 1-bit maps.

## Storm wallpaper

`storm-240x240-rgb565be.bin` is a center-cropped, Lanczos-resized and RGB565
big-endian conversion of `storm.jpg` from
<https://github.com/orangci/walls-catppuccin-mocha>.
The upstream repository describes these wallpapers as collected works by
third-party artists, and does not identify a license for this image. No
copyright ownership or additional license is claimed here. Original rights
remain with the respective rights holder; the source author requests contact
for attribution or removal.

## Regeneration

Run `python tools/make_system_assets.py` from the project root to regenerate
all binary assets, or add `--font-only` to regenerate just the font pack and
licence.
