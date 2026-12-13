[简体中文](README.md) | **English** | [日本語](README.ja.md)

# LeatherStitch · ZBrush brushes

Six ZBrush brushes for leather straps, buckles and jackets on figurines. Drag once along an edge and you get the pressed groove, the slanted stitches and the needle holes; the stitches follow the stroke around curves.

- Tested in **ZBrush 2022.0.5 / 2024.0.4 / 2025.0.1 / 2026.1**
- One stroke presses the groove and raises the thread at the same time
- Straight lines and S-curves stay continuous, with no visible seams
- Plain Standard brush + alpha, no plugin needed

![The six brushes on straight and curved strokes](docs/brushes.png)

![On a curved strap](docs/strap.png)

> If you find it useful, please give it a ⭐ Star!

## The brushes

| Brush | Result |
|---|---|
| `Leather_Stitch_Slant` | Saddle stitch: groove + slanted stitches + needle holes. The main one |
| `Leather_Stitch_SlantR` | Mirror image of the slanted stitch |
| `Leather_Stitch_Straight` | Straight machine stitch |
| `Leather_Crease` | Single crease line with slightly raised shoulders |
| `Leather_Edge_Crease_Stitch` | Edge crease + slanted stitch in one stroke. The crease is on the left of the stroke direction |
| `Leather_Stitch_Double` | Two rows of slanted stitches |

## Install

1. Download `ZBrush-LeatherStitch_v1.0.0.zip` from [Releases](../../releases) and unzip it.
2. Close ZBrush and copy the 6 `.ZBP` files from `brushes` into the **startup brush folder**:
   - 2022 / 2024 / 2025: `<ZBrush install folder>\ZStartup\BrushPresets`
   - 2026: `%APPDATA%\Maxon\<install folder name>_<id>\ZStartup\BrushPresets` (its `installpath.txt` tells you which install it belongs to)
3. Start ZBrush and pick the `Leather_` brushes from the Brush palette.

Uninstall: delete `Leather_*.ZBP` from those folders.

> **In 2024 / 2025 / 2026, use the startup folder.** In these versions, the first brush you open through LightBox or Load Brush after starting ZBrush draws blurry, and its stitches don't turn with the stroke (a ZBrush issue; 2022 is fine). Brushes loaded from the startup folder and picked from the palette work correctly.

![Tested in four versions](docs/versions.png)

## Tips

1. In Edit mode, just drag along the edge of the strap. LazyMouse is already on for steadier lines.
2. **Draw Size** sets the stitch size. The cursor ring is about twice as wide as the stitch line.
3. **Z Intensity** is not saved with the brush; your current value is used. The default 25 looks right; raise it for deeper stitches.
4. The mesh needs enough resolution: a dozen or more polygons per stitch. Subdivide first if needed, especially for 3D printing.
5. Very tight turns can show small seams; draw slower, in shorter pieces, or with a smaller brush.

## How it works · make your own

- Each brush is a Standard brush with a 16-bit alpha (`alphas\`):
  - Mid-grey does nothing, darker presses in, lighter raises (Alpha → Modify → MidValue = 50).
  - Stroke is Dots with **Roll** (Roll Dist 0.5): the alpha is laid tile after tile along the stroke. Each tile holds an even number of stitches, so neighbouring tiles line up.
  - The brush has a sideways falloff that would make the groove edges shallower; the alphas are pre-compensated with the measured falloff curve.
- `tools\make_alphas.py` generates all alphas (`pip install -r tools/requirements.txt`); stitch pitch, slant and groove width are parameters.
- To build a brush from a new alpha: select Standard → Brush → Clone → Alpha → Import → Alpha → Modify → MidValue 50 → Stroke: Dots, Roll on, Roll Dist 0.5 (patterns that don't change along the stroke, like the crease, don't need Roll) → LazyMouse on → Brush → Auto Masking → BackfaceMask → Brush → Save As.

## License

[AGPL-3.0](LICENSE). It covers redistribution of the brushes, alphas and script themselves; whatever you sculpt with them is yours.
