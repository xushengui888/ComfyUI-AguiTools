# -*- coding: utf-8 -*-
"""
AGUI Node Gate - 布尔开关控制节点/节点组（前端虚拟节点）

本节点不参与后端执行，仅通过前端 JS 修改目标节点的 mode：
  - 禁用 = 静音 (LiteGraph.NEVER, mode 2)
  - 忽略 = 绕过 (LiteGraph.BYPASS, mode 4)
"""

WEB_DIRECTORY = "./js"


class AGUI_NodeGate:
    """占位类：让节点出现在搜索菜单、可保存/加载工作流。
    真正的逻辑由 js/node_gate.js 接管，节点被标记为 virtual node，不会进入后端 prompt。
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {},
            # 新版 ComfyUI 前端：widget 与 socket 共存。
            # 只有在 INPUT_TYPES 里声明的输入，前端才会自动生成可连线的紫色 socket。
            # 「启用」声明为 BOOLEAN，前端即生成紫色插槽，布尔值节点可直接连进来。
            "optional": {
                "启用": ("BOOLEAN", {"default": True, "label_on": "true", "label_off": "false"}),
            },
            "hidden": {"unique_id": "UNIQUE_ID"},
        }

    RETURN_TYPES = ()
    OUTPUT_NODE = True
    FUNCTION = "noop"
    CATEGORY = "阿贵-专属工具箱"

    def noop(self, **kwargs):
        return ()


NODE_CLASS_MAPPINGS = {"AGUI_NodeGate": AGUI_NodeGate}
NODE_DISPLAY_NAME_MAPPINGS = {"AGUI_NodeGate": "阿贵-节点开关（禁用/忽略）"}

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]
