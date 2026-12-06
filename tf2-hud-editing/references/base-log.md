# #base and #base log

`#base` lets a file pull in keys from another file. "#base log" is the trick of writing that other file from the console at runtime: `con_logfile` sends console output to a file, `echo` writes the content, and `sixense_write_bindings` empties the file first. The HUD's static files `#base` those logged files, so a button can change any layout, color, menu page or material, and the choice survives restarts.

The code below calls the HUD's command prefix `mh_` and its folder `myhud`. Use the HUD's own.

## How #base merges (`KeyValues.cpp`, `RecursiveMergeKeyValues`)

```
"#base" "a.res"
"#base" "b.res"
"Root" { "Panel" { "xpos" "10" } }
```

- **Priority:** the file's own keys win. Then `a.res`, then `b.res`. A key or block already present is kept, and anything new from a base is added. Bases of bases are resolved when that base loads, so they rank straight after it.
- **Root names are ignored.** The base's root block's _children_ merge into this file's root. In `X{Panel{visible 1}}`, `X` is the root key and `{...}` its value, so `X` can be any word.
- **Block names must match case exactly when merging.** The merge compares names with `strcmp`. A base block `"panel"` won't merge into `"Panel"`. It's added as a second sibling block, and the game reads only the first, so the whole base block is ignored. Copy panel names exactly, case included, into every logged file and override. (Plain keys like `visible`/`Visible` are looked up case-insensitively, so only the block names matter.)
- **A missing or empty base file is skipped silently.** Only a developer message is printed (`Couldn't load included keyvalue file`). So:
     - _An empty file must mean the default._ Clearing a file is how you return to the default, and a fresh install with no files behaves the same as a cleared one.
     - A wrong path fails silently too. When something doesn't apply, check the path first (see `recipes.md`).
- `#base` lines must sit outside every block. Put them at the top of the file.

## #base paths

`ParseIncludedKeys` takes the folder part of the including file's path, as it was loaded, and appends the `#base` string to it _without normalizing it_. Then:

- **Paths are relative to the folder of the file with the `#base` line.** Count `../` up to `tf/`:

     | File with the `#base`                                           | Path to `tf/cfg/myhud/x.txt`           |
     | --------------------------------------------------------------- | -------------------------------------- |
     | `resource/clientscheme.res`                                     | `../../../cfg/myhud/x.txt`             |
     | `resource/ui/x.res`                                             | `../../../../cfg/myhud/x.txt`          |
     | `resource/ui/custom/menu/x.res`                                 | `../../../../../../cfg/myhud/x.txt`    |
     | `scripts/hudlayout.res`                                         | `../../../cfg/myhud/x.txt`             |
     | `tf/cfg/myhud/x.txt` (a logged file pointing back into the HUD) | `../../custom/myhud/resource/ui/x.res` |

- **Nested bases join their paths together.** A logged file `#base`d from `resource/ui/x.res` that `#base`s a HUD file is loaded as `resource/ui/../../../../cfg/myhud/x.txt`, and its own `#base` is appended to that. Each level makes the string longer.
- **The joined path is capped at 512 characters, and the operating system's own limit is about 260 on Windows. A path over either limit fails silently.** Keep folder and file names short, keep `#base` chains shallow, and keep files that `#base` each other close together. If an option works for some users and not others, a long install path is a likely cause.
- VMTs count differently. See `vmt.md`.
- A path that goes up to `custom/` and back down by name (`../../../../custom/myhud/...`) only resolves if the HUD folder has exactly that name. This can be used as a folder-name check (see `custom-controls.md`).

## Writing a file from the console

```
// in a cfg the HUD runs at startup, e.g. cfg/mh_setup.cfg
con_timestamp 0                                   // otherwise every line written to a log starts with a timestamp
alias mh_unlog "con_logfile console.log"          // stop writing to our file

alias mh_ammo_clear "sixense_clear_bindings; sixense_write_bindings myhud/mh_ammo.txt"
alias mh_ammo_log   "con_logfile cfg/myhud/mh_ammo.txt"

alias mh_ammo_default "mh_ammo_clear"
alias mh_ammo_center  "mh_ammo_clear; mh_ammo_log; echo #base; echo ../../custom/myhud/resource/ui/custom/ammo/center.res; mh_unlog"
```

```
// resource/ui/hudammoweapons.res: a wrapper holding only #base lines
"#base" "../../../../cfg/myhud/mh_ammo.txt"     // logged option, first so it wins
"#base" "hudammoweapons_base.res"               // the real default layout, last
```

**Never put the real content in the file holding the `#base` lines.** Its own keys outrank every base, so a logged option could never change them. Keep the wrapper to `#base` lines only, with the logged files first and the default file last.

A button runs it: `"Command" "engine mh_ammo_center; hud_reloadscheme"`.

### The commands

| Command                                                 | Path is relative to | Notes                                                                                                                             |
| ------------------------------------------------------- | ------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| `sixense_clear_bindings; sixense_write_bindings <path>` | `tf/cfg/`           | Leaves the file completely empty. **Only works on files under `tf/cfg/`.** That's why every logged file lives in `tf/cfg/<hud>/`. |
| `con_logfile <path>`                                    | `tf/`               | Appends all console output to the file until logging changes. Always write it as `cfg/<hud>/...`.                                 |
| `echo <text>`                                           |                     | Prints text, so it's written to the log.                                                                                          |
| `con_logfile console.log`                               |                     | Moves logging back to the default file.                                                               |
| `exec <hud>/<file>.txt`                                 | `tf/cfg/`           | Runs a logged file as a script. Any extension works. A missing file prints an error and does nothing.                             |

Neither `con_logfile` nor `sixense` creates folders. Create `tf/cfg/<hud>/` on first run with the demo-support recorder, which creates its output folder:

```
alias mh_mkdir "host_writeconfig mh_cfg_backup.cfg full; ds_dir cfg/myhud; ds_log 0; ds_record; ds_stop; exec mh_cfg_backup.cfg"
```

(The `host_writeconfig` and `exec` pair saves and restores the user's settings around it.)

### Rules for what you echo

- **Clear, log, echo, unlog, with nothing else in between.** Everything printed while logging goes into the file: errors, other commands' output, `hud_reloadscheme` messages. Run reloads _after_ `mh_unlog`.
- **Echo one word or opening brace per `echo`.** The game can write the words of one `echo` in the wrong order, which corrupts the file.
     - **Braces are separate words, even without spaces.** The console splits commands at `{ } ( ) ' :` (`CCommand`, `tier1/convar.cpp`), so `echo X{Panel{visible` has five words. In-game, an `echo` like this wrote `X { MainMenuOverride SavelocContainer { {` instead of `X { MainMenuOverride { SavelocContainer {`. It doesn't happen every time, so one good result doesn't prove it's safe.
     - Write `echo X; echo {; echo Panel; echo {; echo visible; echo 1; echo }}`. Closing braces can share an `echo` (`echo }}`) because they're identical, so their order doesn't matter. Don't put anything else in that `echo`.
- **Keep each command under 511 characters.** The game skips longer ones (`COMMAND_MAX_LENGTH`, `tier1/convar.h`). An alias definition is one command, including its name and everything in quotes. Separate `echo`s add up quickly, so move part of a long alias into a helper alias, or use a `#base` pointer.
- **Each `echo` writes its own line.** That's fine for KeyValues, but `exec` runs each line as a separate command. `echo alias; echo mh_x; echo mh_y` doesn't write `alias mh_x mh_y`. When the file is `exec`d, it lists every alias, then *runs* `mh_x` and `mh_y`. In a file you'll `exec`, log only one-word commands: define an alias that does the work, and log its name.
- **No spaces inside a value.** An alias is already in quotes and quotes can't nest, so `labelText "Two words"` is impossible. Instead:
     - Text: define a token in `resource/chat_english.txt` (`"mh_reset_warning" "All your settings will be lost!"`) and echo `labelText; echo #mh_reset_warning`.
     - Colors: echo a scheme color _name_ (`fgcolor_override; echo mh_Red`), not `"255 0 0 255"`.
     - VMT vectors such as `"[1 0 0]"` and `"{255 0 0}"`: put them in a small HUD file and echo a `#base` pointer to it (see `vmt.md`).
- **A label whose text you log needs its `font` and `fgcolor` in the complete block that loads after the log.** Applying the logged `labelText` reapplies all of the label's settings, and any key still missing after merging goes back to its default. Symptom: the logged text (a selected slot, a value) draws in the `Default` font and the scheme's default color, while the rest of the label's control looks right. User-tested with a dropdown that logged its selected value: the font changed until it was defined in the file `hudlayout.res` loads. Load the label's whole block after the logged files, as in "The skeleton" and its table of reset keys in `custom-controls.md`.
- `;` ends a command and `//` starts a comment, so neither can be echoed. Avoid `"` entirely.
- Keep names short. They count toward the path limit, and they're typed in many places. Alias names longer than 31 characters are rejected (`Alias name is too long`), so `<prefix><setting>_<value>` has to fit in 31.

## What to write into a logged file

| Payload              | Echo                                                   | Use for                                                                                                                                                                 |
| -------------------- | ------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Pointer**          | `echo #base; echo ../../custom/myhud/path/variant.res` | Swapping between whole prepared variants (layouts, color sets, VMTs). The variant files live in the HUD and can hold anything, spaces included. Most robust; prefer it. |
| **Inline KeyValues** | `echo X; echo {; echo MainMenuOverride; echo {; echo Page_Two; echo {; echo visible; echo 1; echo }}}` | Small switches, like one panel's visibility or one label's token. No extra file per option, but it can't contain spaces and it's harder to maintain.                    |
| **Script**           | `echo mh_skeys_set_off` (the name of an alias)         | Saved state for toggles and settings that are cvars or aliases. Put the real command in an alias, such as `alias mh_skeys_set_off "alias mh_skeys_toggle mh_skeys_on"`. Define it before you `exec` the file at startup. |

Pointers and inline KeyValues are read by `#base` lines. Scripts are read by `exec`, at startup or from a button (`"command" "engine mh_x_default; exec myhud/mh_x_cur.txt; hud_reloadscheme"`: the exec'd line runs before the rest, tested in-game). One logged file should hold one kind.

## Naming

For each logged setting, use one file `tf/cfg/<hud>/<prefix><setting>.txt`, with aliases `<prefix><setting>_clear`, `<prefix><setting>_log` and one alias per value (`<prefix><setting>_<value>`). One file per independent setting: options that share a file overwrite each other, which is wanted only for mutually exclusive things like menu pages or an open popover.

## Known problems

- Some `#base` log options fail on some systems, Linux especially, and the cause isn't fully known. Path length is the main suspect (see above). Ship commented-out `#base` lines and a short Linux guide so users can pick an option by hand (see `vmt.md`).
- Logged files only change what's loaded _after_ they're written. Apply them with a reload (see SKILL.md, "Reloading").
- If the user deletes `tf/cfg/<hud>/`, every option falls back to its default (empty or missing file). That makes deleting the folder the reset path for a broken config.
