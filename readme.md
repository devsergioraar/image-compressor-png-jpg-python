# Image Compressor & PNG-to-JPG Converter

A lightweight command-line Python utility that recursively compresses `.jpg`/`.jpeg` images and converts `.png` files to `.jpg` in-place while preserving original image dimensions, color profiles, and EXIF orientation.

## Features

- **In-Place Processing:** Traverses a target directory (recursively by default) to optimize existing JPEGs and convert PNGs.
- **Dimension & Orientation Integrity:** Automatically applies EXIF orientation transformations (`ImageOps.exif_transpose`) and verifies that image pixel dimensions remain unchanged.
- **Transparency Handling:** Flattens transparent PNGs (`RGBA`, `LA`, or palette-based transparency) onto a clean white RGB background before converting to JPEG.
- **Metadata Preservation:** Retains original DPI settings (defaulting to `120x120` if absent) and embedded ICC color profiles.
- **Safe Atomic Writes:** Writes output to a hidden temporary file, verifies the integrity of the resulting JPEG, and atomically replaces the destination file to prevent corruption.
- **Detailed Reporting:** Outputs per-file size reductions and a final summary report.

## Requirements

- Python 3.8+
- [Pillow](https://python-pillow.org/) (`PIL`)

## Installation

1. Clone or download `converter.py` to your local machine.
2. Install the required dependency:

```bash
pip install Pillow==13.0.0
```

## Usage

Run the script from your terminal, pointing `--root` to the directory containing your images:

```bash
python converter.py --root /path/to/images
```

### CLI Options

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--root` | `/root` | Path to the root directory to process. |
| `--quality` | `85` | Output JPEG quality level (integer from `1` to `95`). |
| `--no-recursive` | `False` | Only process files in the top-level `--root` directory (ignore subdirectories). |
| `--keep-png` | `False` | Retain original `.png` files after generating their `.jpg` counterparts. |

### Examples

**Compress all images in a folder recursively with default quality (85) and remove original PNGs:**
```bash
python converter.py --root ./photos
```

**Process only the top-level directory at 90% quality while keeping original PNG files:**
```bash
python converter.py --root ./assets --quality 90 --no-recursive --keep-png
```

## Example Output

```text
banner.png -> banner.jpg | 1420.5 KB -> 310.2 KB | +78.2%
subfolder/photo.jpeg -> subfolder/photo.jpg | 850.0 KB -> 412.4 KB | +51.5%

========== SUMMARY ==========
Images processed: 2
Errors: 0
Original size: 2270.50 KB
Final size: 722.60 KB
Difference: 1547.90 KB
Reduction: 68.17%
=============================
```

## AI Assistance

An AI assistant was used to help translate/structure the code and generate initial documentation. All logic, edge cases, and final behavior were manually reviewed and verified before use.