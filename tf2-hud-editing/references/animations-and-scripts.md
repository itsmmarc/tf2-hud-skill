# Animations, binds, startup scripts, shaders

## hudanimations

`scripts/hudanimations_manifest.txt` lists the animation files:

```
"hudanimations_manifest"
{
    "file" "scripts/hudanimations.txt"
    "file" "../../cfg/myhud/mh_anim_hitmarker.txt"     // a logged file: animations can be options too
    "file" "scripts/hudanimations_tf.txt"
}
```

**The first definition of an event wins.** Put overrides and logged files _before_ the stock `hudanimations_tf.txt`. A logged file that redefines an event (or points to a variant) changes it. Empty means the next file's version.

Syntax (`AnimationController.cpp`):

```
event HudHealthBonusPulse
{
    Animate  PlayerStatusHealthBonusImage  Alpha  "255"  Linear  0.0  0.2
    Animate  PlayerStatusHealthValue  FgColor  "mh_Buff"  Linear  0.0  0.0
    RunEvent  HudHealthBonusPulseLoop  0.4
}
```

| Command                  | Arguments                                                        |
| ------------------------ | ---------------------------------------------------------------- |
| `Animate`                | panel, variable, value, interpolator, start delay, duration      |
| `RunEvent` / `StopEvent` | event, delay                                                     |
| `RunEventChild`          | panel, event, delay (runs the event scoped to that child)        |
| `SetVisible`             | panel, 0/1, delay                                                |
| `SetInputEnabled`        | panel, 0/1, delay                                                |
| `StopAnimation`          | panel, variable, delay                                           |
| `StopPanelAnimations`    | panel, delay                                                     |
| `SetFont`                | panel, variable, font, delay                                     |
| `SetTexture`             | panel, variable, texture, delay                                  |
| `SetString`              | panel, variable, string, delay                                   |
| `PlaySound`              | delay, sound                                                     |
| `FireCommand`            | delay, command: sent to the panel's `OnCommand`, not the console |

- Interpolators: `Linear`, `Accel`, `Deaccel`, `Spline`, `Pulse <frequency>`, `Flicker <randomness>`, `Gain <bias>`, `Bias <bias>`, `Bounce`.
- Variables: `xpos`, `ypos`, `wide`, `tall`, `Position "x y"`, `Size "w h"`, `FgColor`, `BgColor`, `Alpha`, plus any animation variable a panel declares (search the SDK for `CPanelAnimationVar` in its class).
- Colors are scheme names or `"R G B A"`. Positions are proportional values.
- Find the events the game fires by searching the stock `hudanimations_tf.txt` and the SDK for `StartAnimationSequence`.
- `testhudanim <event>` runs an event from the console. Any alias can trigger an animation that way, **but only with `sv_cheats 1`**: the command is `FCVAR_CHEAT` (`game/client/hud.cpp`). On the main menu (no server) a button can set `sv_cheats 1` first. In-game it works only on servers with cheats on.

## Input display and other key-driven HUD

**These need `sv_cheats 1`**, because they run animations with `testhudanim` (a cheat command). They work on servers with cheats enabled (jump servers usually are) and in local or offline games, not on normal servers. Say so in the feature's description.

Wrap the game's movement commands in HUD aliases that also fire animations:

```
alias +mh_jump "+jump; testhudanim MH_KeyPress_Jump"
alias -mh_jump "-jump; testhudanim MH_KeyRelease_Jump"
```

```
event MH_KeyPress_Jump   { Animate KeyJump BgColor "mh_KeyDown" Linear 0 0 }
event MH_KeyRelease_Jump { Animate KeyJump BgColor "mh_KeyUp"   Linear 0 0 }
```

The user must bind keys to `+mh_jump` instead of `+jump`. List the aliases in `kb_act.lst` so they can rebind from the options menu, and say so in the install notes. For features that change what a key does (a mirrored mode, alternate configs), add a second alias layer: `+mh_moveleft` → `+mh_l_moveleft`, and redefine the middle layer when the mode changes.

## kb_act.lst

`scripts/kb_act.lst` fills Options > Keyboard. It's a flat list of `"command" "label"` pairs:

```
"blank"      "=========================="
"blank"      "MYHUD BINDS"
"blank"      "=========================="
"+mh_jump"   "#Valve_Jump"
"mh_toggle_tp" "Thirdperson (toggle)"
```

- `"blank"` lines are headers.
- Labels can be tokens (`#Valve_Jump`) or plain text.
- Copy the stock file and add to it. Omitting a stock line removes it from the menu.

## Startup scripts

- `cfg/valve.rc` runs at launch. A HUD's copy replaces the stock one, so keep the stock lines (`exec joystick.cfg`, `exec autoexec.cfg`, `stuffcmds`, `startupmenu`) and add `exec mh_setup.cfg`. Another mod's `valve.rc` can win instead. Tell users to add `exec mh_setup` to their `autoexec.cfg` if HUD options stop working.
- `mh_setup.cfg` order: `con_timestamp 0` → aliases → each option's cfg → first-run check (`custom-controls.md`) → `exec` saved state scripts → clear transient logged files → `hud_reloadscheme`.
- Put aliases a menu calls in files exec'd at startup, never only inside a button's command, so they exist after every restart.
- Prefix every alias. Config files the user is expected to edit can be named `#mh_*.cfg` so they sort first and stand out.
- `host_writeconfig <file> full` saves every cvar. Use it with `exec` to protect user settings around commands that change cvars.

## Screenspace shaders

A HUD can post-process the whole screen with a custom pixel shader:

1. Put compiled shaders in `shaders/fxc/<name>_ps20b.vcs`.
2. Add a material:

```
// materials/vgui/replay/thumbnails/sh/night.vmt
screenspace_general
{
    $pixshader "night_ps20b"
    $basetexture "_rt_FullFrameFB1"
    $x360appchooser 1
    $copyalpha 1
    $ignorez 1
}
```

3. Draw it full screen with an `ImagePanel` (`"image" "replay/thumbnails/sh/night"`, `scaleimage 1`, `wide f0`, `tall 480`, very low `zpos`, `mouseinputenabled 0`). For gameplay use a HUD element in hudlayout. For menus, use a panel in `MainMenuOverride`.
4. The full-frame texture needs `mat_viewportscale 0.9999999` (and `mat_viewportupscale 1`) to be filled. Set it when the shader is on and back to `1` when it's off.
5. Make the shader an option with a logged file `#base`d into the panel's file: a pointer to a variant `.res` with a different `image`, or inline `visible 0`.

Credit: cueki's hud-screenspace-shaders is the reference implementation.

## Mirror world (a worked example of combining mechanisms)

- **Picture:** a `flipy` screenspace shader on a full-screen panel. A second copy goes in `MainMenuOverride` (enabled through a logged inline `visible 1`) so menus flip too.
- **Mouse:** `m_yaw -0.022`. Restore `m_yaw 0.022` in the setup script in case the game closed while mirrored.
- **Keys:** swap the middle alias layer (`+mh_moveleft` → `+mh_l_moveright`).
- **State:** a script file logged with the commands to re-enter the mode, `exec`d at startup.
- Known gaps: audio and damage numbers aren't mirrored.

## Preloading

Preloading gets custom images past `sv_pure`. A server's pure rules apply to files loaded while connected to it. A HUD texture (`.vtf`) outside the engine's exempt folders (`materials/vgui/replay/thumbnails/...`, `materials/vgui/logos/...`) that's first requested on a pure server is refused and draws as the missing texture. The `.vmt` itself can sit anywhere (user-tested); only the texture is checked. The main menu has no server and no pure rules, so a texture drawn there loads from the HUD and should stay in memory afterwards (not yet tested in-game).

Draw every such image once, invisibly, on the main menu: an `EditablePanel` of `ImagePanel`s at `xpos 9999`, `#base`d into `mainmenuoverride.res`. List each material whose texture is outside the exempt folders. Moving the texture into one is simpler and certain, so preload only what can't move (stock overrides such as `materials/hud/...`). A material that's never drawn on the menu isn't covered.

A material reloaded later while connected (`mat_reloadmaterial`, or after a map that packs the same file) is probably checked again, so test reload buttons on a pure server (unverified).
