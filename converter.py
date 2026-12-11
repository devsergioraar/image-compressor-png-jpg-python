import argparse
from pathlib import Path
from PIL import Image, ImageOps

"""
    Compresses JPG/JPEG and converts PNG to JPG while preserving original dimensions.
"""
def process_image(
    input_path: Path,
    output_path: Path,
    quality: int = 95,
    subsampling: int = 2,
) -> None:

    with Image.open(input_path) as img:

        # Preserve original metadata before transforming the image
        dpi = img.info.get("dpi", (120, 120))
        icc_profile = img.info.get("icc_profile")

        # Fix EXIF orientation without changing visual resolution
        img = ImageOps.exif_transpose(img)

        original_dimensions = img.size

        # If transparency is present, replace it with a white background
        if (
            img.mode in ("RGBA", "LA")
            or (img.mode == "P" and "transparency" in img.info)
        ):
            img_rgba = img.convert("RGBA")
            background = Image.new("RGB", img_rgba.size, (255, 255, 255))
            background.paste(img_rgba, mask=img_rgba.getchannel("A"))
            img_rgb = background
        else:
            img_rgb = img.convert("RGB")

        # Verify that dimensions have not changed
        if img_rgb.size != original_dimensions:
            raise ValueError(
                f"Dimensions changed unexpectedly: {input_path}"
            )

        # Temporary file to avoid corruption while writing
        temp_file = output_path.with_name(
            f".{output_path.stem}.tmp.jpg"
        )

        try:
            img_rgb.save(
                temp_file,
                format="JPEG",
                quality=quality,
                optimize=True,
                progressive=False,
                subsampling=subsampling,
                dpi=dpi,
                icc_profile=icc_profile,
            )

            # Verify that the generated JPEG is valid
            with Image.open(temp_file) as result:
                result.verify()

            # Overwrite the destination
            temp_file.replace(output_path)

        finally:
            if temp_file.exists():
                temp_file.unlink(missing_ok=True)


def process_tree_in_place(
    root_folder: str,
    quality: int = 95,
    recursive: bool = True,
    keep_png: bool = False,
) -> None:

    root = Path(root_folder)

    if not root.exists() or not root.is_dir():
        print(f"The folder does not exist or is not valid: {root}")
        return

    pattern = "**/*" if recursive else "*"

    valid_extensions = {".jpg", ".jpeg", ".png"}

    files = sorted(
        p for p in root.glob(pattern)
        if p.is_file()
        and p.suffix.lower() in valid_extensions
        and not p.name.startswith(".")
    )

    if not files:
        print(f"No images found in: {root}")
        return

    processed = 0
    errors = 0
    size_before = 0
    size_after = 0

    for file in files:

        destination = file.with_suffix(".jpg")

        try:
            file_size_before = file.stat().st_size

            # Process image and generate JPEG
            process_image(
                file,
                destination,
                quality=quality,
                subsampling=2,
            )

            # Delete original if its extension was different
            if file != destination and not keep_png:
                file.unlink(missing_ok=True)

            file_size_after = destination.stat().st_size

            size_before += file_size_before
            size_after += file_size_after
            processed += 1

            relative = file.relative_to(root)

            difference = file_size_before - file_size_after
            percentage = (
                (difference / file_size_before) * 100
                if file_size_before > 0 else 0
            )

            print(
                f"{relative} -> {destination.relative_to(root)} | "
                f"{file_size_before / 1024:.1f} KB -> "
                f"{file_size_after / 1024:.1f} KB | "
                f"{percentage:+.1f}%"
            )

        except Exception as e:
            errors += 1
            print(f"ERROR processing {file}: {e}")

    total_difference = size_before - size_after

    total_percentage = (
        (total_difference / size_before) * 100
        if size_before > 0 else 0
    )

    print("\n========== SUMMARY ==========")
    print(f"Images processed: {processed}")
    print(f"Errors: {errors}")
    print(f"Original size: {size_before / 1024:.2f} KB")
    print(f"Final size: {size_after / 1024:.2f} KB")
    print(f"Difference: {total_difference / 1024:.2f} KB")
    print(f"Reduction: {total_percentage:.2f}%")
    print("=============================")


def parse_args() -> argparse.Namespace:

    parser = argparse.ArgumentParser(
        description=(
            "Compresses JPG/JPEG and converts PNG to JPG "
            "while preserving original dimensions."
        )
    )

    parser.add_argument(
        "--root",
        default="/root",
        help="Root folder to process (default: /root)",
    )

    parser.add_argument(
        "--quality",
        type=int,
        default=85,
        help="JPEG quality between 1 and 95 (default: 85)",
    )

    parser.add_argument(
        "--no-recursive",
        action="store_true",
        help="Process only the root folder",
    )

    parser.add_argument(
        "--keep-png",
        action="store_true",
        help="Keep original PNGs after creating the JPG",
    )

    return parser.parse_args()


if __name__ == "__main__":

    args = parse_args()

    if not 1 <= args.quality <= 95:
        raise SystemExit("Quality must be between 1 and 95.")

    process_tree_in_place(
        root_folder=args.root,
        quality=args.quality,
        recursive=not args.no_recursive,
        keep_png=args.keep_png,
    )
 