# NudgePet-Maker

**English** | [한국어](README_KR.md)

Create, fine-tune, and share your own desktop mascots (`.nudgepet`) for [NudgeLine](https://github.com/rareram/NudgeLine) — using your own pet photos or original characters and any AI assistant you already use.

No coding or animation background is required. Everything runs locally on your Mac with a single `.nudgepet` file.

---

## Quick Start (3 Steps)

### Step 1. Try the Official Sample First
1. Download [`samples/sapsali_sample.nudgepet`](samples/sapsali_sample.nudgepet) (click the file on GitHub, then click the **Download raw file** button).
2. Open **NudgeLine > Settings > Appearance > Add Custom Pet** (or simply double-click the `.nudgepet` file in Finder).
3. Drag the file into the editor, try adjusting headwear (Santa Hat, Korean Gat, Rubber Duck, Mini Snowman), eyewear (Sunglasses, Swirl Glasses), and paw (Flag) positions and angles, then click **Add**.

### Step 2. Create Your Own Pet with AI
Choose the path that fits your workflow:

- **Path A: General Users (Web AI — ChatGPT, Claude, Gemini, etc.)**
  1. Download only the 4-keyframe pose & motion reference image [`samples/sapsali_keyframes_4f.png`](samples/sapsali_keyframes_4f.png) (avoid uploading `.nudgepet` directly into chat—its Base64 text consumes heavy input tokens).
  2. Open [`prompts/CREATE_PET_PROMPT_EN.md`](prompts/CREATE_PET_PROMPT_EN.md) and copy the Step 1 prompt (or one of the filled species examples).
  3. Approve 1 base frame first, then send the short Step 2 follow-up prompt (with inline JSON schema) to expand frames or output `.nudgepet`.
- **Path B: AI Agent Users (Claude Code, Antigravity, Codex, etc.)**
  - Install the self-contained [`skills/nudgepet-maker/`](skills/nudgepet-maker/) directory into your agent's skills folder (scripts and templates are bundled inside). Your agent can run direct-frame or layered part-rigging (`compose_pet.py`), generate a visual self-check preview, and pack/verify `.nudgepet` automatically.

### Step 3. Pack into `.nudgepet` and Import into NudgeLine
Download this repository (**Code > Download ZIP** on GitHub and unzip it, or `git clone`), prepare a folder of transparent PNG frames (`frame_000.png` ... `frame_015.png`) and a config file based on [`templates/pet_config.example.json`](templates/pet_config.example.json), then run one command in Terminal (uses macOS built-in `python3`, no extra packages needed):

```bash
python3 scripts/pack_nudgepet.py \
  --frames ./my_pet_frames \
  --config ./my_pet_config.json \
  --output ./my_pet.nudgepet
```

To verify an existing `.nudgepet` file before importing or sharing:

```bash
python3 scripts/pack_nudgepet.py --verify ./my_pet.nudgepet
```

Then double-click `my_pet.nudgepet` (or drop it into **NudgeLine > Settings > Appearance > Add Custom Pet**). You can drag accessories and tune their angle directly on your pet, set a treat emoji and speech bubble sound, adjust hide offsets, and click **Export `.nudgepet`** to share the polished file with friends.

---

## Repository Contents

| Path | Description |
| --- | --- |
| [`README.md`](README.md) / [`README_KR.md`](README_KR.md) | Step-by-step user guide (English / Korean) |
| [`FORMAT.md`](FORMAT.md) / [`FORMAT_KR.md`](FORMAT_KR.md) | Full `.nudgepet` v1 format specification, canvas rules, and 5-stage security limits |
| [`skills/nudgepet-maker/SKILL.md`](skills/nudgepet-maker/SKILL.md) | Reusable AI agent skill with workflow rules and copyright guidance |
| [`prompts/CREATE_PET_PROMPT_EN.md`](prompts/CREATE_PET_PROMPT_EN.md) | Ready-to-copy prompt for general users (English) |
| [`prompts/CREATE_PET_PROMPT_KR.md`](prompts/CREATE_PET_PROMPT_KR.md) | Ready-to-copy prompt for general users (Korean) |
| [`scripts/pack_nudgepet.py`](scripts/pack_nudgepet.py) | Zero-dependency Python 3 `.nudgepet` packer and validator |
| [`scripts/compose_pet.py`](scripts/compose_pet.py) | Layered 2D puppet compositor (parts folder or 3x2 sheet -> animated frames + `headTrack4x`) |
| [`templates/pet_config.example.json`](templates/pet_config.example.json) | Starter metadata template |
| [`templates/rig.example.json`](templates/rig.example.json) | Starter part-rigging layout and motion preset template |
| [`samples/sapsali_sample.nudgepet`](samples/sapsali_sample.nudgepet) | Official original NudgeLine Sapsali sample bundle (16-frame full version) |
| [`samples/sapsali_lite_4f.nudgepet`](samples/sapsali_lite_4f.nudgepet) | Lightweight 4-frame `.nudgepet` sample for quick NudgeLine testing |
| [`samples/sapsali_keyframes_4f.png`](samples/sapsali_keyframes_4f.png) | 4-keyframe pose & motion strip (`640x232`) for attaching to web AI |

---

## Tips for Great Results

- **Keep the gripping paw still**: Your pet holds onto the left screen edge with its upper-left paw (`y ≈ 26.7%` from the top). Keeping that paw anchored prevents awkward floating when your pet hides behind the bezel.
- **Start with 1 frame, then animate**: Even a single clean transparent PNG (`1` frame) works in NudgeLine. Once you like how it looks on your screen edge, expand to `8–16` frames for smooth motion.
- **Tune accessory positions and angles visually**: You do not need to guess exact pixel offsets or angles in JSON. Leave offsets at `0`, import into NudgeLine, and adjust headwear, eyewear, and paw accessories (X / Y / Angle, including tilt correction for straight-facing pets) directly in the editor.
- **Go Freeform when accessories aren't needed**: Want a self-avatar, object, or custom pose without hats, glasses, or flags? Set `accessories.enabled` to `false` and design freely within the `160 x 232` transparent PNG canvas.
- **Switch moods with Apple Shortcuts**: Export multiple lightweight `.nudgepet` states of the same character (e.g., focus, break, sleepy) and switch between them automatically using Apple Shortcuts based on Focus mode or time of day.

---

## Copyright & Safe Sharing Guide

NudgePet-Maker and NudgeLine are creative tools built for **your own pets and original characters**.

- Stick to photos of your own pet, self-avatars, or original designs you have copyright and portrait-right permission to use—that way you can enjoy and share your `.nudgepet` files with friends without legal worries.
- Avoid third-party copyrighted/trademarked characters, unauthorized likenesses, or unlawful/harmful content; try creating an original design inspired by a similar vibe instead.
- You are responsible for ensuring that any `.nudgepet` file you create or share respects applicable intellectual property and portrait rights.

---

## License

- **Code, skill, prompts, templates, and documentation**: [MIT License](LICENSE) (`Copyright (c) 2026 rareram`).
- **Your creations**: Any `.nudgepet` bundle you create with this toolkit belongs entirely to you—the MIT License does not apply to your own output.
- **Official sample artwork (`samples/`)**: Provided for NudgeLine preview and pose reference; see [`samples/NOTICE.md`](samples/NOTICE.md) for commercial redistribution limits.
