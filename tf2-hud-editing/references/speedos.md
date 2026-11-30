# Speedos: speed, digits and colors

Speedos are materials that use proxies to calculate a value and draw it as a number. The same digit rendering works for other numbers, such as a height counter. Read `vmt.md` first. It covers how proxies work, the proxy reference, sharing logic between materials, limiting the update rate, timer precision, and showing materials in the HUD.

## Speed and colors

- **Speed from position:** differentiate `PlayerPosition` over the `CurrentTime` delta, using `$pos[0]`, `$pos[1]`, `$pos[2]`. Horizontal speed is `sqrt(dx² + dy²) / dt`. Approximate the square root iteratively or use `Exponential` with a log identity.
- **Colors by range:** compute flags for each range and blend `$color` from `$colorMain`/`$colorGood`/... variables. Ranges and colors can be separate `#base`d files, so the menu can log each one independently.

## Speedo digits

All three types use an *animated* VTF and pick what to draw by writing `$frame`. They differ in how much of the number each frame holds. **Use 0-99 by default:** it's the best balance between file size and in-game performance.

| Type     | Each frame holds | Frames | Materials per speedo | DXT5 size (frame size)             | Reference                                                                                          |
| -------- | ---------------- | ------ | -------------------- | ---------------------------------- | -------------------------------------------------------------------------------------------------- |
| `0-9`    | one digit        | 11     | 10 if centred, 4 if right-aligned (up to 4 digits) | 45 KB (64 × 64), 180 KB (128 × 128 or 256 × 64) | Square: [older jumphud height counter](https://github.com/itsmmarc/jumphud/tree/dcdd00840db56894c6ad3490e59501d3d2335d21). Wide: [jumphud 2.5.2](https://github.com/itsmmarc/jumphud/tree/v2.5.2-Pre-Release) |
| `0-99`   | two digits       | 111    | 2 (up to 4 digits)   | 1.8 MB (256 × 64)                  | [latest jumphud](https://github.com/itsmmarc/jumphud)                                              |
| `0-3500` | the whole number | 3501   | 1                    | 57 MB (256 × 64)                   | [jumphud 2.2.4](https://github.com/itsmmarc/jumphud/tree/e2a3fe7122d9067f32cedcb1f1d07c8221ce2072) |

Material counts are for the jumphud layouts. Each material runs its own copy of the proxies, so fewer materials means less proxy work.

For every type, round or truncate the value to a whole number and clamp it to the supported range **before** choosing frames. Otherwise a value like `9.5` is too big for the 1-digit check (`<= 9`) but still draws as `9`. Use 0–9999 for the 0-9 and 0-99 layouts below, and 0–3500 for 0-3500. None of these textures has a minus sign, so for signed values such as vertical speed, use `Abs` first if you want the magnitude.

### Positioning digits with wide frames (0-99 and wide 0-9)

Square 0-9 frames are positioned in the `.res` instead (see [0-9](#0-9-one-digit-per-frame)). With wide frames (256 × 64), stack all of a speedo's digit panels at the **same position and size**, then shift each texture with `$basetexturetransform`:

`translate[0] = offset × $width / $totalWidth`

- `$width` is the spacing between digits and `$totalWidth` is the frame width, both in texture pixels. If you change the frame resolution, update both.
- `offset` is measured in digits. **Positive moves the image left, negative moves it right.**
- **Clamping** controls what happens when a translate moves the image past the edge of its texture. If the VTF is clamped, that part of the image is cut off. If it isn't, that part loops around to the other side. The generator's VTFs are clamped, but jumphud 2.5.2's aren't.
- `$width` differs between fonts. When a menu lets the user switch fonts, log a width file alongside the texture pointer. If the translates are hardcoded, switch those too.

### 0-9: one digit per frame

- **Frames:** 0–9 draw `0`–`9`, centred, and frame 10 is blank.
- **Layouts:** there are two, and the generator can make textures for either. Both use the same frame order and digit logic:
  - **Wide frames, positioned in the VMT:** the panels are stacked and each texture is shifted. This is the newer layout, used by jumphud 2.5.2, and the generator's default.
  - **Square frames, positioned in the `.res`:** each digit has its own square panel. This is the older layout. Tick **Square** in the generator to make these textures.
- **Materials (centred numbers):** one for each digit place in each possible number length, 1 + 2 + 3 + 4 = 10 in total. jumphud names them `d<place>_<length>k`: `d1` is ones and `d4` is thousands, so `d2_3k` is the tens digit of a 3-digit number. The `k` doesn't mean thousands.
- **Logic:** each VMT sets `$digit` to its place value (1, 10, 100 or 1000), plus `$gt` and `$lt` for its number length, and `#base`s the shared logic:
  1. Set a flag when `$gt < value <= $lt`. `$lt` is inclusive because the check uses `LessOrEqual`. The `$gt`/`$lt` pairs are `-1`/`9`, `9`/`99`, `99`/`999` and `999`/`9999`. The `-1` lets a value of 0 show.
  2. `q = Int(value / $digit)`, then `$frame = q - Int(q / 10) × 10`.
  3. If the flag is 0, set `$frame` to 10 (blank). Only the materials for the current number length stay visible, so there are no leading zeros.
- **Offsets** for centred numbers in either layout, from the leftmost digit to the rightmost (positive is left):

  | Number length | Offsets              |
  | ------------- | -------------------- |
  | 1             | 0                    |
  | 2             | 0.5, -0.5            |
  | 3             | 1, 0, -1             |
  | 4             | 1.5, 0.5, -0.5, -1.5 |

  Each material's offset never changes, so its position can be hardcoded.
- **Square layout:** don't set `$basetexturetransform`. Put the digits in a container four times as wide as it is tall and make each panel square, with `"wide" "p0.25"`, `"tall" "f0"` and `"proportionaltoparent" "1"`. The `cs` in `xpos` is a fraction of the panel's own width, so each digit's `cs` value is:

  `-(0.5 + offset × $width / $totalWidth)`

  For example, if the digit spacing is half the frame width, a 4-digit number uses:

  ```
  "d4_4k" { "ControlName" "CTFImagePanel" "xpos" "cs-1.25" "wide" "p0.25" "tall" "f0" "proportionaltoparent" "1" "image" "../speedo/h_sol/d4_4k" }
  "d3_4k" { "ControlName" "CTFImagePanel" "xpos" "cs-0.75" "wide" "p0.25" "tall" "f0" "proportionaltoparent" "1" "image" "../speedo/h_sol/d3_4k" }
  "d2_4k" { "ControlName" "CTFImagePanel" "xpos" "cs-0.25" "wide" "p0.25" "tall" "f0" "proportionaltoparent" "1" "image" "../speedo/h_sol/d2_4k" }
  "d1_4k" { "ControlName" "CTFImagePanel" "xpos" "cs+0.25" "wide" "p0.25" "tall" "f0" "proportionaltoparent" "1" "image" "../speedo/h_sol/d1_4k" }
  ```

  - Neighbouring panels overlap, which is fine because the frames are transparent around the digit. You may need to nudge the positions slightly for some fonts.
  - Spacing is set in the `.res`, so a font with different spacing needs different panel positions, not just a different `$width`.
  - **Right-aligned numbers only need 4 materials**, one for each digit place, because each place always stays in the same spot. Skip the `$gt`/`$lt` check and blank a digit when `value < $digit`, except the ones digit, so 0 still shows.
  - **Reference:** [jumphud's height counter at `dcdd00840`](https://github.com/itsmmarc/jumphud/tree/dcdd00840db56894c6ad3490e59501d3d2335d21) uses 128 × 128 frames. `resource/ui/heighto_center.res` is the centred layout and `heighto_right.res` the right-aligned one. Their materials are in `materials/vgui/replay/thumbnails/heighto/`. Use it for the layout, but use the digit logic above: its older logic has different `$gt` values, and jumphud later replaced it. The [next commit](https://github.com/itsmmarc/jumphud/commit/eca94c1be) moves the centred layout's positions into the VMTs.
- **Wide layout:** stack the panels and hardcode each material's translate (see [Positioning digits](#positioning-digits-with-wide-frames-0-99-and-wide-0-9)). jumphud 2.5.2 does this with 256 × 64 frames, and has `thin` and `wide` sets of translates for different fonts.
- **Match the texture to the layout.** If you use square frames with jumphud 2.5.2's stacked panels, its translates will be wrong because they're for wider frames. Recalculating them doesn't help: larger shifts push the glyph past the edge of a square frame, so it gets cut off or loops around, depending on clamping.
- **Trade-off:** it has the smallest texture, but a centred number needs the most proxy work, because all 10 materials run the logic, including the blank ones. A right-aligned number needs only 4, but that's still twice as many as 0-99.

### 0-99: two digits per frame (recommended)

- **Frames:** 0–99 draw `0`–`99` without leading zeros, 100–109 draw `00`–`09`, and 110 is blank. Every frame has a tens slot and a ones slot on either side of its centre. Frames 0–9 leave the tens slot empty, so their digit sits half a digit **right** of centre.
- **Materials:** a left one (`d_l`, `$isLeft 1`) for the thousands and hundreds, and a right one (`d_r`, `$isLeft 0`) for the tens and ones. Both `#base` the same logic.
- **Logic:** with `high = Int(value / 100)` and `low = value - high × 100`:
  - **Left:** `$frame = high`, or 110 (blank) when `high` is 0.
  - **Right:** `$frame = low`, or `low + 100` when the value is over 99 and `low` is under 10. For example, `5` draws `5`, while `105` draws `1` and `05`.
- **Offsets:** these also account for the empty tens slot.

  | Number length | Left  | Right |
  | ------------- | ----- | ----- |
  | 1             | blank | 0.5   |
  | 2             | blank | 0     |
  | 3             | 1.5   | -0.5  |
  | 4             | 1     | -1    |

  The offset depends on the current value, so calculate it in the proxies. Write the resulting translate to `$translate[0]` and apply it with `TextureTransform`.
- **Trade-off:** the texture is larger than 0-9's, but only 2 materials run the logic, instead of 10 for a centred 0-9 number. It's still small enough to include a texture for each font.

### 0-3500: the whole number per frame

- **Frames:** frame N draws the number N, from 0 to 3500. Each number is already centred and has no leading zeros. There's no blank frame.
- **Materials:** one. There's no digit splitting or `TextureTransform`, and the digit spacing is baked into the texture, so it doesn't need `$width`.
- **Logic:** write the whole-number value straight to `$frame`, clamped:

  ```
  "Clamp" { "srcVar1" "$value" "min" "0" "max" "3500" "resultVar" "$frame" }
  ```

- **Colors:** the generator's white digits can be tinted with `$color`, like the other types. Each number has its own frame, so colors can also be baked in. jumphud 2.2.4 does this, but changing a color or range then means regenerating the texture, and speedos with different colors need separate textures. Its speedo VTFs aren't in the repo (they're gitignored), so use it as a reference for the VMTs, panels and generator scripts.
- **Trade-off:** it has the simplest digit logic and only one material, but:
  - The VTF is very large, which makes the HUD download bigger.
  - Every font needs its own full-size texture, so offering several fonts is costly.
  - It can't show values above 3500. Larger values stay at `3500` unless you make a texture with more frames.

### Making the texture

Use the **Speedo Digit Generator, https://magick.mmarc.net/**:

1. Upload a `.ttf` or `.otf` font, then choose the type and resolution. The resolution is the frame **height**. All three types use wide frames by default, four times as wide as they are tall, so the default of 64 gives 256 × 64. For 0-9 only, you can tick **Square** to make square frames instead (64 × 64 by default). 0-3500 is limited to a height of 256.
2. Set the font size. Changing the resolution resets it to match, so choose the resolution first. For 0-99 and 0-3500, you can also set the padding, which adds space between digits and is baked into the frames. 0-9 has no padding option, because its spacing is set in the VMT or `.res`. Preview the frames to check for clipped or overlapping glyphs.
3. Download `<font name>-speedo.zip`. The name comes from the font, with spaces and special characters replaced or removed so it's safe for Source. The zip contains:
   - `<font name>-speedo.vtf`: the finished animated VTF, with white digits on a transparent background (DXT5, no mipmaps, clamped).
   - `max-char-width.txt`: the digit spacing in pixels, rounded to a whole number, to use as `$width` for 0-9 and 0-99. It's the width of the widest digit, plus the padding for 0-99. For 0-99, keep this value, because it has to match the spacing baked into the frames. For 0-9, you can use a larger or smaller value to change the spacing. 0-3500 doesn't need it.
4. Put the VTF in the HUD's texture folder (one under `vgui/replay/thumbnails/` or `vgui/logos/` to pass sv_pure), renaming it if you like. Point the digit material's `$basetexture` at it. For 0-99, set `$width` and `$totalWidth` to match. For 0-9, use the same two values to work out each material's translate (wide) or each panel's `xpos` (square).
