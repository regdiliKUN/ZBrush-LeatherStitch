**简体中文** | [English](README.en.md) | [日本語](README.ja.md)

# 皮革缝线笔刷 LeatherStitch · ZBrush 笔刷

给手办上的皮带、皮扣、皮衣用的 6 个 ZBrush 笔刷。沿着边拖一笔，就能刷出压槽、斜着排的线迹和针眼，转弯时针脚自动跟着笔划方向走。

- 实测通过：**ZBrush 2022.0.5 / 2024.0.4 / 2025.0.1 / 2026.1**
- 一笔同时压出槽和鼓出线迹，不用先刻槽再补线
- 直线、S 形曲线都能连续刷，没有明显接缝
- 只是普通的 Standard 笔刷 + Alpha，不需要插件

![六款笔刷：直线和曲线](docs/brushes.png)

![弯曲皮带面上的效果](docs/strap.png)

> 觉得好用的话，点个 ⭐ Star 支持一下 · If you find it useful, please give it a ⭐ Star!

## 六款笔刷

| 笔刷 | 效果 |
|---|---|
| `Leather_Stitch_Slant` | 斜针缝线：压槽 + 斜着的线迹 + 针眼，最常用 |
| `Leather_Stitch_SlantR` | 反斜针：上一款的左右镜像 |
| `Leather_Stitch_Straight` | 直针：机缝那种一段段直的线迹 |
| `Leather_Crease` | 压线：一条压痕，两侧微微鼓起 |
| `Leather_Edge_Crease_Stitch` | 边缘压线 + 缝线：一笔出一条压痕和一排斜针。压痕在笔划前进方向的左边 |
| `Leather_Stitch_Double` | 双排缝线 |

## 安装

1. 在 [Releases](../../releases) 里下载 `ZBrush-LeatherStitch_v1.0.0.zip` 并解压。
2. 关闭 ZBrush，把 `brushes` 里的 6 个 `.ZBP` 复制到**启动笔刷目录**：
   - 2022 / 2024 / 2025：`<ZBrush 安装文件夹>\ZStartup\BrushPresets`
   - 2026：`%APPDATA%\Maxon\<安装文件夹名>_<一串编号>\ZStartup\BrushPresets`（看里面的 `installpath.txt` 是哪个安装文件夹）
3. 打开 ZBrush，在笔刷面板里找 `Leather_` 开头的笔刷，直接选用。

卸载：删掉这些目录里的 `Leather_*.ZBP`。

> **2024 / 2025 / 2026 一定要放启动笔刷目录。** 实测这几个版本里，每次启动后第一次用灯箱或「载入笔刷」打开的笔刷会刷糊，针脚也不跟着笔划转向（ZBrush 本身的问题，2022 没有）。放进启动笔刷目录、开机后从笔刷面板选就完全正常。

![四个版本实测](docs/versions.png)

## 用法

1. 在雕刻模式下，沿着皮带边直接拖。防抖（LazyMouse）已经开着，线条会稳一点。
2. 用**绘制大小**调针脚大小。光标圈大约是缝线宽度的 2 倍。
3. **Z 强度**不随笔刷保存，沿用你当前的值；默认 25 效果合适，想更深就调大。
4. 网格要够密：一个针脚最好有十几个面，不够先细分。做 3D 打印尤其注意。
5. 弯得很急的地方可能有轻微接缝，放慢、分段画或者把笔刷调小。

## 原理 · 自己改

- 每个笔刷都是 Standard 笔刷 + 一张 16 位 Alpha（`alphas\`）：
  - Alpha 里中灰不动、暗处压进去、亮处鼓出来（Alpha 修改 → MidValue = 50）。
  - 笔触用 Dots + **Roll**（Roll Dist 0.5）：Alpha 一章接一章沿笔划铺开。每章里放偶数个针脚，前后两章的针脚刚好对齐。
  - 笔刷自带横向衰减，会让压槽边缘变浅；Alpha 里已经按实测的衰减曲线反向补偿了。
- `tools\make_alphas.py` 生成全部 Alpha（`pip install -r tools/requirements.txt` 后运行），针距、斜度、槽宽都可以改。
- 用新 Alpha 做笔刷：选 Standard → 笔刷 → 克隆 → Alpha → 导入 → Alpha → 修改 → MidValue 设 50 → 笔触选 Dots，打开 Roll，Roll Dist 设 0.5（压线这类沿笔划不变的花纹可以不开 Roll）→ 打开 LazyMouse → 笔刷 → 自动遮罩 → BackfaceMask → 笔刷 → 另存为。

## 许可证

[AGPL-3.0](LICENSE)。许可证约束的是笔刷、Alpha 和脚本本身的再分发；用这些笔刷雕出来的模型归你自己。
