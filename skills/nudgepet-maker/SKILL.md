---
name: nudgepet-maker
version: "0.2"
license: MIT
description: Creates, validates, and packages custom .nudgepet desktop mascot bundles for NudgeLine (macOS) from user pet photos or original character descriptions. Use when the user asks to make a NudgeLine pet, convert a pet photo into a .nudgepet file, or validate/package PNG frames for NudgeLine.
---

# NudgePet-Maker Skill

Create sandbox-safe `.nudgepet` v1 bundles for [NudgeLine](https://github.com/rareram/NudgeLine) from a user's own pet photo or original character idea.

## Originality & Safety Guidance

NudgePet-Maker is built for users' own pets, self-avatars, objects, and original characters. Keep the tone helpful, never preachy:
1. **Guide toward original designs first.** If the user mentions a third-party copyrighted/trademarked character or another person's likeness, briefly note that third-party IP or portrait rights can cause legal issues when shared—and may be blocked by image models anyway—then offer an original design capturing a similar vibe instead.
2. **Avoid harmful or illegal content.** Do not assist with unlawful, abusive, or deceptive content.
3. **Keep metadata clean.** Avoid putting third-party IP or trademark names in `name`, `sound`, or comments so the bundle stays safe if the user ever shares it.
4. **Never scold.** Frame rights notes as looking out for the user (protecting their creations and avoiding trouble when sharing), not policing them.

---

## Target Specification (`.nudgepet` v1)

- **Canvas**: `160 x 232 px` (`@4x` RGBA transparent PNG). Max allowed per frame is `1024 x 1024 px`, but `160 x 232 px` is the native ratio (`40 x 58 pt` rendered).
- **Modes (Standard vs. Freeform)**:
  - **Standard Mode (`accessories.enabled: true`, default)**: Follow the hanging-pose anchor guidelines below so 3-slot seasonal/event accessories (`hat`: `santaHat`, `gat`, `rubberDuck`, `miniSnowman`; `eyes`: `sunglasses`, `swirlGlasses`; `paw`: `nationalFlag` & paw props) align naturally. Rendering Z-Order is fixed as `eyes < hat < paw`, and NudgeLine applies 2D rigid-body rotation from `headTrack4x` so head and face accessories stay locked together.
  - **Head Tilt & Angle Tuning**: Built-in pets tilt their heads about `+15°` clockwise. If a custom pet faces straight (`0°`) or tilts differently, set optional `angleDeg` (`-45 ~ +45°`) on `accessories.hat` / `eyes` / `paw` or `itemOffsets`, or adjust the **Angle** slider in NudgeLine's editor.
  - **Freeform Mode (`accessories.enabled: false`)**: For self-avatars, objects, or non-hanging designs where accessories are not needed. Pose/head/paw coordinate rules and `headTrack4x` are optional; keep the `160 x 232` transparent RGBA canvas, left-edge (`x = 0`) alignment, and all 5 security limits intact.
- **Pose & Anchor (Standard Mode)**:
  - Facing right, gripping the left screen edge (`x = 0`).
  - **Upper-left gripping paw** anchored around `x = 0`, `y = 62 px` (`26.7%` of height). Keep this paw fixed across all frames so NudgeLine's hinge-pivot hide motions (`UnitPoint(0.0, 0.267)`) do not float.
  - **Head crown** centered around `x = 80 ~ 90 px`, `y = 14 ~ 32 px`.
  - **Free inner front paw** (right side when facing forward) around `x = 97 ~ 120 px`, `y = 115 ~ 125 px` for holding national flags.
- **Frames & FPS**:
  - `1` frame (static) works immediately for quick previews.
  - `8 ~ 16` frames at `8 ~ 16 FPS` is recommended for smooth looping (`last frame -> frame 0`). Hard limit: `1 ~ 30` frames.
- **Body / Motion Style**:
  - **Long flexible tail (cats, foxes)**: Gentle S-wave traveling down the tail.
  - **Curled/fluffy tail (dogs)**: Upward J-curve wag behind the hind paws (keep hind paws intact, no double-paw artifacts).
  - **Short/no tail (bears, rabbits, hamsters)**: Gentle alternating hind-leg kick and breathing sway.
- **Background & Edges**:
  - 100% transparent background with clean anti-aliased edges (avoid white or dark fringe halos on Light/Dark wallpapers).
- **Multi-State Sets (Power User Tip)**: To give one character multiple moods or activities (e.g., focus, coffee break, sleepy) without exceeding frame/size limits, reuse the same base parts (`body`, `grip_paw`, `tail`) and swap `head` or `free_paw` to export separate `.nudgepet` bundles that the user can switch automatically via Apple Shortcuts.

---

## Step-by-Step Workflow

### Step 1. Gather User Input
Ask for (or infer from the user's message):
- Pet photo or original character description (species, fur/color pattern, vibe)
- Display name (max 40 chars)
- Optional treat emoji (1 emoji, default `🐾`) and short speech bubble sound (max 20 chars, e.g. `Woof!`, `Meow`, `멍!`)
- Preferred production path (pick the best fit or ask if the user wants to experiment):
  - **Path A (Single Still / Direct Frames)**: Fastest 1-frame preview, or packing user-supplied animation frames directly.
  - **Path B (3x2 Parts Sheet -> Layered Rigging)**: Generate all 5 parts (`head`, `body`, `grip_paw`, `free_paw`, `tail`) on one 3x2 sheet for consistent lighting/fur, then animate with `scripts/compose_pet.py --sheet`.
  - **Path C (Individual Parts Folder -> Layered Rigging)**: Use separate transparent PNGs (`body.png`, `head.png`, `grip_paw.png`, `free_paw.png`, `tail.png`, optional `hind_leg_l.png`/`hind_leg_r.png`)—ideal when cutting parts out of an approved still image or swapping one part at a time—then animate with `scripts/compose_pet.py --parts-dir`.

### Step 2. Produce Clean Transparent PNG Assets
- **For Path A (Direct Frames)**:
  1. Generate or edit the base pose at high resolution on a clean solid background, key out the background cleanly to RGBA PNG, and resize to `160 x 232 px` with premultiplied-alpha resampling to avoid edge halos.
  2. If animating directly (`8 ~ 16` frames), keep the upper-left gripping paw (`x = 0, y ≈ 62 px`) locked to Frame 0 and record head offsets into `headTrack4x`.
  3. Save frames in ascending order: `frame_000.png`, `frame_001.png`, ...
- **For Path B (3x2 Parts Sheet) or Path C (Individual Parts Folder)**:
  1. Keep each part cleanly isolated on either a transparent RGBA background OR a flat high-contrast solid background that does not share colors with the pet (e.g., pure magenta `#FF00FF` or chroma green) and pass `--remove-bg` to key it out cleanly with edge defringing. Include a small overlap margin at joints (neck below head, tail root extending slightly behind the body) so moving parts never expose gaps or tear at the root.
  2. Default 3x2 sheet layout (`sheetLayout`): Row 1 = `head | body | grip_paw`, Row 2 = `free_paw | tail | (empty)`.
  3. All scripts and templates are bundled inside this skill directory (`scripts/` and `templates/` relative to this `SKILL.md`, so standalone skill installs work without cloning the full repo). Run `scripts/compose_pet.py` to assemble Z-ordered layers (`tail` behind `body`, `grip_paw` 100% locked at `(0, 62)`), apply the species motion preset (`feline`, `canine`, or `tailless`), generate a visual self-check preview (`--out-preview`), auto-compute exact `headTrack4x` entries, and optionally build & verify `.nudgepet` in one step:

```bash
# Path B: from a single 3x2 parts sheet (add --remove-bg if generated on a solid background)
uv run --with pillow --with numpy scripts/compose_pet.py \
  --sheet ./parts_sheet.png \
  --remove-bg \
  --rig templates/rig.example.json \
  --motion canine \
  --name "Mochi" --snack-emoji "🦴" --sound "Woof!" \
  --out-frames ./frames_dir \
  --out-preview ./preview.png \
  --out-config ./pet_config.json \
  --out-nudgepet ./my_pet.nudgepet

# Path C: from a folder of individual part PNGs
uv run --with pillow --with numpy scripts/compose_pet.py \
  --parts-dir ./parts \
  --rig templates/rig.example.json \
  --motion feline \
  --name "Nabi" --snack-emoji "🐟" --sound "Meow" \
  --out-frames ./frames_dir \
  --out-preview ./preview.png \
  --out-config ./pet_config.json \
  --out-nudgepet ./my_pet.nudgepet
```

If `pillow` and `numpy` are already installed in `python3`, invoke `python3 scripts/compose_pet.py ...` directly. Always open `./preview.png` to visually inspect before delivering:
- Check that joints (head-to-body, tail-to-body) connect cleanly with no floating gaps across the 4 keyframes.
- Check that the gripping paw stays anchored on the red `(0, 62)` pivot mark.
- Check that edges have no white or dark fringe halos on both the Light and Dark checkerboard slots.
- Check the `1x (40 x 58 pt)` thumbnails on the right sidebar to confirm the eyes and silhouette stay crisp at real screen-edge size. If anything looks off, tweak `parts.*.pos` or `targetWidth` in a copy of `templates/rig.example.json` and re-run.

### Step 3. Write Config JSON (Path A)
For Path A, create a config file based on `templates/pet_config.example.json` (Path B/C generate this automatically with exact `headTrack4x`):

```json
{
  "name": "Mochi",
  "fps": 12,
  "leftHideOffset": -23.0,
  "rightHideOffset": 6.0,
  "accessories": {
    "enabled": true,
    "hat": { "x": 0.0, "y": 0.0 },
    "eyes": { "x": 0.0, "y": 0.0 },
    "paw": { "x": 0.0, "y": 0.0 },
    "itemOffsets": {}
  },
  "headTrack4x": [],
  "snackEmoji": "🦴",
  "sound": "Woof!"
}
```

### Step 4. Package and Validate with `pack_nudgepet.py`
Run the zero-dependency packer and verifier:

```bash
python3 scripts/pack_nudgepet.py \
  --frames ./frames_dir \
  --config ./pet_config.json \
  --output ./my_pet.nudgepet

python3 scripts/pack_nudgepet.py --verify ./my_pet.nudgepet
```

Confirm all 5 security checks pass:
- Total size `<= 10 MB`
- Valid v1 JSON schema (`schemaVersion == 1`)
- `1 <= frameCount <= 30`
- Every frame has valid PNG magic bytes and resolution `<= 1024 x 1024`
- All strings and numeric fields are within safe limits

### Step 5. Deliver to User
Give the user the `.nudgepet` file path (and `preview.png` if generated) and remind them:
- Double-click the `.nudgepet` file (or drop it into **NudgeLine > Settings > Appearance > Add Custom Pet**).
- Fine-tune headwear (`Santa Hat`, `Korean Gat`, `Rubber Duck`, `Mini Snowman`), eyewear (`Sunglasses`, `Swirl Glasses`), and paw (`Flag`) positions and angles visually in the editor (X / Y / Angle), then click **Add** (or **Export `.nudgepet`** to share).
- **If NudgeLine is not installed yet**: let the user know they can install NudgeLine for macOS from the Mac App Store (search **NudgeLine**) or view project details at `https://github.com/rareram/NudgeLine`.
