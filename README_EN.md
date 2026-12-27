# AguiTools 3.0 — Batch Media Toolkit for ComfyUI

[中文](README.md) | [**English**](README_EN.md)

A set of batch media-processing nodes for ComfyUI: bulk image loading, AI-powered fast background removal, aspect-ratio resizing, batch saving, and color-to-grayscale. Node names and parameters are in Chinese and work out of the box.

---

## Nodes

| Node | Description |
|---|---|
| **阿贵-媒体加载器** (Media Loader) | Loads images from a folder by index, with optional recursive subfolders. Supports `jpg/jpeg/png/webp/bmp/jfif/heic/heif/avif/psd`. Outputs image, relative path, filename and next index. |
| **阿贵-极速扣图** (Fast Background Removal) | Background removal powered by `transparent-background`; outputs RGBA image with alpha and a MASK, with optional TorchScript JIT acceleration. |
| **阿贵-图片缩放** (Image Resize) | Resizes by preset ratios (1:1, 4:3, 16:9, 21:9, ...) or custom size, with stretch / crop / pad modes and short or long edge control. |
| **阿贵-媒体保存器** (Media Saver) | Batch saving in PNG/JPEG/WEBP/GIF/BMP/JFIF/HEIF/AVIF; transparent or solid background, optional alpha-channel export, prefix/suffix, auto-increment to avoid overwriting. |
| **阿贵-彩图转黑白** (Color to Grayscale) | Converts color images to grayscale using the standard luma formula `Y = 0.299R + 0.587G + 0.114B`. |

---

## Installation

1. Clone (or download) this repository into ComfyUI's `custom_nodes` folder:

   ```bash
   cd ComfyUI/custom_nodes
   git clone https://github.com/xushengui888/ComfyUI-AguiTools.git
   ```

2. Install dependencies:

   ```bash
   cd ComfyUI-AguiTools
   pip install -r requirements.txt
   ```

3. Restart ComfyUI and find all nodes under the **阿贵-专属工具箱** category.

> On first use of the background-removal node, `transparent-background` downloads its model weights automatically — keep your network available.

---

## Requirements

- torch
- numpy
- Pillow
- transparent-background >= 1.2.9
- opencv-python
- pillow-heif
- psd-tools

---

## Example Workflow

`example_workflows/阿贵批量扣图工作流.json` is a complete example: bulk load → fast background removal → batch save.

Load the workflow by dragging this JSON file into ComfyUI.

---

## Author & Contact

- Bilibili: https://space.bilibili.com/314163979
- WeChat: `DesignStar_XSG`

Feel free to reach out about ComfyUI workflows, AI art, or batch media processing — or if you run into any issues with this plugin.

---

## License

MIT
