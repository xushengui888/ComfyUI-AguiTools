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
| **阿贵-节点开关2.0** (Node Gate) | Frontend-only virtual node: a single boolean switch controls both nodes connected to its "可选连接" port and node groups matched by keyword. `Mute` = mode 2 (downstream gets no data); `Bypass` = mode 4 (data passes through). Connect a boolean node to the "启用" socket for live sync. |
| **阿贵❤️清理缓存** (Clear Cache) | Pass-through node that can be inserted anywhere in a workflow without breaking links. Two boolean switches trigger ComfyUI's native `unload_models` and `free_memory` flags — same as the ComfyUI-Manager buttons. No extra dependencies. |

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

3. Restart ComfyUI and find all nodes under the **阿贵-专属工具箱** category. The frontend extension (`js/node_gate.js`) loads on restart; press `Ctrl+F5` if your browser has cached assets.

> On first use of the background-removal node, `transparent-background` downloads its model weights automatically — keep your network available.
> **Node Gate** is a frontend-only virtual node: it does not enter the backend execution queue and only changes the target nodes' `mode`.

### Troubleshooting model download (mainland China)

On first run, the background-removal node fetches `transparent-background` weights (~170 MB) from HuggingFace, which may time out from mainland China. Either:

- Use a mirror before first run:

  ```bash
  set HF_ENDPOINT=https://hf-mirror.com
  ```

- Or download the weights manually into the `transparent-background` cache folder (on Windows usually `%USERPROFILE%\.cache\transparent-background\`) — check the error message for the exact filename.

If `pip` is slow, add a mirror index:

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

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

Two examples are in `example_workflows/` — drag a JSON file into ComfyUI to load:

- **极简批量扣图工作流.json**: minimal starter with three nodes — bulk load → fast background removal → batch save.
- **阿贵批量扣图工作流.json**: full example with more parameter options.

> After loading, set the "加载文件路径" (input folder) on the Media Loader and the output folder on the Media Saver to your own paths.

---

## Author & Contact

- Bilibili: https://space.bilibili.com/314163979
- WeChat: `DesignStar_XSG`

Feel free to reach out about ComfyUI workflows, AI art, or batch media processing — or if you run into any issues with this plugin.

---

## License

MIT
