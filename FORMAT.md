# `.nudgepet` v1 Format Specification

**English** | [한국어](FORMAT_KR.md)

`.nudgepet` is NudgeLine's single-file JSON bundle format for custom desktop pets. Because it is pure JSON with embedded PNG frames and contains no executable code or archive extraction, it is safe to import inside the macOS App Sandbox.

---

## 1. JSON Schema (v1)

```json
{
  "schemaVersion": 1,
  "name": "My Puppy",
  "fps": 12,
  "leftHideOffset": -23.0,
  "rightHideOffset": 6.0,
  "accessories": {
    "enabled": true,
    "hat": { "x": -1.5, "y": 2.0, "angleDeg": 0.0 },
    "eyes": { "x": 0.0, "y": 0.0, "angleDeg": 0.0 },
    "paw": { "x": 5.0, "y": -1.0 },
    "itemOffsets": {
      "gat": { "x": 0.0, "y": -4.0 },
      "rubberDuck": { "x": 0.0, "y": 6.0 },
      "miniSnowman": { "x": 0.0, "y": 6.0 },
      "swirlGlasses": { "x": 0.0, "y": 0.0, "angleDeg": -5.0 }
    }
  },
  "headTrack4x": [
    { "dx": 0.0, "dy": 0.0, "ccwDeg": 0.0 }
  ],
  "snackEmoji": "🦴",
  "sound": "Woof",
  "framesBase64": [
    "iVBORw0KGgoAAAANSUhEUgAA..."
  ]
}
```

### Field Reference

| Field | Required | Type | Allowed Range / Default | Description |
| --- | --- | --- | --- | --- |
| `schemaVersion` | Yes | `Int` | `1` | Must be `1`. |
| `name` | Yes | `String` | Max 40 chars | Display name shown in NudgeLine Settings. |
| `fps` | Yes | `Double` | `1.0 ~ 60.0` (recommended `8 ~ 16`) | Animation playback speed in frames per second. |
| `framesBase64` | Yes | `[String]` | `1 ~ 30` PNG frames | Base64-encoded transparent RGBA PNGs. Data URL prefix (`data:image/png;base64,`) is stripped automatically if present. |
| `leftHideOffset` | No | `Double` | `-60.0 ~ 60.0` (default `-23.0`) | Horizontal hide offset for `tailPeek` motion. |
| `rightHideOffset` | No | `Double` | `-60.0 ~ 60.0` (default `6.0`) | Horizontal hide offset for `headPeek` motion. |
| `accessories` | No | `Object` | `{ enabled: true }` | Accessory configuration (see Section 2). |
| `headTrack4x` | No | `[Object]` | Up to 30 entries (`dx/dy: -40 ~ 40`, `ccwDeg: -45 ~ 45`) | Optional per-frame head movement in `@4x` coordinates so head accessories stay synced with animated heads. |
| `snackEmoji` | No | `String` | Max 4 chars (default `🐾`) | Emoji shown on the timeline when Reminders use the **Pet Treats** marker style. |
| `sound` | No | `String` | Max 20 chars (default `""`) | Second-line pet sound inside speech bubbles. Leave empty to omit the second line. |

---

## 2. Two-Tier Accessory Coordinates (`@4x` Space)

NudgeLine uses a **two-tier coordinate system** so your pet stays compatible as new accessories are added:

1. **Slot Base Sockets & Angle** (`hat`, `eyes`, `paw`, each `x/y` in `-40.0 ~ 40.0` @4x, optional `angleDeg` in `-45.0 ~ 45.0` degrees):
   - `hat`: Base anchor for head accessories (`santaHat`, `gat`, `rubberDuck`, `miniSnowman`).
   - `eyes`: Base anchor for face/eyewear accessories (`sunglasses`, `swirlGlasses`).
   - `paw`: Base anchor for the pet's inner front paw (right side when facing forward, holding `nationalFlag` and paw props).
   - `angleDeg` is optional and defaults to `0.0` (100% backward-compatible with existing v1 files). Use it when a straight-facing (`0°`) pet needs to counter the built-in `+15°` tilt of glasses or hats.
2. **Per-Item Fine Offsets** (`itemOffsets`, optional dictionary up to 32 keys):
   - Keys match NudgeLine accessory IDs (`"santaHat"`, `"gat"`, `"rubberDuck"`, `"miniSnowman"`, `"sunglasses"`, `"swirlGlasses"`, `"nationalFlag"`).
   - Values (`x/y` in `-40.0 ~ 40.0`, optional `angleDeg` in `-45.0 ~ 45.0`) are **added on top of the slot base socket**:
     `finalTransform = slotBase + itemOffsets[itemId]`
   - Entries with `x == 0`, `y == 0`, and `angleDeg == 0` are omitted automatically on export.
3. **Rendering Layer Order (Z-Order) & Rigid-Body Sync**:
   - Multi-slot rendering order is fixed as **Face (`eyes`) < Head (`hat`) < Paw (`paw`)**, ensuring headwear always sits above eyewear.
   - When `headTrack4x` is present, NudgeLine applies 2D rigid-body rotation around the face pivot so both head and eyewear accessories stay locked to the animated head.
4. **Global Disable (`enabled: false`)**:
   - Set `"enabled": false` if your custom pet has unusual proportions and should not wear accessories.

---

## 3. Canvas & Pose Guidelines

| Guideline | Recommended Value | Why It Matters |
| --- | --- | --- |
| **Canvas Size** | `160 x 232 px` (`@4x`) | Rendered at `40 x 58 pt` on vertical bars and `35 x 50 pt` on the bottom bar. |
| **Format** | Transparent RGBA PNG | Clean alpha edges prevent white/dark halos on both Light and Dark wallpapers. |
| **Orientation** | Facing right, gripping the left bezel (`x = 0`) | NudgeLine mirrors the pet automatically when placed on the right screen edge. |
| **Grip Anchor** | Upper-left paw at `x = 0`, `y ≈ 62 px` (`26.7%` height) | Hide animations rotate around `(0.0, 0.267)`. Keeping this paw fixed prevents floating. |
| **Head Position** | Crown around `y = 14 ~ 32 px`, centered around `x = 80 ~ 90 px` | Aligns naturally with built-in hats without heavy offset tuning. |
| **Free Front Paw** | Inner right-side paw around `x = 97 ~ 120 px`, `y = 115 ~ 125 px` | Aligns naturally with the national flag pole grip. |
| **Frame Count** | `1` (static) or `8 ~ 16` (smooth loop) | Seamless loop (`last frame -> frame 0`) avoids jitter. |

---

## 4. 5-Stage Local Security Validation

Every `.nudgepet` file imported into NudgeLine must pass all 5 checks inside the macOS sandbox:

1. **File size cap**: Rejects files larger than `10 MB` (`10,485,760` bytes) before decoding.
2. **Pure JSON decoding**: Only structured JSON data is parsed — no scripts, binaries, or ZIP archives.
3. **Frame count cap**: Accepts `1` to `30` frames only.
4. **PNG verification & re-encoding**: Checks the 8-byte PNG magic signature (`89 50 4E 47 0D 0A 1A 0A`), enforces max `1024 x 1024 px` per frame, and re-encodes each bitmap to strip hidden metadata or trailing payloads.
5. **Metadata sanitization**: Removes control characters and clamps all numeric fields to safe ranges.
