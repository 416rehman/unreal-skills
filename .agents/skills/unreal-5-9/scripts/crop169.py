"""Crop the center 16:9 region of a constrained camera capture. Requires Pillow."""
import argparse
from pathlib import Path

from PIL import Image, ImageStat


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("width", type=int, nargs="?", help="optional output width in pixels")
    args = parser.parse_args()
    if args.source.resolve() == args.destination.resolve():
        parser.error("choose a separate output path to preserve the source capture")
    if args.width is not None and args.width < 2:
        parser.error("output width must be at least two pixels")
    with Image.open(args.source) as source:
        image = source.convert("RGB")
    width, height = image.size
    crop_width = min(width, height * 16 // 9)
    crop_height = min(height, width * 9 // 16)
    if not crop_width or not crop_height:
        parser.error("source is too small to contain a 16:9 region")
    left, top = (width - crop_width) // 2, (height - crop_height) // 2
    image = image.crop((left, top, left + crop_width, top + crop_height))
    if args.width:
        image = image.resize((args.width, args.width * 9 // 16), Image.Resampling.LANCZOS)
    image.save(args.destination)
    red, green, blue = ImageStat.Stat(image).mean
    luma = (0.2126 * red + 0.7152 * green + 0.0722 * blue) / 255
    print(f"{args.destination}: {image.width}x{image.height} mean RGB=({red:.0f},{green:.0f},{blue:.0f}) luma={luma:.3f}")


if __name__ == "__main__":
    main()
