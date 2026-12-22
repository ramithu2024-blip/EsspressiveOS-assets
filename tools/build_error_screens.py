#!/usr/bin/env python3
"""Render original 240x240 PNG and RGB565BE screens for HTTP status codes."""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

MESSAGES = {
  400: ("Bad request", "Check the request and try again."),
  401: ("Authentication needed", "Sign in, then retry."),
  403: ("Access denied", "You do not have permission."),
  404: ("Not found", "Check the address and try again."),
  429: ("Slow down", "Too many requests. Try later."),
  500: ("Server error", "The server hit a problem."),
  501: ("Not supported", "This request is not supported."),
  503: ("Service unavailable", "Try again in a little while."),
}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('error-screens'))
    args=parser.parse_args(); args.output.mkdir(parents=True,exist_ok=True)
    try: bold=ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSans-Bold.ttf',16); regular=ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSans.ttf',12)
    except OSError: bold=ImageFont.load_default(); regular=bold
    for code,(title,body) in MESSAGES.items():
        im=Image.new('RGB',(240,240),(18,20,28)); d=ImageDraw.Draw(im)
        d.rounded_rectangle((18,18,222,222),radius=14,outline=(72,78,98),width=2)
        d.text((120,60),str(code),font=bold,fill=(137,220,235),anchor='mm')
        d.line((84,83,156,83),fill=(72,78,98),width=2)
        d.text((120,108),title,font=bold,fill=(205,214,244),anchor='mm')
        d.multiline_text((120,145),body,font=regular,fill=(166,173,200),anchor='mm',align='center',spacing=4)
        d.text((120,192),'HTTP ERROR',font=regular,fill=(127,132,153),anchor='mm')
        im.save(args.output/f'http-{code}.png',optimize=True)
        # Firmware-friendly row-major RGB565, high byte first. Quantize each
        # channel by dropping its low bits; do not use Pillow's endian-specific
        # raw mode, whose byte order varies by platform.
        pixels = bytearray()
        raw = im.tobytes()
        for offset in range(0, len(raw), 3):
            red, green, blue = raw[offset:offset + 3]
            rgb565 = ((red >> 3) << 11) | ((green >> 2) << 5) | (blue >> 3)
            pixels.extend((rgb565 >> 8, rgb565 & 0xff))
        (args.output/f'http-{code}.rgb565be').write_bytes(pixels)

if __name__=='__main__': main()
