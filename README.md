# AguiTools 3.0 — ComfyUI 专属媒体工具箱

一组为 ComfyUI 设计的批量媒体处理节点：文件夹批量加载、AI 极速抠图、比例缩放、批量保存、彩图转黑白。节点名与参数均为中文，开箱即用。

A set of batch media-processing nodes for ComfyUI: bulk image loading, AI-powered fast background removal, aspect-ratio resizing, batch saving, and color-to-grayscale. Node names and parameters are in Chinese and work out of the box.

---

## 节点一览 / Nodes

| 节点 / Node | 说明 / Description |
|---|---|
| **阿贵-媒体加载器** | 按索引从文件夹批量加载图片，支持递归子目录。支持 `jpg/jpeg/png/webp/bmp/jfif/heic/heif/avif/psd`。输出图片、相对路径、文件名与下一个索引。<br>Loads images from a folder by index, with optional recursive subfolders. Supports jpg/jpeg/png/webp/bmp/jfif/heic/heif/avif/psd. Outputs image, relative path, filename and next index. |
| **阿贵-极速扣图** | 基于 `transparent-background` 的抠图，输出带 Alpha 的 RGBA 图像与遮罩（MASK），可选 TorchScript JIT 加速。<br>Background removal powered by `transparent-background`; outputs RGBA image with alpha and a MASK, with optional TorchScript JIT acceleration. |
| **阿贵-图片缩放** | 按预设比例（1:1、4:3、16:9、21:9 等）或自定义尺寸缩放，支持拉伸 / 裁剪 / 填充三种模式，可指定短边或长边像素。<br>Resizes by preset ratios (1:1, 4:3, 16:9, 21:9, ...) or custom size, with stretch / crop / pad modes and short or long edge control. |
| **阿贵-媒体保存器** | 批量保存，支持 PNG/JPEG/WEBP/GIF/BMP/JFIF/HEIF/AVIF；透明或纯色背景、可选单独保存通道图、前缀后缀、自动递增避免覆盖。<br>Batch saving in PNG/JPEG/WEBP/GIF/BMP/JFIF/HEIF/AVIF; transparent or solid background, optional alpha-channel export, prefix/suffix, auto-increment to avoid overwriting. |
| **阿贵-彩图转黑白** | 使用标准亮度公式 `Y = 0.299R + 0.587G + 0.114B` 将彩色图转为灰度图。<br>Converts color images to grayscale using the standard luma formula `Y = 0.299R + 0.587G + 0.114B`. |

---

## 安装 / Installation

1. 将本仓库克隆（或下载）到 ComfyUI 的 `custom_nodes` 目录：
   Clone (or download) this repository into ComfyUI's `custom_nodes` folder:

   ```bash
   cd ComfyUI/custom_nodes
   git clone https://github.com/xushengui888/ComfyUI-AguiTools.git
   ```

2. 安装依赖：
   Install dependencies:

   ```bash
   cd ComfyUI-AguiTools
   pip install -r requirements.txt
   ```

3. 重启 ComfyUI，在节点菜单的 **阿贵-专属工具箱** 分类下即可找到全部节点。
   Restart ComfyUI and find all nodes under the **阿贵-专属工具箱** category.

> 首次使用「阿贵-极速扣图」时，`transparent-background` 会自动下载模型权重，请保持网络畅通。
> On first use of the background-removal node, `transparent-background` downloads its model weights automatically — keep your network available.

---

## 依赖 / Requirements

- torch
- numpy
- Pillow
- transparent-background >= 1.2.9
- opencv-python
- pillow-heif
- psd-tools

---

## 示例工作流 / Example Workflow

`example_workflows/阿贵批量扣图工作流.json` 是一个完整示例：批量加载 → 极速扣图 → 批量保存。

`example_workflows/阿贵批量扣图工作流.json` is a complete example: bulk load → fast background removal → batch save.

在 ComfyUI 中拖入该 JSON 文件即可加载工作流。Load the workflow by dragging this JSON file into ComfyUI.

---

## 关于作者 / Author & Contact

- 哔哩哔哩主页 / Bilibili：https://space.bilibili.com/314163979
- 微信号 / WeChat：`DesignStar_XSG`

欢迎交流 ComfyUI 工作流、AI 绘画与批量媒体处理；使用本插件遇到问题，也可以通过以上方式联系我。
Feel free to reach out about ComfyUI workflows, AI art, or batch media processing — or if you run into any issues with this plugin.

---

## 许可证 / License

MIT
