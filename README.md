# Starfall — Orbitals on PC

**Starfall is a native PC port of *Orbitals* for Windows, made by static recompilation.**
Co-op space adventure, split screen, controllers, the game's own rendering — running natively on Vulkan, built on your PC from your own copy.

**v0.2.4** · [Getting started](#getting-started) · [Releases](https://github.com/asomimlrxd/Starfall/releases) · [RecompLauncher and Quiver](#recomplauncher-and-quiver)

[![Windows setup](https://img.shields.io/badge/Windows-Setup-0078D4?style=for-the-badge)](#windows)

[![Get it on RecompLauncher](https://recomplauncher.com/assets/press/launcher/badge-dark.svg)](https://recomplauncher.com/game/starfall)
[![Verified developer on RecompStore](https://recompstore.com/assets/press/verified-dark.svg)](https://recompstore.com/dev/asomimlrxd)
[![Listed on PlayPorted](https://playported.com/badge.svg)](https://playported.com/ports/3229-orbitals/)

Built on [SwitchRecomp by MZ Labs](docs/SWITCH2RECOMP.md). Starfall is a modified version (December 2026) of [Liftoff](https://github.com/Dimi-Sama/OrbitalsPCRecomp) v0.2.1 under the same licence (AGPL v3 with `NOTICE.txt`). Starfall numbers its own releases from v0.1.0.

> [!IMPORTANT]
> **Starfall requires game update 1.0.5.** The base game 1.0.0 alone is not supported.

![Two players in split screen outside the ship, the rainbow curtain behind the bay](docs/images/game-space-coop.jpg)

> This project is independent. It is not affiliated with, endorsed or sponsored by Nintendo or by the developers or publishers of
> *Orbitals*. It contains **no game files, no game code, no keys and no firmware**, and downloads none. You need your own legally
> obtained copy of the game; everything specific to it is generated on your PC from your copy. "Nintendo Switch 2" and "Orbitals" are
> trademarks of their respective owners, used here only to say what this software is compatible with. The screenshots below show the
> game running with this project; the game's art belongs to its owners.

## What Starfall adds

Starfall is built on [Liftoff](https://github.com/Dimi-Sama/OrbitalsPCRecomp) v0.2.1 and adds:

- **A launcher of its own.** Starfall's look in the game's colours, a title screen with a seat for each player (plug in a second
  controller and player 2 takes it), and a new screen for long tasks: a satellite follows the real progress along its orbit while a
  constellation lights up.
- **A smoother frame rate.** The graphics replay is recorded by worker threads, new graphics pipelines are made in the background
  instead of stopping the frame, and the hottest vector and floating-point instructions use SSE helpers. **60 FPS is still
  experimental:** busy scenes can drop below 60, and the work to keep it stable continues.
- **Frame generation at the game's own resolution (experimental, Windows).** AMD FSR shows a generated picture between two of the
  game's, with no upscaler needed. It can be turned on and off while playing: Esc > Graphics > Frame generation. The launcher downloads
  AMD's files only when you ask for them.
- **A launcher in your language.** English, Portuguese (Portugal), Spanish, French and simplified Chinese.
- **The game keeps running when minimized** instead of freezing after a while.
- **Esc opens an in-game menu** with a Game tab: Resume, Credits and Quit game.
- **Faster builds on Windows.** Clang is the default compiler, the largest files are compiled first, and an update of the runtime keeps
  a module built for your processor (a quick update instead of a full recompile).
- **Clearer errors.** Shader preparation says which file it could not read instead of reporting that the game has no shaders.

## Screenshots

| | |
|---|---|
| ![The main menu with the crew](docs/images/game-main-menu.jpg) | ![The burning ship seen from the cockpit after the opening film](docs/images/game-burning-ship.jpg) |
| Main menu | The burning ship, right after the opening film: fire, smoke and the curtain |
| ![Split-screen co-op in the colony corridor](docs/images/game-corridor-coop.jpg) | ![Thrusters in front of the rainbow curtain](docs/images/game-space-curtain.jpg) |
| Local co-op in the colony | Space: thruster trails and the rainbow curtain |

Captured at 1080p.

### PlayStation button prompts

![Both players see a PlayStation Triangle prompt in split-screen co-op](docs/images/game-playstation-prompts.png)

## The launcher

<table>
<tr>
<td width="50%"><img src="docs/images/launcher-title.png" alt="The Starfall launcher's title screen: two seats, player 1 and player 2, each with its controller, above PLAY"></td>
<td width="50%"><img src="docs/images/launcher-settings.png" alt="The launcher's settings, controls tab"></td>
</tr>
<tr>
<td>The title screen has a seat for each player: plug in a second controller and player 2 takes it. Navigate with a mouse, keyboard or controller.</td>
<td>Settings: graphics, controls and the launcher, each change explained.</td>
</tr>
<tr>
<td><img src="docs/images/demo-recompile.png" alt="Recompiling: the progress runs along an orbit over the planet while a constellation lights up"></td>
<td><img src="docs/images/demo-shaders.png" alt="Preparing shaders: the same sky, with the real count of shaders"></td>
</tr>
<tr>
<td><b>Recompiling the game</b> (20–60 minutes for a full build): a satellite follows the real progress along its orbit, a
constellation lights up star by star, and the steps show what is being built.</td>
<td><b>Preparing the shaders</b> (about 15 minutes, once): the same sky, with the real count of shaders.</td>
</tr>
</table>

## Getting started

The supported game version is **update 1.0.5**: a NUP v1 archive with the base game and the 1.0.5 update, or a folder with
`exefs/` and `romfs/` with the update applied. The base game 1.0.0 alone is refused at setup. Saves
belong to the Starfall profile, so installing 1.0.5 keeps them. You also need 16 GB of RAM, a Vulkan 1.3 GPU,
and an internet connection for the initial tool downloads. Allow about 5 GB for the build, plus room for the extracted game when
installing from a `.nup`. Starfall lets you choose the installation folder. [Launcher guide](launcher/README.md#install-and-play)

To update an installation you already have, open the new kit and follow [Updating an installation](launcher/README.md#updating-an-installation).

### Windows

1. Extract the Windows x64 ZIP of the [latest release](https://github.com/asomimlrxd/Starfall/releases) into an empty folder.
2. Double-click **`Orbitals-Launcher.bat`** (it needs Python 3.12+ with Tk and offers to install it with winget if it is missing).
3. Open **SET UP ORBITALS** and choose your `.nup` containing the base game and its 1.0.5 update, or your updated `exefs/` and `romfs/` folder.
   Choose **Clang** (the default) or **GCC** under **Game-code compiler**, then select **INSTALL**. Starfall verifies the build tools and compiles your copy locally.
4. **Prepare now** on the card about the shaders (recommended), then **PLAY**. Plug in a second controller for co-op.

To install from an extracted game folder without the launcher, run these commands from the kit directory.

```powershell
powershell -ExecutionPolicy Bypass -File tools\release\setup-windows.ps1 -GameData D:\path\to\your\Orbitals -Jobs 4
powershell -ExecutionPolicy Bypass -File games\Orbitals\Play-Orbitals.ps1
```

### Linux

Starfall's releases are for Windows. The source also builds on Linux ([Linux build guide](BUILDING.md#on-linux)), but
Starfall has not been tested there yet.

## RecompLauncher and Quiver

**RecompLauncher.** In **Easy Setup**, choose your game files with update 1.0.5 and optionally enable **Compile with Clang** and
**Prepare the shaders**. Easy Setup reuses an installed module when it is compatible. [RecompLauncher setup](launcher/README.md#external-launchers)

**Quiver.** With a version that reads the kit's play manifest, **Play** opens Starfall when setup is needed. Pick your compiler there.
After setup, **Play** starts the selected installation. Both frontends can pass a controller layout for that session.
[Quiver setup](launcher/README.md#external-launchers)

## Status

| | Windows 10/11 x64 |
|---|---|
| Menus, opening film, cutscenes, saves | yes |
| Local co-op (2 players, split screen) | yes |
| Controllers (XInput / SDL), keyboard and mouse | yes |
| 30 FPS, the game's own pacing | yes |
| 60 FPS mode | **experimental** |
| Online / LAN play | no |

Performance varies by scene, hardware and settings. On an RTX 4060 Laptop at 1080p, quieter scenes hold 60 FPS in the experimental mode,
while heavy co-op scenes can run at 40–50 and sometimes lower. Cutscenes hold 60.

[Rendering checks by GPU](GRAPHICS_ACCURACY.md)

## How it works

The game's ARM64 code (ExeFS) is translated to C and compiled with GCC or Clang into a native module (`Orbitals_code.dll` / `.so`). A C
runtime emulates the console's operating system services; the game's graphics API calls (NVN2) are replayed with **Vulkan**, and its
GPU shaders are translated to SPIR-V (a Ryujinx-derived translator on .NET), ahead of time with **Prepare shaders** or as the game first
uses them. The game's data (RomFS) is read as it is from your copy. Unreal Engine, its audio (Wwise) and its movies (Bink) run as the
game's own recompiled code.

## Settings

The launcher's **SETTINGS** set the graphics (preset, frame rate, 3D resolution, display, output size, upscaling, VSync), the controls
and the launcher. On Windows, the game's own **Settings** screen (main and pause menus) also opens **PC settings** in the game window:
window mode, 3D resolution, volume, keyboard player, mouse camera and vibration apply during play.

To quit, open **F10** (or **L + R + Plus** on a controller). On Windows click **Quit game** at the top or choose
**Game → Quit game**. On Linux select **Quit game** at the bottom of the list. Choose **Quit to desktop** to confirm.
**Cancel** is selected first. Unsaved progress will be lost if you quit.

| Setting | Where | Values |
|---|---|---|
| Frame pacing | SETTINGS → GRAPHICS, `Orbitals.ini` `ue_fps` | `0` reference (30 FPS, default), `30` async replay, `60` experimental |
| Internal 3D resolution | presets High / Performance / Low / Custom, F1 during play on Windows | TV 1080p, handheld 900p, 720p, custom ([GRAPHICS_SETTINGS.md](GRAPHICS_SETTINGS.md)) |
| TV aspect ratio and resolution | SETTINGS → GRAPHICS → Display, `Orbitals.ini` `display_resolution` | 1080p by default, up to 2160p in 16:9, experimental 21:9 and 32:9 |
| Output size, window / borderless | SETTINGS → GRAPHICS, `SWR_WINDOW_SIZE=WxH`, `--fullscreen` | the picture scaled to the window, never a change of 3D resolution |
| Ultrawide stretch | SETTINGS → GRAPHICS → Display, `NXRT_VK_STRETCH_WIDE=1` | experimental horizontal stretch to fill a wider window, off by default |
| VSync | SETTINGS → GRAPHICS, `NXRT_VK_PRESENT=fifo|immediate` | |
| Upscale filter | SETTINGS → GRAPHICS or F10 → Upscaling filter | Standard, Sharp, or FSR 1 EASU when the picture is enlarged |
| Keyboard player, volume | `keyboard_player=1|2`, `SWR_AUDIO_VOLUME=0..100` | |
| GPU write-back comparison | SETTINGS → GENERAL → Diagnostics | On compares write-backs on the GPU. Off compares them on the CPU. |

For native ultrawide, select the matching **Window size** or use **Borderless** on an ultrawide display. Some menus and videos retain
their 16:9 framing. [Graphics settings](GRAPHICS_SETTINGS.md)

Renderer switches for troubleshooting (all off unless stated): `NXRT_VK_DEVICE=<index or name>` picks the GPU,
`NXRT_VK_QUAD_SHUFFLE=0|1` (default on for Intel only), `NXRT_VK_SUBGROUP32=0`, `NXRT_VK_SHARED_VOLATILE=0|1` (default on except on
NVIDIA's driver), `NXRT_VK_TBUF_TYPED=0|1|2`, `NXRT_VK_SHADOW_LAZY=0`, `NXRT_VK_WB_GPU=0`, `NXRT_VK_VALIDATION=1` (Vulkan validation
layers, slow). The runtime writes everything it does to `Orbitals.log` beside the executable.

## Reporting a problem

Open an [issue](https://github.com/asomimlrxd/Starfall/issues) and attach a report made with the launcher's **TOOLS → Report a
problem**. The ZIP can include logs with local paths masked, system and GPU information, and settings. Saves are included only when you
select them explicitly. Preview the contents before posting.

## Contributing

Pull requests are welcome. Keep changes small and measurable: a graphics fix comes with before/after captures of the visual suite
(`tools/visual_suite`), a performance change with an A/B of the same scripted path (`tools/claude_laptop/ab_stats.py`). Never commit game
data, shader caches, saves, logs or recompiled code (`tools/release/make_public_tree.py --dry-run` audits a tree).

## Credits

- **[Liftoff](https://github.com/Dimi-Sama/OrbitalsPCRecomp)** by Dimi-Sama, the PC port Starfall is built on, and its contributors:
  see [Liftoff's credits](docs/RELEASE_NOTES_v0.1.7.md#credits).
- **SwitchRecomp by MZ Labs**, the recompiler both are built on. [About SwitchRecomp](docs/SWITCH2RECOMP.md)

## License

The code is GNU AGPL v3 ([LICENSE.txt](LICENSE.txt)) with the additional terms of [NOTICE.txt](NOTICE.txt): forks and derived works
keep the credit "SwitchRecomp by MZ Labs", `NOTICE.txt` and the SwitchRECOMP startup screen. Third-party components keep their own
licenses (Ryujinx's shader translator: MIT; Vulkan headers: Apache 2.0/MIT; Opus, OpenH264, SDL, FidelityFX FSR 1 and the others listed
in [README.txt](README.txt) and NOTICE.txt). The game itself, its code, its data and its art are not covered by any of this and remain
the property of their owners.
