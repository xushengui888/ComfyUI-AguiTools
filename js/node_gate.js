import { app } from "../../scripts/app.js";

// ============================================================
// AGUI Node Gate —— 布尔开关控制节点 / 节点组
// ------------------------------------------------------------
// 禁用 = 静音  LiteGraph.NEVER  (mode 2)  下游收不到数据
// 忽略 = 绕过  LiteGraph.BYPASS (mode 4)  输入直通给下游
// True  = 恢复启用 (mode 0)
// False = 按所选模式执行禁用 / 忽略
// 控制目标 = 「可选连接」端口连的节点 + 关键词匹配的节点组
//
// 【重要 · 新版 ComfyUI 前端】
// convertWidgetToInput() / convertToInput() 已被官方废弃为 no-op
// （"widget to socket conversion is no longer necessary, as they co-exist now"）。
// 新的机制是：只要在 Python INPUT_TYPES 里声明输入，前端就会自动为它生成
// 一个「widget + 可连线 socket」共存的插槽。因此「启用」在 __init__.py 里
// 声明为 BOOLEAN，前端即生成紫色 socket，布尔值节点可直接连进来。
// 本文件不再做任何 widget→socket 转换，只负责：挂回调 / 兜底 / 读上游值 / 应用。
// ============================================================

const NODE_TYPE = "AGUI_NodeGate";

const MODE_ALWAYS = 0; // 正常执行
const MODE_MUTE = 2;   // 静音 / 禁用
const MODE_BYPASS = 4; // 绕过 / 忽略

const MODE_LABELS = ["禁用(静音)", "忽略(绕过)"];
const DEFAULT_MODE = MODE_LABELS[0];

const SLOT_INPUT = 1;
const OPTIONAL_LABEL = "可选连接";
const ENABLE_NAME = "启用";                              // INPUT_TYPES 声明的名字
const LEGACY_ENABLE_NAME = "启用 (True=启用 / False=禁用)"; // 老版本 widget 名（兼容）

function isBypassMode(label) {
  return String(label || "").indexOf("忽略") >= 0 || String(label || "").toLowerCase().indexOf("bypass") >= 0;
}
function isEnableName(n) {
  return n === ENABLE_NAME || n === LEGACY_ENABLE_NAME;
}

// ---------- 启用 widget / socket 查找 ----------
function findEnableWidget(node) {
  return (node.widgets || []).find((w) => isEnableName(w.name)) || null;
}
function findEnableInput(node) {
  return (node.inputs || []).find(
    (i) => isEnableName(i.name) || (i.widget && isEnableName(i.widget.name))
  ) || null;
}
function getEnableWidget(node) {
  const w = findEnableWidget(node);
  if (w) return w;
  const inp = findEnableInput(node);
  return inp && inp.widget ? inp.widget : null;
}
function getEnableInput(node) {
  return findEnableInput(node);
}

// 挂启用 widget 的回调：手动拨动时更新状态并应用（上游连线时以上游为准）
function hookEnableWidget(node, w) {
  if (!w || w.__aguiHooked) return;
  const self = node;
  const orig = w.callback;
  w.callback = function (v) {
    if (typeof orig === "function") orig.call(this, v);
    self.properties.gate_enabled = !!v;
    const up = readBoolFromInput(self);
    if (up !== undefined) syncEnableWidget(self, up);
    applyGate(self);
  };
  w.__aguiHooked = true;
}

// 确保「启用」socket 与同名 widget 共存（前端已自动生成；此处兜底老节点）
function ensureEnableSocket(node) {
  const P = node.properties || (node.properties = {});
  if (P.gate_enabled === undefined) P.gate_enabled = true;

  let w = findEnableWidget(node);
  if (!w) {
    const self = node;
    w = node.addWidget("toggle", ENABLE_NAME, P.gate_enabled, function (v) {
      self.properties.gate_enabled = !!v;
      const up = readBoolFromInput(self);
      if (up !== undefined) syncEnableWidget(self, up);
      applyGate(self);
    });
    w.__aguiHooked = true;
  } else {
    w.name = ENABLE_NAME;
    hookEnableWidget(node, w);
  }

  let inp = findEnableInput(node);
  if (!inp) {
    // 老节点兜底：手动补一个带 widget 的 BOOLEAN socket 并置顶
    inp = { name: ENABLE_NAME, type: "BOOLEAN", link: null, widget: w };
    (node.inputs || (node.inputs = [])).unshift(inp);
  }
  inp.type = "BOOLEAN";
  inp.widget = w;
  return inp;
}

// ---------- 输入端口管理：「可选连接」末尾始终留一个空口 ----------
function optionalIndexes(node) {
  const out = [];
  (node.inputs || []).forEach((inp, i) => {
    if (inp.name === OPTIONAL_LABEL) out.push(i);
  });
  return out;
}

function cleanupEmptyInputs(node) {
  const inputs = node.inputs || [];
  const idxs = optionalIndexes(node);
  let empty = 0;
  for (let k = idxs.length - 1; k >= 0; k--) {
    if (inputs[idxs[k]].link == null) empty++;
    else break;
  }
  while (empty > 1 && idxs.length > 1) {
    node.removeInput(idxs[idxs.length - 1]);
    idxs.pop();
    empty--;
  }
}

function ensureTrailingInput(node) {
  const inputs = node.inputs || [];
  const idxs = optionalIndexes(node);
  if (!idxs.length) {
    node.addInput(OPTIONAL_LABEL, "*");
    return;
  }
  if (inputs[idxs[idxs.length - 1]].link != null) {
    node.addInput(OPTIONAL_LABEL, "*");
  }
}

// ---------- 取「可选连接」端口连上来的源节点（跳过启用插槽） ----------
function getConnectedSourceNodes(node) {
  const result = [];
  const graph = app.graph;
  if (!graph) return result;
  const links = graph.links || {};
  const enableInput = getEnableInput(node);
  for (const inp of (node.inputs || [])) {
    if (inp === enableInput) continue; // 启用插槽不做为目标节点
    if (inp.link == null) continue;
    const link = (links instanceof Map) ? links.get(inp.link) : links[inp.link];
    if (!link) continue;
    const src = graph.getNodeById ? graph.getNodeById(link.origin_id) : null;
    if (src && src !== node && src.type !== NODE_TYPE) result.push(src);
  }
  return result;
}

// ---------- 读取连到「启用」插槽的上游布尔值 ----------
function readBoolFromInput(node) {
  const inp = getEnableInput(node);
  if (!inp || inp.link == null) return undefined; // 未连接 → 用默认/手动
  const graph = app.graph;
  if (!graph) return undefined;
  const links = graph.links || {};
  const link = (links instanceof Map) ? links.get(inp.link) : links[inp.link];
  if (!link) return undefined;
  const src = graph.getNodeById ? graph.getNodeById(link.origin_id) : null;
  if (!src) return undefined;

  // 内置「布尔值」PrimitiveNode：widget 为 toggle，名「值」/value/boolean
  const widgets = src.widgets || [];
  for (const w of widgets) {
    if (typeof w.value === "boolean") {
      const n = String(w.name || "").toLocaleLowerCase();
      if (w.type === "toggle" || n === "值" || n === "value" || n === "boolean") {
        return !!w.value;
      }
    }
  }
  for (const w of widgets) {
    if (typeof w.value === "boolean") return !!w.value;
  }
  return undefined;
}

function getEffectiveEnabled(node) {
  const v = readBoolFromInput(node);
  return v === undefined ? ((node.properties || {}).gate_enabled !== false) : v;
}

function syncEnableWidget(node, v) {
  const w = getEnableWidget(node);
  if (w) w.value = !!v;
}

// ---------- 按关键词匹配工作流里的节点组 ----------
function getMatchedGroups(keyword) {
  const groups = [];
  const graph = app.graph;
  if (!graph) return groups;
  const all = graph._groups || [];
  const kws = String(keyword || "")
    .split(/[,，;；]/)
    .map((s) => s.trim().toLocaleLowerCase())
    .filter(Boolean);
  if (!kws.length) return groups;
  for (const g of all) {
    const title = String(g.title || "").toLocaleLowerCase();
    if (kws.some((k) => title.indexOf(k) >= 0)) groups.push(g);
  }
  return groups;
}

function getGroupNodes(group) {
  if (!group) return [];
  if (typeof group.recomputeInsideNodes === "function") {
    try { group.recomputeInsideNodes(); } catch (e) { /* ignore */ }
  }
  return group._nodes || [];
}

// ---------- 刷新「目标节点组」widget 的列表 ----------
function refreshGroupWidget(node) {
  const w = (node.widgets || []).find((x) => x.name === "目标节点组");
  if (!w) return;
  const groups = getMatchedGroups(node.properties.group_keyword);
  const values = ["(全部) " + groups.length + " 个组"].concat(groups.map((g) => g.title));
  w.options.values = values;
  if (typeof node.properties.group_pick !== "number" ||
      node.properties.group_pick < 0 ||
      node.properties.group_pick >= values.length) {
    node.properties.group_pick = 0;
  }
  w.value = values[node.properties.group_pick] || values[0];
  if (node.setDirtyCanvas) node.setDirtyCanvas(true, true);
}

// ---------- 核心：把开关状态应用到所有目标节点 ----------
function applyGate(node) {
  try {
    const P = node.properties || {};
    const enabled = getEffectiveEnabled(node);
    syncEnableWidget(node, enabled);
    const targetMode = enabled
      ? MODE_ALWAYS
      : (isBypassMode(P.gate_mode) ? MODE_BYPASS : MODE_MUTE);

    const targets = new Set();

    for (const n of getConnectedSourceNodes(node)) targets.add(n);

    const groups = getMatchedGroups(P.group_keyword);
    const pick = typeof P.group_pick === "number" ? P.group_pick : 0;
    let chosen = groups;
    if (pick > 0 && groups[pick - 1]) chosen = [groups[pick - 1]];
    for (const g of chosen) {
      for (const n of getGroupNodes(g)) {
        if (n && n !== node && n.type !== NODE_TYPE) targets.add(n);
      }
    }

    for (const t of targets) {
      if (t.mode !== targetMode) t.mode = targetMode;
    }
    if (app.canvas && app.canvas.setDirty) app.canvas.setDirty(true, true);
  } catch (e) {
    console.error("[AGUI_NodeGate] apply error:", e);
  }
}

// ---------- 上游布尔值实时同步（轻量轮询，只盯已连启用插槽的节点） ----------
const watchedNodes = new Set();
let pollTimer = null;
function startPoll() {
  if (pollTimer) return;
  pollTimer = setInterval(() => {
    for (const node of watchedNodes) {
      if (!node.graph || !node.inputs) {
        watchedNodes.delete(node);
        continue;
      }
      const v = readBoolFromInput(node);
      if (v === undefined) continue;
      if (node.__aguiLastBool !== v) {
        node.__aguiLastBool = v;
        syncEnableWidget(node, v);
        applyGate(node);
      }
    }
  }, 120);
}

// ============================================================
// 注册扩展
// ============================================================
app.registerExtension({
  name: "agui.nodegate",

  async setup() {
    startPoll();
  },

  async beforeRegisterNodeDef(nodeType, nodeData) {
    if (!nodeData || nodeData.name !== NODE_TYPE) return;

    nodeType.prototype.isVirtualNode = true;

    // ---------- 节点创建 ----------
    const onNodeCreated = nodeType.prototype.onNodeCreated;
    nodeType.prototype.onNodeCreated = function () {
      const r = onNodeCreated ? onNodeCreated.apply(this, arguments) : undefined;
      const self = this;
      this.isVirtualNode = true;
      this.serialize_widgets = false;

      const P = this.properties || (this.properties = {});
      if (P.gate_mode === undefined) P.gate_mode = DEFAULT_MODE;
      if (P.group_keyword === undefined) P.group_keyword = "";
      if (P.gate_enabled === undefined) P.gate_enabled = true;
      if (P.group_pick === undefined) P.group_pick = 0;

      this.addWidget("combo", "模式", P.gate_mode, function (v) {
        self.properties.gate_mode = v;
        applyGate(self);
      }, { values: MODE_LABELS.slice() });

      this.addWidget("string", "组名关键词", P.group_keyword, function (v) {
        self.properties.group_keyword = v;
        self.properties.group_pick = 0;
        refreshGroupWidget(self);
        applyGate(self);
      });

      const wGroup = this.addWidget("combo", "目标节点组", "", function (v) {
        const idx = (wGroup.options.values || []).indexOf(v);
        self.properties.group_pick = idx >= 0 ? idx : 0;
        applyGate(self);
      }, { values: ["(全部) 0 个组"] });

      // 「启用」由 INPUT_TYPES 声明，前端自动生成 widget+socket；这里只挂回调/兜底
      ensureEnableSocket(this);

      // 初始「可选连接」空口（启用插槽已由前端生成，这里不重复添加）
      if (!optionalIndexes(this).length) this.addInput(OPTIONAL_LABEL, "*");

      watchedNodes.add(this);
      refreshGroupWidget(this);
      return r;
    };

    // ---------- 连线变化 ----------
    const onConnectionsChange = nodeType.prototype.onConnectionsChange;
    nodeType.prototype.onConnectionsChange = function (slotType, slot, event, link_info) {
      const r = onConnectionsChange
        ? onConnectionsChange.apply(this, arguments)
        : undefined;
      if (slotType === SLOT_INPUT) {
        ensureEnableSocket(this);
        cleanupEmptyInputs(this);
        ensureTrailingInput(this);
        const v = readBoolFromInput(this);
        if (v === undefined) {
          this.__aguiLastBool = undefined;
          syncEnableWidget(this, (this.properties || {}).gate_enabled !== false);
        } else {
          this.__aguiLastBool = v;
          syncEnableWidget(this, v);
        }
        applyGate(this);
      }
      return r;
    };

    // ---------- 工作流加载时恢复状态 ----------
    const onConfigure = nodeType.prototype.onConfigure;
    nodeType.prototype.onConfigure = function (info) {
      const r = onConfigure ? onConfigure.apply(this, arguments) : undefined;
      const P = this.properties || (this.properties = {});
      if (P.gate_mode === undefined) P.gate_mode = DEFAULT_MODE;
      if (P.group_keyword === undefined) P.group_keyword = "";
      if (P.gate_enabled === undefined) P.gate_enabled = true;
      if (P.group_pick === undefined) P.group_pick = 0;

      ensureEnableSocket(this);

      const find = (name) => (this.widgets || []).find((w) => w.name === name);
      const wMode = find("模式"); if (wMode) wMode.value = P.gate_mode;
      const wKw = find("组名关键词"); if (wKw) wKw.value = P.group_keyword;
      syncEnableWidget(this, P.gate_enabled);

      watchedNodes.add(this);
      refreshGroupWidget(this);
      setTimeout(() => applyGate(this), 0);
      return r;
    };
  },

  async loadedGraphNode(node) {
    if (node && node.type === NODE_TYPE) {
      setTimeout(() => {
        ensureEnableSocket(node);
        cleanupEmptyInputs(node);
        ensureTrailingInput(node);
        watchedNodes.add(node);
        refreshGroupWidget(node);
        applyGate(node);
      }, 0);
    }
  },
});

console.info("[AGUI_NodeGate] loaded");
