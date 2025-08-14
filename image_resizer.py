import os
import argparse
from pathlib import Path
from PIL import Image, UnidentifiedImageError

SUPPORTED_EXTS = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.tif', '.tiff', '.gif'}

def ensure_dir(path: Path):
    path.mkdir(parents=True, exist_ok=True)

def pil_format_from_choice(choice: str, src_suffix: str) -> str:
    if choice and choice.lower() != 'keep':
        m = choice.lower()
        if m == 'jpg':
            return 'JPEG'
        if m == 'png':
            return 'PNG'
        if m == 'webp':
            return 'WEBP'
        raise ValueError(f'Unsupported format: {choice}')
    ext = src_suffix.lower()
    if ext in ('.jpg', '.jpeg'):
        return 'JPEG'
    if ext == '.png':
        return 'PNG'
    if ext == '.webp':
        return 'WEBP'
    if ext in ('.tif', '.tiff'):
        return 'TIFF'
    if ext == '.bmp':
        return 'BMP'
    if ext == '.gif':
        return 'GIF'
    return 'PNG'

def out_suffix_from_format(fmt: str) -> str:
    mapping = {
        'JPEG': '.jpg',
        'PNG': '.png',
        'WEBP': '.webp',
        'TIFF': '.tiff',
        'BMP': '.bmp',
        'GIF': '.gif'
    }
    return mapping.get(fmt, '.png')

def composite_on_white(img: Image.Image) -> Image.Image:
    if img.mode in ('RGBA', 'LA') or (img.mode == 'P' and 'transparency' in img.info):
        bg = Image.new('RGB', img.size, (255, 255, 255))
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        bg.paste(img, mask=img.split()[-1])
        return bg
    return img.convert('RGB') if img.mode != 'RGB' else img

def resize_image(img: Image.Image, width: int, height: int, exact: bool) -> Image.Image:
    if exact:
        return img.resize((width, height), Image.LANCZOS)
    copy = img.copy()
    copy.thumbnail((width, height), Image.LANCZOS)
    return copy

def process_one(src: Path, dst_dir: Path, width: int, height: int, fmt_choice: str,
                quality: int, exact: bool, suffix: str):
    try:
        with Image.open(src) as img:
            target_fmt = pil_format_from_choice(fmt_choice, src.suffix)
            out_img = resize_image(img, width, height, exact)

            if target_fmt == 'JPEG':
                out_img = composite_on_white(out_img)

            out_name = src.stem + (suffix or '') + out_suffix_from_format(target_fmt)
            out_path = dst_dir / out_name

            save_kwargs = {}
            if target_fmt in ('JPEG', 'WEBP'):
                save_kwargs['quality'] = quality
                save_kwargs['optimize'] = True
            if target_fmt == 'JPEG':
                save_kwargs['progressive'] = True

            out_img.save(out_path, format=target_fmt, **save_kwargs)
            print(f"[OK] {src} -> {out_path} ({out_img.size[0]}x{out_img.size[1]}, {target_fmt})")
    except UnidentifiedImageError:
        print(f"[SKIP] Not an image or unsupported: {src}")
    except Exception as e:
        print(f"[ERR] {src}: {e}")

def iter_files(input_dir: Path, recursive: bool):
    if recursive:
        yield from (p for p in input_dir.rglob('*') if p.is_file())
    else:
        yield from (p for p in input_dir.glob('*') if p.is_file())

def main():
    parser = argparse.ArgumentParser(description="Batch Image Resizer & Converter (Task 7)")
    parser.add_argument('input_dir', help='Folder containing images')
    parser.add_argument('-o', '--output', default='output', help='Output folder (default: ./output)')
    parser.add_argument('--width', type=int, required=True, help='Target width in pixels')
    parser.add_argument('--height', type=int, required=True, help='Target height in pixels')
    parser.add_argument('--format', default='keep', choices=['keep', 'jpg', 'png', 'webp'],
                        help='Output format (default: keep original)')
    parser.add_argument('--quality', type=int, default=85, help='Quality for JPEG/WEBP (default: 85)')
    parser.add_argument('--recursive', action='store_true', help='Process subfolders recursively')
    parser.add_argument('--exact', action='store_true', help='Force exact WxH (ignore aspect ratio)')
    parser.add_argument('--suffix', default='', help='Add suffix to output filenames (e.g., _small)')
    args = parser.parse_args()

    in_dir = Path(args.input_dir).expanduser().resolve()
    out_dir = Path(args.output).expanduser().resolve()
    if not in_dir.exists():
        raise SystemExit(f"Input folder not found: {in_dir}")
    ensure_dir(out_dir)

    count = 0
    for p in iter_files(in_dir, args.recursive):
        if p.suffix.lower() in SUPPORTED_EXTS:
            process_one(p, out_dir, args.width, args.height, args.format, args.quality, args.exact, args.suffix)
            count += 1
        else:
            print(f"[SKIP] Not supported extension: {p.name}")
    print(f"Done. Processed {count} file(s). Output -> {out_dir}")

if __name__ == '__main__':
    main()
