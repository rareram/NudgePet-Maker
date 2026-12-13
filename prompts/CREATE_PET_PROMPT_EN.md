# Copy-Paste Prompt: Create a NudgeLine Custom Pet (English)

Copy the prompt below into ChatGPT, Claude, Gemini, or any web AI assistant, and attach **your pet photo** plus **one 4-keyframe reference image**.

- **Attachment 1 (Required)**: Photo of your own pet (or fill in `[My Pet]` below)
- **Attachment 2 (Recommended)**: [`../samples/sapsali_keyframes_4f.png`](../samples/sapsali_keyframes_4f.png) — 4-keyframe visual strip (`188 KB`) showing the locked upper-left paw and full motion range
- **Token-Saving Tip**: Avoid uploading `.nudgepet` files directly into chat just for format reference—their embedded Base64 text consumes tens of thousands of tokens. Attach only the PNG strip above, and use the compact inline JSON schema in Step 2.

> **Copyright Note**: Using your own pet photo or an original character keeps your `.nudgepet` safe to enjoy and share with friends without copyright worries. If you have a favorite vibe in mind, try describing an original character inspired by it.

---

## Step 1: Generate 1 Base Still Image First (Saves Retry Tokens)

Approve the pose and face in 1 frame before expanding to animation.

```text
Create 1 custom desktop mascot base image for the macOS app NudgeLine from my attached pet photo (or description below).

[My Pet]
- Name: [e.g., Mochi]
- Look: [e.g., cream Pomeranian with fluffy ears and a happy smile]
- Motion Type: [Canine (upward tail wag) / Feline (long S-wave tail) / Tailless (gentle alternating hind-leg kick)]

[Specs]
1. Originality: Original character based on my pet/description with its own charm.
2. Output: The attached reference (sapsali_keyframes_4f.png) is a 4-frame strip, but output strictly 1 single character per image, 160x232 px (40:58 portrait), 100% transparent RGBA PNG with clean edges (no white/dark halo).
3. Pose: Match the reference hanging pose—facing right, upper-left paw gripping the left edge (x=0, y≈62px, ~27% from top). Keep crown around x≈80–90, y≈18–30 and free inner front paw around x≈100–118, y≈115–125.
4. Style: Soft 3D storybook illustration with clear eyes readable at 40x58 pt.
```

---

## Step 2: Expand to Animation & `.nudgepet` (After Approving Step 1)

Once you like the Step 1 image, send this short follow-up in the same chat:

```text
Animate the approved base image into a seamless loop.
- Treat Emoji: [e.g., 🦴] / Speech Bubble Sound: [e.g., Woof!]

[Motion Rules]
1. Lock the upper-left gripping paw (x=0, y≈62px) with zero movement across all frames.
2. Establish the 4 key extrema shown in the reference (rest -> down/tilt -> mid return -> up/tilt), then expand to 8–16 frames (160x232 transparent PNGs, frame_000.png...).
3. If you can output downloadable files, package into `.nudgepet` (UTF-8 JSON, <=10MB) or provide `pet_config.json` matching this schema:

{"schemaVersion":1,"name":"Mochi","fps":12,"leftHideOffset":-23,"rightHideOffset":6,"accessories":{"enabled":true,"hat":{"x":0,"y":0},"eyes":{"x":0,"y":0},"paw":{"x":0,"y":0}},"headTrack4x":[{"dx":0,"dy":0,"ccwDeg":0}],"snackEmoji":"🦴","sound":"Woof!","framesBase64":["<BASE64_PNG_0>"]}
```

---

## Ready-to-Use Filled Examples (Pick & Swap Details)

Copy the closest `[My Pet]` block below into Step 1 and swap just the name, fur color, or vibe.

### Example 1. Dog (Canine — Upward Tail Wag)
```text
[My Pet]
- Name: Barley
- Look: Cream Pomeranian with slightly folded fluffy ears, warm smile, wearing a tiny red plaid bandana
- Motion Type: Canine (fluffy tail wagging upward in a J-curve behind the hind paws)
```

### Example 2. Cat (Feline — Long S-Wave Tail)
```text
[My Pet]
- Name: Ginger
- Look: Warm orange tabby cat with an M-stripe forehead, bright green eyes, relaxed gentle smile
- Motion Type: Feline (long flexible tail flowing in a slow, smooth S-wave)
```

### Example 3. Small Pet (Tailless — Hind-Leg Kick)
```text
[My Pet]
- Name: Mochi
- Look: Chubby light-beige golden hamster with tiny round ears and bright dark eyes
- Motion Type: Tailless (gentle alternating hind-leg kick with soft breathing sway)
```
