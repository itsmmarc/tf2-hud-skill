# Live preview (optional)

`scripts/hud_preview.py` reloads the HUD in the running game, takes a screenshot, crops it and saves a PNG you can open with your image-reading tool. It lets you check your own edits instead of asking the user for screenshots.

It's optional. Use it only when it's already set up (see "Is it set up?"). If it isn't, keep working the usual way: tell the user which reload command to run, and ask them to check in-game. Don't ask them to set it up unless they ask how to get previews, or they say they're tired of sending screenshots. Then point them to "Setting it up" once.

## Is it set up?

```
python <skill dir>/scripts/hud_preview.py --check
```

- `connected: Build Label ...`: it works. Use it after your edits (see "The loop").
- `no RCON password`: it isn't set up. Work without it, and don't run it again this session.
- `can't reach the game`: it's set up, but the game is closed or wasn't started with the preview launch options. Ask the user to start TF2 with them, or carry on without previews.

The script needs Python 3.8+ and Pillow (`pip install pillow`). The default capture works on any OS. Finding the `tf/` folder by itself and `--method window` only work on Windows. Elsewhere, set `TF2_DIR`.

## The loop

1. Edit the files.
2. Run the preview with the reload the change needs (the reload table in `SKILL.md`):
   - Most `.res`, hudlayout, animations, logged `#base` files: `hud_preview.py` (it runs `hud_reloadscheme` by default).
   - Main menu and dialogs: `hud_preview.py --full-reload`.
   - A VMT: `hud_preview.py --no-reload --run "mat_reloadmaterial vgui/logos/mh/foo"` (needs `sv_cheats 1`).
   - Schemes, fonts, options pages, `info.vdf`, new files: the script can't apply these. Ask the user to restart the game, then preview.
3. Read the printed console output first. Error lines (a missing file, an unknown command) are cheaper to fix from text than from an image.
4. Open the PNG it saved and compare it with what you meant to build, or with the user's mockup if they gave one.
5. Repeat. Show the user the result when it matches. Don't ask them to check every step.

## Options

| Option | What it does |
| ------ | ------------ |
| `--rect X Y W H` | Crop in `.res` units, using the same syntax as `xpos`/`ypos` (`N`, `cN`, `rN`) and `wide`/`tall` (`N`, `fN`). Copy a top-level panel's values from its `.res`. For a nested panel, add the parents' offsets yourself. `--pad` (default 4 units) adds a margin. |
| `--px X Y W H` | Crop in screen pixels. |
| `--max-side N` | Downscale so no side is longer than `N` pixels (default 1280). `--scale F` resizes by a factor. |
| `--diff` | Compare with the previous capture saved at the same `--out` path. Prints `no visible change`, or the share of pixels that changed and their bounding box. |
| `--full-reload` | `hud_reloadscheme; toggle mat_aaquality`, then waits `--reload-wait` seconds (default 2) for the viewport panels to be recreated. |
| `--no-reload` | Skip the reload. |
| `--run "CMDS"` | Commands to run after the reload, as if they were typed in the console. Use it for HUD aliases, opening a menu or setting a cvar for a state. Repeatable. Its output goes to the game console, not to you. |
| `--query "CMDS"` | Commands whose console output is printed for you, such as a cvar's value or whether a file `exec`s. Repeatable. |
| `--wait S` | Seconds between the last command and the capture (default 0.5). Raise it for animations. |
| `--no-capture` | Run the commands only. |
| `--out PATH` | Where to save the PNG (default `<temp>/tf2_hud_preview/latest.png`). The previous capture is kept next to it as `*.prev.png`. Use a separate `--out` for each area you're tracking with `--diff`. |
| `--method window` | Grab the visible game window instead of using the `screenshot` command. Windows only. It captures whatever is on top, so it only works while the game window isn't covered. |

## Saving tokens

- **Crop every capture.** A crop of the panel you changed costs a fraction of a full 1080p image. Only capture the full screen for layout-wide changes.
- **Downscale** layout checks (`--max-side 800`). Keep full size for borders, 1-pixel offsets and text.
- **Use `--diff`** to check that an edit changed anything at all, before you open the image. `no visible change` after an edit usually means the wrong reload, a `#base` that didn't apply, or the wrong panel.
- **One capture per round of edits.** Batch related changes, then preview once.

## Things that behave differently

- **Commands sent over RCON don't write log files.** While an RCON command runs, its console output goes back over RCON instead of to the console, so `echo` never reaches `con_logfile` and logged `#base` files come out empty. `--run` gets around this by sending `wait 1; <commands>`, which runs them on a later frame, outside the redirect. `--query` doesn't, so never `--query` an alias that writes a file.
- **`--full-reload` recreates the menus.** Anything opened at runtime closes, including panels made visible by a logged `#base` file, until the next `hud_reloadscheme`. To show such a panel again, write its state and reload: `--full-reload --run "mh_show_thing; hud_reloadscheme"`.
- **`--full-reload` flips `mat_aaquality`** every time (see "Reloading" in `SKILL.md`).
- **The screenshot is the rendered frame**, at the game's resolution. `.res` units scale by screen height / 480, and the script prints the scale. Ask the user to keep the game at the same resolution while you work, so crops and diffs stay comparable.
- Screenshots go to `tf/screenshots/` for a moment. The script deletes each one after reading it.
- **The user may have their own copy of the game open** without RCON (the check can't connect, but `tf_win64.exe` is
  running). Don't close it or start a second one over it; ask them.

## Hover, scrolling and timing (Windows)

- **Hover and the mouse wheel** can be tested by moving the real cursor over the game window with `ctypes`:
  `user32.SetForegroundWindow(hwnd)`, `SetCursorPos(x, y)` (move it a pixel and back so the game sees it), and
  `mouse_event(0x800, 0, 0, -120, 0)` for one wheel notch down. Tell the user first: it moves their cursor. Don't
  simulate clicks on buttons that change their settings.
- **Capture hover with `--no-reload`.** After a `hud_reloadscheme` with the cursor already over a button, it keeps its
  hover image but not its `armedFgColor_override` text color until the cursor leaves and comes back. Move the cursor
  off and onto the button, then capture without reloading.
- **Time a click** over RCON: the game answers between frames, so the time from sending `<the button's commands>`
  until an `echo` sent after it returns covers the reload, and a second `echo` covers the next frame too. Compare with a
  plain `echo` (about 20 ms) and take the median of several runs. To see what one file costs, time it again with that
  file emptied.

## Setting it up

For the user. This only needs doing once.

1. Add these launch options to TF2 (Steam > TF2 > Properties > Launch Options), or make a separate shortcut to `tf_win64.exe` with them so normal play is unaffected:
   ```
   -usercon +ip 127.0.0.1 +hostport 27025 +rcon_password <password> +net_start -windowed -noborder -w 1920 -h 1080
   ```
   - `-usercon ... +net_start` opens the game's remote console, so the script can send commands. `+ip 127.0.0.1` only lets programs on this computer reach it. Pick any password.
   - `+hostport 27025` keeps it off port 27015, which other programs often hold (Apple Mobile Device Service does). When something else holds the port, the game can't open RCON, and there's no error.
   - Windowed at a fixed size keeps every capture the same size, and lets you use other windows while the game runs. Capturing works when the game is covered or out of focus.
   - Programs on your computer use this to send console commands, the same way TF2 Bot Detector does. Nothing is injected into the game.
2. Give the script the password. In Claude Code, add it to the HUD project's `.claude/settings.local.json`, which isn't committed:
   ```json
   { "env": { "TF2_RCON_PASSWORD": "<password>" } }
   ```
   If you changed the port, also set `TF2_RCON_PORT`. If the script can't find `tf/` by itself, set `TF2_DIR` to the game's `tf` folder.
3. Optional: allow the command so Claude doesn't ask before each preview. Add `"Bash(python *hud_preview.py*)"` to `permissions.allow` in the same file.
4. Start TF2 with the new options and check: `python <skill dir>/scripts/hud_preview.py --check`.
