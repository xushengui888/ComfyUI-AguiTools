# AguiTools 3.0 — ComfyUI 专属媒体工具箱

[**中文**](README.md) | [English](README_EN.md)

一组为 ComfyUI 设计的批量媒体处理节点：文件夹批量加载、AI 极速抠图、比例缩放、批量保存、彩图转黑白。节点名与参数均为中文，开箱即用。

---

## 节点一览

| 节点 | 说明 |
|---|---|
| **阿贵-媒体加载器** | 按索引从文件夹批量加载图片，支持递归子目录。支持 `jpg/jpeg/png/webp/bmp/jfif/heic/heif/avif/psd`。输出图片、相对路径、文件名与下一个索引。 |
| **阿贵-极速扣图** | 基于 `transparent-background` 的抠图，输出带 Alpha 的 RGBA 图像与遮罩（MASK），可选 TorchScript JIT 加速。 |
| **阿贵-图片缩放** | 按预设比例（1:1、4:3、16:9、21:9 等）或自定义尺寸缩放，支持拉伸 / 裁剪 / 填充三种模式，可指定短边或长边像素。 |
| **阿贵-媒体保存器** | 批量保存，支持 PNG/JPEG/WEBP/GIF/BMP/JFIF/HEIF/AVIF；透明或纯色背景、可选单独保存通道图、前缀后缀、自动递增避免覆盖。 |
| **阿贵-彩图转黑白** | 使用标准亮度公式 `Y = 0.299R + 0.587G + 0.114B` 将彩色图转为灰度图。 |
| **阿贵-节点开关2.0** | 前端虚拟节点，用一个布尔开关同时控制「可选连接」端口连入的节点和关键词匹配的节点组：`禁用(静音)` = mode 2（下游收不到数据），`忽略(绕过)` = mode 4（数据直通下游）；支持把布尔值节点连到「启用」插槽实时同步。 |
| **阿贵❤️清理缓存** | 任意内容透传节点，可串在工作流中间不影响连线；两个 BOOLEAN 开关分别触发 ComfyUI 原生的「释放模型」（`unload_models`）与「释放模型和节点缓存」（`free_memory`），效果等同 ComfyUI-Manager 顶部按钮，无额外依赖。 |

---

## 安装

1. 将本仓库克隆（或下载）到 ComfyUI 的 `custom_nodes` 目录：

   ```bash
   cd ComfyUI/custom_nodes
   git clone https://github.com/xushengui888/ComfyUI-AguiTools.git
   ```

2. 安装依赖：

   ```bash
   cd ComfyUI-AguiTools
   pip install -r requirements.txt
   ```

3. 重启 ComfyUI，在节点菜单的 **阿贵-专属工具箱** 分类下即可找到全部节点。前端扩展（`js/node_gate.js`）需要重启才会加载；浏览器有缓存时按 `Ctrl+F5` 强制刷新。

> 首次使用「阿贵-极速扣图」时，`transparent-background` 会自动下载模型权重，请保持网络畅通。
> 「阿贵-节点开关2.0」是前端虚拟节点，不进入后端执行队列，仅修改目标节点的 `mode`。

### 国内网络排障（模型权重下载失败）

「阿贵-极速扣图」首次运行会从 HuggingFace 拉取 `transparent-background` 的权重（约 170MB），国内直连可能超时。可选以下任一方式：

- 设置镜像后重试：

  ```bash
  set HF_ENDPOINT=https://hf-mirror.com
  ```

- 或手动下载权重放到 `transparent-background` 的缓存目录（Windows 通常为 `%USERPROFILE%\.cache\transparent-background\`），具体文件名以报错提示为准。

安装依赖时若 `pip` 较慢，可加国内镜像源：

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

---

## 依赖

- torch
- numpy
- Pillow
- transparent-background >= 1.2.9
- opencv-python
- pillow-heif
- psd-tools

---

## 示例工作流

`example_workflows/` 下提供两个示例，在 ComfyUI 中拖入 JSON 文件即可加载：

- **极简批量扣图工作流.json**：最小可用示例，三个节点串起「批量加载 → 极速扣图 → 批量保存」，适合快速上手。
- **阿贵批量扣图工作流.json**：完整示例，含更多参数配置。

> 加载后请把「阿贵-媒体加载器」的「加载文件路径」改成你自己的图片文件夹，并设置「阿贵-媒体保存器」的输出目录。

---

## 关于作者

- 哔哩哔哩主页：https://space.bilibili.com/314163979
- 微信号：`DesignStar_XSG`

欢迎交流 ComfyUI 工作流、AI 绘画与批量媒体处理；使用本插件遇到问题，也可以通过以上方式联系我。

---

## 许可证

MIT
