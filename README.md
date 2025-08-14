# 📷 Image Resizer Tool

A simple **Batch Image Resizer & Converter** built with Python and Pillow library.

## ✨ Features
- Resize all images in a folder (optionally recursive)
- Keep aspect ratio by default or force exact size
- Convert image format (keep original / jpg / png / webp)
- Control JPEG/WEBP quality
- Safe alpha handling for JPEG

## 🛠 Installation
```bash
pip install pillow
```
## 🚀 Usage

Resize images to max 800x800 (keep aspect ratio):
```bash
python image_resizer.py images --width 800 --height 800 -o output
```
Convert images to JPG with quality 85:
```bash
python image_resizer.py images --width 800 --height 800 -o output --format jpg --quality 85
```
Exact resize (no aspect ratio):
```bash
python image_resizer.py images --width 1024 --height 768 -o output --exact
```
## 📂 Folder Structure
```bash
image-resizer-tool/
├── images/           # input images
├── output/           # resized images
├── image_resizer.py  # main script
└── README.md
```
## 👤 Author

**Mohammed Riwan**  
Python Developer Intern



