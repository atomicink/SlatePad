# SlatePad

**面向 RPG、SRPG、文字冒险等低操作强度游戏的 RetroArch 极简通用触屏 Overlay（Android 20:9 横竖屏自适应）**

[![Release](https://img.shields.io/github/v/release/atomicink/SlatePad?style=flat-square&color=4e8ef7)](https://github.com/atomicink/SlatePad/releases/latest)
[![Platform](https://img.shields.io/badge/RetroArch-Android%2020%3A9-3b4758?style=flat-square)](https://www.retroarch.com/)
[![License](https://img.shields.io/github/license/atomicink/SlatePad?style=flat-square&color=5fa897)](LICENSE)

SlatePad 专为 **20:9 全面屏手机**（`2400×1080`、`2800×1260` 等同比例分辨率）设计，采用克制的现代扁平石板灰视觉风格，支持**横竖屏自动旋转**与 **2-Frame APNG 按压视觉反馈**，并按画面比例分别针对 **4:3（FC/SFC/PS1/MD/PCE）**、**3:2（GBA）** 与 **10:9（GB/GBC）** 实现**全平台零画面遮挡**。

---

## 效果预览

| 横屏 4:3 通用四键（`landscape-4btn`） | 横屏 3:2 GBA 大号斜角 AB（`landscape-gba`） |
| :---: | :---: |
| ![Landscape 4-Button](previews/01_landscape_4btn_2400x1080.png) | ![Landscape GBA](previews/03_landscape_gba_3_2.png) |

| 按压视觉反馈（2-Frame APNG + `alpha_mod`） | 横屏精简二级功能浮层（`*-menu`） |
| :---: | :---: |
| ![Pressed Feedback](previews/07_pressed_feedback.png) | ![Level-2 Dock](previews/05_landscape_menu.png) |

| 竖屏自动旋转 4:3（`portrait-4btn`） | 竖屏自动旋转 GBA（`portrait-gba`） | 竖屏二级浮层（`portrait-4btn-menu`） |
| :---: | :---: | :---: |
| <img src="previews/08_portrait_4btn_4_3.png" width="240" alt="Portrait 4-Button" /> | <img src="previews/09_portrait_gba_3_2.png" width="240" alt="Portrait GBA" /> | <img src="previews/10_portrait_menu.png" width="240" alt="Portrait Menu" /> |

---

## 核心特性

- **按画面比例独立优化，兼顾大按键与零遮挡**：
  - **`4btn`（4:3 / 10:9 通用）**：充分利用 4:3 两侧宽黑边（每侧 `480px @ 2400w`），配置 **大号十字键（`397px` ≈ `25.5mm`）** 与 **大号 ABXY（直径 `130px` ≈ `8.3mm`）** + `L1/L2/R1/R2`，对 4:3 与 10:9 画面 **零遮挡**。
  - **`gba`（3:2 GBA 专属）**：严格收束在 3:2 黑边内（每侧 `390px @ 2400w`），配置 **大号十字键（`341px` ≈ `21.9mm`）** 与 **经典 33° 斜角超大 A/B 键（直径 `147px` ≈ `9.4mm`）** + `L/R`，对 GBA 3:2 画面 **零遮挡**。
- **横竖屏自动旋转（Auto-Rotate）**：内置完整竖屏掌机布局，所有按键位于屏幕下半区（`y ≥ 0.48`），竖屏下对 3:2 / 4:3 / 10:9 画面均 **零遮挡**；手机旋转时 RetroArch 自动在对应横竖屏布局间无缝切换。
- **双重按键按压视觉反馈（全版本兼容）**：
  - 31 张交互按键均生成为 RetroArch 原生支持的 **2-Frame APNG（`.png`）**：常态为克制的石板灰扁平风，按下瞬间切换为**微缩内陷 + 亮白霜感反白按压帧**。
  - 同时配备高对比度基底与 `alpha_mod = 2.5`，兼容旧版 RetroArch 及十字键方向臂（`reach_x = 0`）滑动实时高亮。
- **双入口预设，原生支持按核心记忆默认布局**：共用同一套 `assets/`，提供 `SlatePad.cfg`（默认 4 键）与 `SlatePad-GBA.cfg`（默认 GBA），配合 RetroArch Core Overrides 即可进不同平台自动切换。
- **全参数化 Python 生成与自动校验**：仅依赖 Python 标准库与 Pillow，4× 超采样抗锯齿渲染，一键重新生成全部素材、`.cfg` 配置、预览图、Release ZIP 并完成语法/APNG/热区零重叠/零遮挡校验。

---

## 快速安装（Android RetroArch）

### 1. 下载并解压

前往 [**Releases 页面**](https://github.com/atomicink/SlatePad/releases/latest) 下载最新的 `SlatePad-v*.zip`，解压到手机 RetroArch 的 `overlays` 目录，例如：

```text
/storage/emulated/0/RetroArch/overlays/SlatePad/
├── SlatePad.cfg
├── SlatePad-GBA.cfg
└── assets/
    └── *.png (34 个共享素材)
```

*(或直接克隆本仓库后复制 `dist/SlatePad/` 目录。)*

### 2. 启用并按核心记住 4 键 / GBA

由于 RetroArch 只持久化 `.cfg` 文件路径而不保存单文件内的子页面索引，建议按以下一次性流程配置：

1. 打开任意 4:3 游戏 → **Quick Menu（快捷菜单）→ On-Screen Overlay** → 开启 **Display Overlay** → **Overlay Preset** 选择 `SlatePad/SlatePad.cfg`（作为全局默认）。
2. 打开任意 GBA 游戏 → **Quick Menu → On-Screen Overlay → Overlay Preset** 选择 `SlatePad/SlatePad-GBA.cfg`。
3. 返回 **Quick Menu → Overrides（覆写）→ Save Core Overrides（保存核心覆写）**。

此后打开 GBA 核心自动直出 GBA 布局，打开 FC / SFC / PS1 / MD / PCE 等核心自动直出 4 键布局，且两者均可随时点击右下角一键互切、并随手机旋转自动切换横竖屏。

### 3. 推荐 RetroArch 参数

前往 **Settings（设置）→ On-Screen Display → On-Screen Overlay**：

| 设置项 | 推荐值 | 说明 |
| --- | --- | --- |
| **Overlay Opacity（遮罩透明度）** | `0.45` – `0.60` | 常态克制耐看，配合 `alpha_mod = 2.5` 按下高亮反差最明显 |
| **Auto-Rotate Overlay（自动旋转遮罩）** | `ON` | 手机横/竖屏旋转时自动在 `landscape-*` 与 `portrait-*` 间切换 |
| **Auto-Scale Overlay（自动缩放）** | `ON` | 20:9 下 1:1 精确映射；其他比例屏幕自动保持按键圆度不变形 |
| **Show Inputs on Overlay** | `Touched`（默认） | 滑动十字键（`dpad_area`）时让上/下/左/右方向臂实时独立亮起 |
| **D-Pad Diagonal Sensitivity** | `40%` – `50%` | RPG/SRPG 以四向为主，若感觉斜向偏灵敏可调低至 `35%–40%` |
| **Haptic Feedback / Vibration** | `ON`（推荐） | 开启轻微触感震动，搭配按压动画手感显著提升 |

> **倒带（Rewind）说明**：需在 **Settings → Frame Throttle → Rewind** 中开启 **Rewind Support = ON** 后，二级菜单中的倒带键（`<<`）长按生效。

---

## 按键与功能说明

### 一级界面功能键（四角对称）

| 位置 | 功能 | RetroArch 绑定 | 说明 |
| --- | --- | --- | --- |
| 左上 1 | RetroArch 菜单 | `menu_toggle` | 呼出/关闭快捷菜单 |
| 左上 2 | 快进（切换） | `toggle_fast_forward` | 点击开启/关闭快进 |
| 右上 1 | 即时存档 | `save_state` | 青绿色 + 向下存入图标 |
| 右上 2 | 即时读档 | `load_state` | 暖琥珀色 + 向上读取图标（宽间距防误触） |
| 右下 1 | 布局切换 | `overlay_next` | 一键在 `4btn` 与 `gba` 间切换 |
| 右下 2 | 二级工具栏 | `overlay_next` | 展开/收起二级浮层（展开时变为蓝色 `×`） |

### 二级工具栏（6 项精简功能）

1. **存档槽 -**（`state_slot_decrease`，`S−`）
2. **存档槽 +**（`state_slot_increase`，`S+`）
3. **倒带（长按）**（`rewind`，`<<`）
4. **慢动作（切换）**（`toggle_slowmotion`，`|▸`）
5. **截图**（`screenshot`，相机图标）
6. *(分隔线后)* **纯屏隐藏**（`overlay_next` → `*-hidden`）：隐藏全部按键，仅在右下角保留清晰可辨的圆形眼睛恢复键（2.2× 扩大热区），轻点即可恢复原布局。

---

## 本地构建与参数自定义

### 目录结构

```text
SlatePad/
├── build.py                      # 一键构建、校验、预览与 ZIP 打包入口
├── requirements.txt              # 仅依赖 Pillow>=10.0.0
├── generator/
│   ├── config.py                 # 集中参数管理（配色、坐标、热区、12 页横竖屏状态机）
│   ├── assets.py                 # 4× 超采样透明 PNG / 2-Frame APNG 生成器
│   ├── cfg_gen.py                # RetroArch .cfg 编译器
│   ├── validator.py              # 独立 CFG / APNG / 自动旋转 / 零重叠 / 零遮挡校验器
│   └── preview.py                # 横竖屏布局、按压反馈与热区调试预览渲染器
├── dist/SlatePad/                # 可直接安装至 RetroArch 的完整产物
├── previews/                     # 14 张自动生成的预览与热区调试图
└── .github/workflows/release.yml # CI 校验与 tag 自动发布 Release ZIP
```

### 常用命令

```bash
pip install -r requirements.txt

# 重新生成全部素材、双入口 CFG、14 张预览图并执行全量校验
python3 build.py

# 同时输出可直接发布的 ZIP 包至 release/SlatePad-v1.0.0.zip
python3 build.py --zip --version v1.0.0
```

所有视觉参数与按键坐标均集中在 [`generator/config.py`](generator/config.py)（配色与按压态在 `THEME`，各布局坐标/尺寸/热区在对应 builder 函数中）。

---

## 已知 RetroArch 原生限制与说明

1. **2-Frame APNG 按压帧支持版本**：支持 2-Frame APNG 的新版 RetroArch 按下时直接切换按压帧；旧版 RetroArch 会平滑回退显示第 0 帧并由 `alpha_mod = 2.5` 提供高亮反馈（推荐透明度 `0.45–0.60`）。
2. **快进 / 慢动作切换状态**：RetroArch Overlay 不向普通元按键回传持久开关态，实际开启状态以 RetroArch 原生 OSD 提示为准。
3. **竖屏画面对齐**：竖屏布局按 RetroArch 默认顶部对齐画面设计；如在自定义视口中手动居中了竖屏画面，可在 `generator/config.py` 中按需微调竖屏 Y 坐标。

---

## License

[MIT](LICENSE)
