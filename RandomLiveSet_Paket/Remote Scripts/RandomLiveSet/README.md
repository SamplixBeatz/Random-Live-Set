# Random Live Set ("Samplix")

A Max for Live device that builds a random Live Set with one click: it creates MIDI tracks and loads a
random instrument (Ableton stock sounds or your installed VST plug-ins) onto each of them.

It consists of two parts that work together:

| Part | What it does |
|---|---|
| `User Library/RandomLiveSet/` (`RandomLiveSet.amxd` + `rls_window.js`) | The user interface (a floating window), a Max for Live audio effect that lives on the Master track. |
| `Remote Scripts/RandomLiveSet/` | A MIDI Remote Script that does the real work (creating tracks, loading instruments). Max for Live cannot access Live's browser, so this part is required. |

## Requirements

- **Ableton Live 12 Suite.** Suite is needed for the complete set of stock instruments (Operator, Wavetable,
  Drift, Meld, Collision, Tension, Electric, Sampler, ...) and for **Max for Live**.
- macOS is the tested platform. Windows is supported in code but **has not been tested yet**.
- VST plug-ins are optional. The device only uses plug-ins that Live has already scanned.

## Installation

1. **Copy the Remote Script.** Put the whole `RandomLiveSet` folder from `Remote Scripts` into your User Library, in
   `Remote Scripts`:
   - macOS: `~/Music/Ableton/User Library/Remote Scripts/`
   - Windows: `C:\Users\<your name>\Documents\Ableton\User Library\Remote Scripts\`

   (If you moved your User Library, use that location. Create the `Remote Scripts` folder if it does not exist.)
2. **Restart Live.**
3. Open **Settings > Link, Tempo & MIDI**. In a free **Control Surface** slot choose `RandomLiveSet`.
   Set Input and Output to `None`.
4. **Place the device.** Copy the `RandomLiveSet` folder from `User Library` (it holds `RandomLiveSet.amxd` and `rls_window.js`, which must stay together) to a place of your choice (for example
   in your User Library under `Presets/Audio Effects/Max Audio Effect/`). Drag `RandomLiveSet.amxd` onto the
   **Master track**.
5. Click **Show Window**. The floating window opens.

Messages and errors appear in Live's status bar (bottom left).

## Using the device

The device itself only shows **Show Window / Hide Window** and a **README** button that opens this file (the copy `README.md` inside the `RandomLiveSet` Remote Script folder; the Remote Script opens it, so Live must have the script active). Everything else is in the floating window. Drag a corner
to resize it; the proportions stay fixed (60 % to 250 %). The window always has the width of 10 columns, so it does not jump when you change the number of tracks. Position and size are saved globally in `RandomLiveSet/window.txt` (next to the Remote Script) every time you move or resize the window and are restored the next time it opens. Delete that file to reset to the default position.

### Per track (column)

| Control | Function |
|---|---|
| Track number | The track number in Live this column controls (1-99). Missing tracks are created. |
| **Stock / VST / External** | Choose the instrument source: Ableton instruments, VST plug-ins or your own External Instrument presets. |
| Category menu | Stock: the categories of Live's "Sounds" browser (Bass, Pad, Lead, ...), plus **Drums**, **Drums (Empty)** and **All**. VST: **All Installed** (default), Keys, Analog, Wavetable, FM-Digital, Sampler, Hybrid, Acoustic, Experimental, All (List). |
| **Replace / Keep** | *Replace* loads a new random instrument (it removes all devices on the track). *Keep* leaves the track alone. |
| **Random Preset** (Stock only) | Keeps the instrument and loads a different preset of the chosen category. |
| **Randomize** (Stock and VST, not External) | Changes the instrument's parameters by the amount set below. |

**External** loads one of your saved External Instrument presets (the list is `RandomLiveSet/external_instruments.txt`,
see below). The category field then shows an inactive **All (List)**. Within one run every external instrument is used at most once (hardware can only be addressed once); if there are more External columns than listed instruments, the remaining ones are reported and left unchanged. Random Preset and Randomize do not apply to external
instruments and are hidden for such a column. *MPE only* skips external instruments.

Default categories for Stock: Drums, Bass, Piano & Keys, Lead, Guitar & Plucked, Strings, Pad, Brass,
Woodwind, Mallets, Voice, Ambience & FX.

### Bottom row

- **Create Random Instruments**: creates or updates all tracks according to the settings.
- **Keep All / Replace All**: sets every column to Keep or Replace.
- **Randomization Amount** (default 25 %): strength of *Randomize*. Every click starts from the original sound, so
  the sound never drifts away; 0 % restores it. Undo (Cmd/Ctrl+Z) also works.
- **No. of Tracks**: 1 to 10 columns.
- **MPE only**: only use instruments that support MPE (VST: entries marked with MPE in `vst_plugins.txt`).
- **Preset menu** (bottom right): loads a preset for the whole window (number of tracks, Randomization Amount,
  MPE only, Stock/VST/External and category of every track). See *Presets* below.

### Good to know

- Track names start with `#` (Live inserts the track number there), followed by the preset name for Stock instruments (e.g. `# Warm Bass`) or the plug-in name for VST instruments (e.g. `# Serum`). Empty Drum Racks are named `# Drum Rack`.
- A track whose name contains `LS-ScaleLights` is never overwritten; it is moved to the end instead.
- Group tracks and audio tracks with content are skipped.
- Newly created (empty) tracks start at -6 dB, except Drum Racks, which stay at 0 dB. Tracks that already contain
  devices keep their level. The value is `START_VOLUME_DB` in `RandomLiveSet/__init__.py`.
- No additional audio effects are loaded.
- Everything can be undone with Undo.

## Presets

Presets are defined in `RandomLiveSet/presets.txt` (next to the Remote Script). Eight are included:
**Stock** (the default settings), **Stock random** (track 1 Stock Drums, tracks 2-10 Stock: All), **VST** (track 1 Stock Drums, tracks 2-10 VST: Keys, Analog,
Analog, Wavetable, FM-Digital, Hybrid, Acoustic, Acoustic, Experimental), **VST random** (track 1 Stock Drums, tracks 2-10 VST: All Installed),
**VST random List** (track 1 Stock Drums, tracks 2-10 VST: All (List)), **External random** (track 1 Stock Drums, tracks 2-10 External: All (List)),
**One Track** (a single VST track, All Installed) and **Random all** (track 1 Stock Drums; every time you choose it, tracks 2-10 are each set at random
to Stock: All, VST: All (List) or External: All (List); in `presets.txt` this is `track 2-10 = Random`).
Choosing a preset only changes the window; it does not create tracks until you click *Create Random Instruments*.
Replace / Keep is not part of a preset.

```
[My preset]
tracks = 8              # number of columns (1-10)
amount = 30             # Randomization Amount in %
mpe = no                # MPE only: yes / no
track 1 = Stock: Drums
track 2-4 = VST: Analog
```
Tracks that are not listed keep the Stock defaults. After editing the file, close and reopen the window
(*Hide Window*, *Show Window*) to reload the list. The first preset in the file is the Stock default; add as many as you like.
Invalid lines are ignored and reported in Live's `Log.txt`.

## VST plug-ins

- **All Installed** uses every plug-in that Live's plug-in database lists as an *instrument*
  (the "Function" shown in Live's browser). Plug-ins that are not recognisable as instruments are skipped.
- If an effect gets loaded anyway, add its name (lower case, no file extension, one per line) to
  `RandomLiveSet/non_instruments.txt`.
- **External instruments** come from `RandomLiveSet/external_instruments.txt`: one name per line, exactly as the saved
  External Instrument preset (`.adv`) is called in Live's browser, without `.adv`. Included: Akai S20, HYDRASYNTH,
  LIVEN 8bit warps, MEGAfm, Microfreak, Neutron, Peak, SE1X. The presets are searched in Live's Instruments browser and
  in your User Library. Names that cannot be found are reported in Live's status bar ("External Instrument preset not found in Live's browser: ...") and listed in Log.txt. If Live loads only an empty External Instrument, that is reported too. Live Sets (`.als`) cannot be listed.
- The categories **Keys, Analog, Wavetable, ...** use your own list, `RandomLiveSet/vst_plugins.txt`.
  Format, one plug-in per line, name exactly as shown in Live's browser:

  ```
  Serum 2 = Wavetable, MPE
  Diva = Analog
  ```
  Allowed categories: Keys, Analog, Wavetable, FM-Digital, Sampler, Hybrid, Acoustic Instruments, Experimentell.
  Add `MPE` if the plug-in supports MPE. The script does not switch Live into MPE mode.
- If a plug-in exists as VST3, VST2 and AU, the first one found in the browser is used.
- After installing new plug-ins, restart Live.
- Random presets for VST plug-ins are not possible (Live does not expose their presets).

## Customising Randomize

`RandomLiveSet/randomize_params.txt` lists which parameters are changed for each stock instrument. Racks use their
mapped macros. Volume, pitch and tuning are protected. You can edit the file; restart Live afterwards.

## Troubleshooting

- **Nothing happens**: check that `RandomLiveSet` is selected as Control Surface. The device and the script
  talk over local UDP ports 9761 and 9762; they must be free.
- **"No presets for ..."**: Live's category folders may be named differently. Live's log lists the existing folders.
- **The floating window does not appear or is lost**: click *Hide Window*, then *Show Window* again.
  If the device was moved, `rls_window.js` must be in the same folder as `RandomLiveSet.amxd`.
- **Window position**: the default position is tuned for a 1470 px wide screen. Your last position and size are stored in `window.txt`; delete it if the window ends up off-screen.
- **Log file** (useful for bug reports):
  - macOS: `~/Library/Preferences/Ableton/Live <version>/Log.txt`
  - Windows: `C:\Users\<your name>\AppData\Roaming\Ableton\Live <version>\Preferences\Log.txt`

  Search for `RandomLiveSet`.
- On Windows, the plug-in database is read from `%LOCALAPPDATA%\Ableton\Live Database`.
