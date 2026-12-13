# -*- coding: utf-8 -*-
r"""生成皮革缝线 / 压线笔刷用的灰度 Alpha（16 位 TIFF）、笔刷图标和光照预览。

ZBrush 2022 实测（2026-12-13，测试虚拟机里用 ZScript 自动刷、导出网格量高度）：
- 笔触 Dots + Roll 时，Alpha 的“上方”朝笔划前进方向，Alpha 的“右边”= 笔划右侧；
  每隔 RollDist × 笔刷直径盖一次章，图案沿 Alpha 竖直方向无缝平铺即可连成线。
- 同一笔里重叠的章取最大值（不累加），所以 RollDist=0.5 + 每章偶数个针脚 = 前后两章图案对齐，弯线更顺。
- 笔刷自带横向衰减（焦点衰减 0 时）：f(r) = 1 - 0.743 r^2 - 1.194 r^4 + 0.653 r^6，r=离中线距离/半径，
  这里把 Alpha 横向除以 f(r) 预先补偿，让压槽边缘不被削浅。
- Alpha:Modify:MidValue=50 时中灰不起伏、暗处压进、亮处鼓起；MidValue 会随 .ZBP 保存。

坐标：u 沿笔划（Alpha 竖直方向，周期 1），v 横跨笔划（-0.5..0.5，正 = 笔划右侧）。
高度 H ∈ [-1, 1]，写出的灰度 = 0.5 + 0.5*H。

用法：pip install -r tools/requirements.txt，然后 python tools/make_alphas.py
输出：alphas\*.tif（笔刷用），build\icons、build\preview（参考用小图和光照预览）。
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "alphas")
ICON = os.path.join(ROOT, "build", "icons")
PRE = os.path.join(ROOT, "build", "preview")
S = 1024


def grid(n=S):
    c = (np.arange(n) + 0.5) / n
    u, v = np.meshgrid(c, c - 0.5, indexing="ij")   # 行 = u（沿笔划），列 = v（横向）
    return u, v


def smoothstep(a, b, t):
    t = np.clip((t - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def falloff(v):
    r = np.minimum(np.abs(v) / 0.5, 0.95)
    return np.maximum(1 - 0.74326 * r ** 2 - 1.19361 * r ** 4 + 0.65260 * r ** 6, 0.08)


def groove(v, center, half, depth, flat=0.5, lip=0.0, lipw=0.25):
    """压出来的槽：平底、圆滑侧壁；lip>0 时两侧带一点被挤起的肩。"""
    t = np.abs(v - center) / half
    g = -depth * (1.0 - smoothstep(flat, 1.0, t))
    if lip:
        g = g + lip * np.exp(-((t - 1.0 - lipw) / (lipw * 0.8)) ** 2)
    return g


def wrapd(du):
    return (du + 0.5) % 1.0 - 0.5


def grains(u, v, center, n, a, b, tilt_deg, floor, top, twist=0.0, power=0.7, mirror=False):
    """一排线迹（椭圆鼓包），每个周期 n 个、倾斜 tilt。返回高度（无线迹处 -inf）。"""
    th = math.radians(-tilt_deg if mirror else tilt_deg)
    ct, st = math.cos(th), math.sin(th)
    h = np.full(u.shape, -np.inf)
    for k in range(n):
        du = wrapd(u - (k + 0.5) / n)
        dv = v - center
        s = du * ct + dv * st          # 沿线迹长轴
        t = -du * st + dv * ct         # 沿线迹短轴
        r2 = (s / a) ** 2 + (t / b) ** 2
        inside = r2 < 1.0
        prof = np.sqrt(np.clip(1.0 - r2, 0, 1)) ** power
        if twist:
            # 线是几股拧起来的：斜着横跨线迹的几道浅纹
            prof = prof * (1.0 - twist * 0.5 * (1 + np.cos(2 * math.pi * (s / (0.45 * a) + t / (1.6 * b)))))
        h = np.where(inside, np.maximum(h, floor + (top - floor) * prof), h)
    return h


def holes(u, v, pts, r, depth):
    """针眼：小圆坑（u 方向周期 1）。返回高度上限（坑外 +inf）。"""
    h = np.full(u.shape, np.inf)
    for (u0, v0) in pts:
        d = np.sqrt(wrapd(u - u0) ** 2 + (v - v0) ** 2) / r
        h = np.minimum(h, np.where(d < 1, -depth * np.sqrt(np.clip(1 - d ** 2, 0, 1)), np.inf))
    return h


def soften(H, sigma_px=1.3):
    from scipy.ndimage import gaussian_filter
    return gaussian_filter(H, sigma_px, mode=("wrap", "nearest"))


# ---------------------------------------------------------------- 各款
def grain_size(n, tilt):
    p = 1.0 / n
    if tilt:
        return 0.5 * p / math.cos(math.radians(tilt)) * 0.93, 0.205 * p
    return 0.43 * p, 0.115 * p


def lateral_extent(n, tilt):
    a, b = grain_size(n, tilt)
    th = math.radians(tilt)
    return a * math.sin(th) + b * math.cos(th)


def stitch_row(u, v, center, n, tilt, gh, gd=0.55, top=0.40, twist=0.12, mirror=False):
    """压槽 + 一排线迹 + 针与针之间的针眼。"""
    p = 1.0 / n
    a, b = grain_size(n, tilt)
    G = groove(v, center, gh, gd)
    B = grains(u, v, center, n, a, b, tilt, -gd, top, twist=twist, mirror=mirror)
    H = np.maximum(G, B)
    pts = [(((k + 1.0) / n) % 1.0, center) for k in range(n)]
    return np.minimum(H, holes(u, v, pts, 0.065 * p, 0.95))


def style_slant(flip=False):
    """斜针。实测 mirror=True 这一版的拧纹在 ZBrush 默认灯光下更像拧过的线；反斜针直接左右镜像整张图。"""
    u, v = grid()
    n, tilt = 2, 36
    H = stitch_row(u, v, 0.0, n, tilt, lateral_extent(n, tilt) * 1.12, mirror=True)
    return H[:, ::-1] if flip else H


def style_straight():
    u, v = grid()
    n = 2
    return stitch_row(u, v, 0.0, n, 0, lateral_extent(n, 0) * 1.45, top=0.42, twist=0.0)


def style_crease():
    u, v = grid()
    return groove(v, 0.0, 0.055, 0.9, flat=0.1, lip=0.22, lipw=0.6)


def style_edge():
    """边缘压线 + 斜针：笔划左侧一条压痕（靠皮边），右侧一排斜针缝线。"""
    u, v = grid()
    n, tilt = 4, 36
    gh = lateral_extent(n, tilt) * 1.12
    cs = 0.07
    H = stitch_row(u, v, cs, n, tilt, gh, mirror=True)
    C = groove(v, -0.17, 0.03, 0.8, flat=0.1, lip=0.18, lipw=0.6)
    return np.where(np.abs(v - cs) < gh * 1.05, H, C)


def style_double():
    u, v = grid()
    n, tilt = 4, 36
    gh = lateral_extent(n, tilt) * 1.12
    H1 = stitch_row(u, v, -0.14, n, tilt, gh, mirror=True)
    H2 = stitch_row(u, v, 0.14, n, tilt, gh, mirror=True)
    return np.where(np.abs(H1) >= np.abs(H2), H1, H2)


# 名字: (函数, 中文名)
STYLES = {
    "Leather_Stitch_Slant": (lambda: style_slant(False), "皮革缝线-斜针"),
    "Leather_Stitch_SlantR": (lambda: style_slant(True), "皮革缝线-反斜针（斜针的镜像）"),
    "Leather_Stitch_Straight": (style_straight, "皮革缝线-直针"),
    "Leather_Crease": (style_crease, "皮革压线"),
    "Leather_Edge_Crease_Stitch": (style_edge, "皮革边缘压线+缝线"),
    "Leather_Stitch_Double": (style_double, "皮革双排缝线"),
}


# ---------------------------------------------------------------- 输出
def finalize(H):
    H = soften(H)
    Hc = H / falloff(grid()[1])            # 横向补偿笔刷衰减
    m = np.abs(Hc).max()
    if m > 0.97:
        Hc *= 0.97 / m
    return Hc


def to_u16(H):
    g = np.clip(0.5 + 0.5 * H, 0.0, 1.0)
    return (g * 65535.0 + 0.5).astype(np.uint16)


def shade(H, tiles=3, light=(-0.55, -0.55, 0.63), relief=16.0):
    """高度场（u 竖直）转成横向的光照预览：笔划从左到右。"""
    Ht = np.tile(H, (tiles, 1)).T          # 转成 行=v 列=u
    gy, gx = np.gradient(Ht * relief)
    nrm = np.dstack([-gx, -gy, np.ones_like(Ht)])
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    L = np.array(light, float)
    L /= np.linalg.norm(L)
    d = np.clip(nrm @ L, 0, 1)
    img = (0.25 + 0.75 * d)[..., None] * np.array([0.86, 0.78, 0.72])
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))


def icon(H, path):
    """128×128 笔刷图标：深色底上一段竖向的缝线。"""
    sh = shade(H, tiles=1).transpose(Image.Transpose.TRANSPOSE).resize((128, 128), Image.LANCZOS)
    bg = Image.new("RGB", (128, 128), (38, 34, 31))
    mask = Image.fromarray((np.clip(np.abs(H) * 6, 0, 1) * 255).astype(np.uint8)).resize((128, 128), Image.LANCZOS)
    bg.paste(sh, (0, 0), mask)
    bg.save(path)


def main():
    for d in (OUT, ICON, PRE):
        os.makedirs(d, exist_ok=True)
    sheet = []
    for name, (fn, zh) in STYLES.items():
        H = finalize(fn())
        u16 = to_u16(H)
        Image.fromarray(u16).save(os.path.join(OUT, name + ".tif"))
        Image.fromarray((u16 >> 8).astype(np.uint8)).save(os.path.join(PRE, name + "_alpha.png"))
        icon(H, os.path.join(ICON, name + ".png"))
        sh = shade(H)
        sh = sh.crop((0, int(S * 0.15), sh.width, int(S * 0.85))).resize((900, 210), Image.LANCZOS)
        sheet.append((zh, sh))
        print("%-28s min %.2f max %.2f" % (name, H.min(), H.max()))
    W, RH = 900, 250
    allimg = Image.new("RGB", (W, RH * len(sheet)), (40, 40, 40))
    dr = ImageDraw.Draw(allimg)
    try:
        font = ImageFont.truetype("msyh.ttc", 22)
    except OSError:
        font = None
    for i, (zh, im) in enumerate(sheet):
        allimg.paste(im, (0, i * RH + 36))
        dr.text((8, i * RH + 6), zh, fill=(235, 225, 210), font=font)
    allimg.save(os.path.join(PRE, "_总览.png"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
