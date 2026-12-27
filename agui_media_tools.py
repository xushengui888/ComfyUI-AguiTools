import os
import torch
import numpy as np
from PIL import Image, ImageOps
from transparent_background import Remover

# 注册代码，确保全局支持 HEIF/AVIF
try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    print("【阿贵-专属工具箱】提示：未安装 pillow-heif，HEIF/AVIF 格式将无法使用。")

# 工具函数：Tensor与PIL转换
def tensor2pil(image):
    return Image.fromarray(np.clip(255. * image.cpu().numpy().squeeze(), 0, 255).astype(np.uint8))

def pil2tensor(image):
    return torch.from_numpy(np.array(image).astype(np.float32) / 255.0).unsqueeze(0)

# ================= 1. 阿贵-媒体加载器 =================
class AguiMediaLoader:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "加载文件路径": ("STRING", {"default": "C:/input_images"}),
               "索引": ("INT", {"default": 0, "min": 0, "max": 100000, "step": 1, "control_after_generate": "索引控制"}),
                "是否加载子文件夹": ("BOOLEAN", {"default": True}),
            }
        }
    
    RETURN_TYPES = ("IMAGE", "STRING", "STRING", "INT")
    RETURN_NAMES = ("image", "相对路径", "filename", "next_index")

    FUNCTION = "load_specific_image"
    CATEGORY = "阿贵-专属工具箱"

    def load_specific_image(self, 加载文件路径, 索引, 是否加载子文件夹):
        # 修正：将中文输入参数映射到逻辑变量
        input_directory = 加载文件路径
        index = 索引
        recursive = 是否加载子文件夹

        if not os.path.isdir(input_directory):
            return (torch.zeros((1, 64, 64, 3)), "error", "", 0)
        
        valid_extensions = ['.jpg', '.jpeg', '.png', '.webp', '.bmp', '.jfif', '.heic', '.heif', '.avif', '.psd']
        files = []
        
        if recursive:
            for root, dirs, filenames in os.walk(input_directory):
                for f in filenames:
                    if os.path.splitext(f)[1].lower() in valid_extensions:
                        full_path = os.path.join(root, f)
                        rel_path = os.path.relpath(full_path, input_directory)
                        files.append((full_path, f, rel_path))
        else:
            for f in os.listdir(input_directory):
                if os.path.splitext(f)[1].lower() in valid_extensions:
                    full_path = os.path.join(input_directory, f)
                    files.append((full_path, f, f))
        
        files.sort(key=lambda x: x[0])
        
        if not files:
            return (torch.zeros((1, 64, 64, 3)), "done", "", 0)
        
        current_index = index % len(files)
        target_file_path, filename, relative_path = files[current_index]
        
        img = Image.open(target_file_path).convert("RGB")
        img_tensor = torch.from_numpy(np.array(img).astype(np.float32) / 255.0).unsqueeze(0)
        
        rel_dir = os.path.dirname(relative_path)
        return (img_tensor, rel_dir, os.path.splitext(filename)[0], current_index + 1)

# ================= 2. 阿贵-极速扣图 =================
class AguiFastRembg:
    def __init__(self):
        self.remover = None

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "image": ("IMAGE",),
                "torchscript_jit": (["default", "on"],),
            },
        }

    RETURN_TYPES = ("IMAGE", "MASK")
    FUNCTION = "remove_background"
    CATEGORY = "阿贵-专属工具箱"

    def remove_background(self, image, torchscript_jit):
        if self.remover is None:
            self.remover = Remover(jit=(torchscript_jit == "on"))
        
        img_list = []
        for img in image:
            mid = self.remover.process(tensor2pil(img), type='rgba')
            out = pil2tensor(mid)
            img_list.append(out)
            
        img_stack = torch.cat(img_list, dim=0)
        mask = img_stack[:, :, :, 3]
        return (img_stack, mask)

# ================= 3. 阿贵-图片缩放 =================
class AguiImageResize:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "image": ("IMAGE",),
                "比例": (["原始比例", "自定义", "1:1", "4:3", "3:4", "16:9", "9:16", "2:3", "3:2", "21:9", "9:21"],),
                "缩放模式": (["拉伸", "裁剪", "填充"],),
                "背景颜色": ("STRING", {"default": "#00FF00"}),
            },
            "optional": {
                "短边像素": ("INT", {"default": 0, "min": 0}),
                "长边像素": ("INT", {"default": 0, "min": 0}),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    FUNCTION = "resize_image"
    CATEGORY = "阿贵-专属工具箱"

    def resize_image(self, image, 比例, 缩放模式, 背景颜色, 短边像素=0, 长边像素=0):
        # 修正：参数映射
        ratio = 比例
        mode = 缩放模式
        bg_color = 背景颜色
        short_side = 短边像素
        long_side = 长边像素

        img_pil = tensor2pil(image)
        orig_w, orig_h = img_pil.size
        target_w, target_h = orig_w, orig_h
        
        ratio_map = {
            "1:1": 1.0, "4:3": 4/3, "3:4": 3/4, "16:9": 16/9, "9:16": 9/16,
            "2:3": 2/3, "3:2": 3/2, "21:9": 21/9, "9:21": 9/21
        }

        if ratio == "自定义":
            target_w, target_h = long_side, short_side
        elif ratio != "原始比例":
            r = ratio_map[ratio]
            if long_side > 0:
                if r >= 1: target_w, target_h = long_side, int(long_side / r)
                else: target_h, target_w = long_side, int(long_side * r)
            elif short_side > 0:
                if r >= 1: target_h, target_w = short_side, int(short_side * r)
                else: target_w, target_h = short_side, int(short_side / r)
        elif ratio == "原始比例":
            if long_side > 0:
                f = long_side / max(orig_w, orig_h)
                target_w, target_h = int(orig_w * f), int(orig_h * f)
            elif short_side > 0:
                f = short_side / min(orig_w, orig_h)
                target_w, target_h = int(orig_w * f), int(orig_h * f)

        if mode == "拉伸":
            new_img = img_pil.resize((target_w, target_h), Image.LANCZOS)
        elif mode == "裁剪":
            new_img = ImageOps.fit(img_pil, (target_w, target_h), Image.LANCZOS)
        else:
            new_img = Image.new("RGBA", (target_w, target_h), bg_color)
            temp_img = img_pil.copy()
            temp_img.thumbnail((target_w, target_h), Image.LANCZOS)
            offset = ((target_w - temp_img.width) // 2, (target_h - temp_img.height) // 2)
            new_img.paste(temp_img, offset)
            new_img = new_img.convert("RGB")

        return (pil2tensor(new_img),)

# ================= 4. 阿贵-媒体保存器 =================
class AguiMediaSaver:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "images": ("IMAGE",),
                "相对路径": ("STRING", {"default": ""}), 
                "保存路径": ("STRING", {"default": "C:/output_images"}),
                "文件名": ("STRING", {"default": ""}), 
                "添加前缀": ("STRING", {"default": ""}),
                "添加后缀": ("STRING", {"default": ""}),
                "保存格式": (["PNG", "JPEG", "WEBP", "GIF", "BMP", "JFIF", "HEIF", "AVIF"],),
                "背景模式": (["透明模式", "纯色模式"], {"default": "透明模式"}),
                "背景颜色": ("STRING", {"default": "#00FF00"}),
                "是否保存通道": ("BOOLEAN", {"default": False}),
                "通道保存路径": ("STRING", {"default": ""}),
            },
            "optional": {
                "遮罩": ("MASK",),
            }
        }

    RETURN_TYPES = ()
    FUNCTION = "save_media"
    OUTPUT_NODE = True
    CATEGORY = "阿贵-专属工具箱"

    def save_media(self, images, 相对路径, 保存路径, 文件名, 添加前缀, 添加后缀, 保存格式, 背景模式, 背景颜色, 是否保存通道, 通道保存路径, 遮罩=None):
        # 参数映射
        relative_path = 相对路径
        save_path = 保存路径
        input_filename = 文件名  # 这里接收来自加载器的原始文件名
        prefix = 添加前缀
        suffix = 添加后缀
        format_choice = 保存格式
        bg_mode = 背景模式
        bg_color = 背景颜色
        save_alpha = 是否保存通道
        alpha_path = 通道保存路径
        mask = 遮罩

        final_output_dir = os.path.join(save_path, relative_path)
        if not os.path.exists(final_output_dir): 
            os.makedirs(final_output_dir, exist_ok=True)
        
        # 格式与后缀名映射处理
        format_map = {
            "PNG": ("PNG", "png"),
            "JPEG": ("JPEG", "jpg"),
            "WEBP": ("WEBP", "webp"),
            "GIF": ("GIF", "gif"),
            "BMP": ("BMP", "bmp"),
            "JFIF": ("JPEG", "jfif"),
            "HEIF": ("HEIF", "heic"),
            "AVIF": ("AVIF", "avif")
        }
        
        pil_format, ext = format_map.get(format_choice, ("PNG", "png"))
        
        # --- 核心逻辑：统一基础文件名 ---
        # 如果输入的文件名为空，则设为默认值
        base_name = input_filename if input_filename.strip() else "agui_output"
        # 拼接前缀和后缀，形成最终的基础名称
        final_base_name = f"{prefix}{base_name}{suffix}"
        
        for i, img in enumerate(images):
            full_img = tensor2pil(img)
            
            # 处理遮罩逻辑
            if mask is not None:
                curr_mask = mask[i] if len(mask) > i else mask[0]
                mask_pil = Image.fromarray(np.clip(255. * curr_mask.cpu().numpy().squeeze(), 0, 255).astype(np.uint8), mode='L')
                if mask_pil.size != full_img.size:
                    mask_pil = mask_pil.resize(full_img.size, resample=Image.LANCZOS)
                full_img = full_img.convert("RGBA")
                full_img.putalpha(mask_pil)
            
            # --- 修复后的通道保存逻辑 ---
            if save_alpha and full_img.mode == "RGBA":
                final_alpha_dir = os.path.join(alpha_path, relative_path) if alpha_path else final_output_dir
                if not os.path.exists(final_alpha_dir):
                    os.makedirs(final_alpha_dir, exist_ok=True)
                
                alpha = full_img.getchannel('A')
                # 使用统一的 final_base_name，确保通道图和主图名字对齐
                alpha_name = f"mask_{final_base_name}_{i}.png"
                alpha.save(os.path.join(final_alpha_dir, alpha_name))

            # 颜色模式转换逻辑 (针对不支持透明的格式)
            if full_img.mode == "RGBA":
                if pil_format not in ["PNG", "WEBP", "AVIF", "HEIF"]:
                    if bg_mode == "纯色模式":
                        background = Image.new("RGB", full_img.size, bg_color)
                        background.paste(full_img, (0, 0), full_img.getchannel('A'))
                        full_img = background
                    else:
                        full_img = full_img.convert("RGB")
                elif bg_mode == "纯色模式":
                    background = Image.new("RGB", full_img.size, bg_color)
                    background.paste(full_img, (0, 0), full_img.getchannel('A'))
                    full_img = background

            # --- 主图保存逻辑 ---
            # 自动递增避免覆盖，使用 final_base_name
            save_full_path = os.path.join(final_output_dir, f"{final_base_name}.{ext}")
            counter = 1
            while os.path.exists(save_full_path):
                save_full_path = os.path.join(final_output_dir, f"{final_base_name}_{counter}.{ext}")
                counter += 1
            
            full_img.save(save_full_path, format=pil_format)
            
        return ()

# ================= 5. 阿贵-彩图转黑白 =================
class AguiColorToGray:
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                # 输入端口：图片张量
                "image": ("IMAGE",),
            },
        }

    # 返回类型：图片张量
    RETURN_TYPES = ("IMAGE",)
    FUNCTION = "convert_to_gray"
    CATEGORY = "阿贵-专属工具箱"

    def convert_to_gray(self, image):
        # image 形状通常为 [B, H, W, C]
        # 使用标准的亮度公式: Y = 0.299R + 0.587G + 0.114B
        
        # 提取 R, G, B 通道
        r = image[..., 0]
        g = image[..., 1]
        b = image[..., 2]
        
        # 计算灰度值
        gray = 0.299 * r + 0.587 * g + 0.114 * b
        
        # 将灰度值重新堆叠回 [B, H, W, C] 格式，让三个通道数值相同
        # unsqueeze(-1) 把 [B, H, W] 变成 [B, H, W, 1]
        # repeat(1, 1, 1, 3) 把通道数扩展回 3
        gray_image = gray.unsqueeze(-1).repeat(1, 1, 1, 3)
        
        return (gray_image,)

NODE_CLASS_MAPPINGS = {
    "阿贵-媒体加载器": AguiMediaLoader,
    "阿贵-极速扣图": AguiFastRembg,
    "阿贵-图片缩放": AguiImageResize,
    "阿贵-媒体保存器": AguiMediaSaver,
    "阿贵-彩图转黑白": AguiColorToGray
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "阿贵-媒体加载器": "阿贵-媒体加载器",
    "阿贵-极速扣图": "阿贵-极速扣图",
    "阿贵-图片缩放": "阿贵-图片缩放",
    "阿贵-媒体保存器": "阿贵-媒体保存器",
    "阿贵-彩图转黑白": "阿贵-彩图转黑白"
}