# HD folder support for Ultimate No Mercy

The `hd-folder-support` branch is an independent Windows prototype based on upstream 0.88.1, commit `1395b1f870ecca243295d6d087576158ff348bf1`. The fork's `main` tracks [upstream](https://github.com/shadynightinteractive/ultimate-no-mercy). Keep gameplay changes on the feature branch.

## Use

1. Build the client using the upstream toolchain and [build instructions](exe/WWFNoMercyRecomp/BUILDING.md). Use a complete initialized, version-matched portable installation for testing. Close the game and back up your installation before changing executables.
2. Place the resulting Ultimate No Mercy.exe in that test installation. The compiler embeds the capability string `UNM_NATIVE_ROSTER_V2`.
3. With [No Mercy Forge](https://github.com/jdmter1991/NoMercyForge) 0.6.0 or later, select the installation, open your own supported disc and export selected assets. Alternatively run `forge.exe export-folder --native-folders --out C:\Mods --source game.iso --source-game --select 0322,0000` and copy the contents of Export into the game.
4. Close the exporter. Launch the game directly. Check the source category, Type arrows, entrances and match. Enable texture packs to use title graphics. Enable full entrances for mapped themes and video.
5. For updates, re-export to the original destination. When copying a replacement by hand, move the earlier collection out of wrestlers first to avoid stale files. Keep other mods and game saves intact.

## Music None

An added wrestler with numeric `"music": 0` in wrestler.json uses the native None slot. Missing, null, empty and out-of-range values retain the previous fallback. Existing folder audio still has priority. Direct exports from compatible Forge versions omit the silent theme when the executable contains `UNM_HD_MUSIC_NONE_V1`. Re-export older Backlash collections to remove their compatibility audio. Portable overlays retain it for stock installations.

## Format and loader

* A collection under `wrestlers` carries normal profile folders and an ignored `_hd` subdirectory. Its `catalog.txt` contains the decimal number of outfits, from 1 to 1024. One indexed collection is supported. Indices are collection-local. Reject multiple active catalogs rather than guessing how to resolve duplicate indices.
* Each numbered outfit folder contains `hd.json`, `hd.bin` and `pictures.pak`. An optional `Entrance` child has the same layout for a complete entrance mesh. The costume descriptor word at byte 0x264 stores 0xE0000000 OR the outfit index shifted left 8 bits, big endian. Full entrance meshes carry the matching bones and attachments. A ring mesh never needs a separate accessory actor in V2.
* The loader reads metadata and validates buffer ranges, then reserves a geometry buffer per active slot using the largest pack size. It keeps the 16 existing on-screen slots. A descriptor, outfit or entrance-state change selects the correct model. Geometry reads are synchronous on binding. Textures use the renderer cache keyed by outfit and picture number. The renderer can retain cached textures after a change. This is not a guarantee of zero transition stalls or a cap of 16 textures.
* Profile folders retain the normal portraits, moves, CPU data, theme.wav and titantron.m2v when mapped. Alternate clips are named titantron_c1.m2v through titantron_c3.m2v. The entrance player gives the selected theme ownership of music during the walk and releases it afterwards. A photo.png supplements photo.bin.
* Arenas and championship graphics continue to use existing `arenas` and `texturepacks` loaders. This branch does not add title slots or new ring collision. A texture replacement is not a new wearable title mesh.
* Keep the legacy native V1 catalog and a V2 collection in separate installs. Avoid mixing older fixed-index HD mods into a V2 collection. Standard non-HD wrestlers can coexist. Only use trusted local mods. The loader does not validate all possible malformed geometry or media.

## Updating from upstream

1. Use **Sync fork** on GitHub for the fork's main branch. Leave the feature branch alone until main is current.
2. In your own fork, open a comparison with **base** `hd-folder-support` and **compare** `main`. Confirm that the base repository is your fork. Merge the upstream changes into the feature branch after reviewing conflicts. Do not send a pull request to upstream.
3. For a local full clone, the equivalent commands are below. Set the upstream remote once. If your clone is shallow, fetch the full history first.

```powershell
git remote add upstream https://github.com/shadynightinteractive/ultimate-no-mercy.git
git fetch upstream main
git switch main
git merge --ff-only upstream/main
git push origin main
git switch hd-folder-support
git merge main
```

4. Review conflicts in model flags, pack allocation, texture IDs, roster paging and the entrance state machine. Rebuild with the matching upstream dependencies. Test a stock install with no catalog, a catalog beyond 14 outfits, both Type changes and entrance transitions, and a bad or incomplete catalog. Recheck a second wrestler, unassigned media, default stories, arena selection and belt textures. Then push `git push origin hd-folder-support`.
5. If upstream adds an equivalent loader, compare its format and capability detection before removing the fork changes. Keep the exporter compatible with the upstream format.

Only source changes belong in this fork. Keep ROMs, discs, exported models, music, videos, local paths and saves out of commits and issue attachments.

## Optional WWF Backlash Preview 6 import

Place your own WWF No Mercy (USA) (Rev 1) and WWF Backlash Preview 6 (USA) ROMs under `roms` and start the HD executable. Keep both ROMs installed. No Mercy Rev 1 remains the base game. Preview 6 is an optional content source, like WrestleMania 2000. Preview 3 contributes CAW parts only. Import prefers Preview 6 if both are present.

* First startup builds the **WWF BACKLASH** select pages, with 95 wrestlers, four looks and four portraits per wrestler. The loader keeps imported models separate from stock characters and streams their resources on demand. A custom select layout can use `{"game":"WWF Backlash"}` in its wrestlers array. An explicit hide-unlisted setting takes priority.
* Preview 6 profiles retain the 320-byte original move file, all 292 unpacked slots, 55 decoded ability fields and the 32-byte packed CPU profile. The importer keeps empty slots empty and maps ally and manager codes to the current folder IDs. Missing targets stay unassigned.
* The match uses Rev 1 move indices. When the original motion is unavailable in Rev 1, the importer reads Preview 6 motion files and their animation records into the folder's move library. The engine installs compatible gameplay records before building follow-ups. See source.custom_move_slots, source.unmatched_moves and source.interpolated_animations in wrestler.json. Three short motion files (4956, 49f4, 49f5) preserve all stored poses and their declared durations. The importer adds intermediate poses using wrapped angles and signed positions. The two paired files use identical insertion times. These poses are estimates.
* Preview 6 uses a shared 166-entry move layout across all ability kinds. The importer writes preview6_layout.bin and preserves the 55 original values in preview6_abilities.bin, including kind 2 for Kurt Angle and Rob Van Dam. Both menu and match use the imported layout. CPU decisions and scripted events still run on the Rev 1 engine and may differ from Project64.
* Entrance files follow the ROM's music and video tables. When an outfit differs, its entrance_c1, entrance_c2 or entrance_c3 directory overrides the default during the walk. The importer keeps original VADPCM samples, loop points and fine tuning. There are 95 theme assignments and 73 nonzero TitanTron assignments. A clip has 72 frames. The game uses its existing folder media decoder. Backlash stages read the screen coordinates from Preview 6. Outfits without footage keep the stage artwork.
* The model loader preserves all three tattoo palettes and reads the twelve Preview 6 hair colours, including facial hair. On update, allow the engine to finish rebuilding its generated folders before starting a match.
* The arena list includes 16 named venues with their own stage parts, apron textures and menu labels. They use the No Mercy RAW ring layout, crowd, collisions and camera system. Invasion has a mesh in a palette field, so one part uses a replacement palette. The four unnamed placeholders are omitted. The title menu uses 11 imported championships with ROM artwork and the engine's native waist geometry.
* No alternate executable code, story mode, emulator save or ROM is included. This import is independent of Forge replacement presets. For a clean test use a separate 0.88.1 folder with only the base game and the two ROMs. After startup run `python verify_backlash.py "path to the game"` to check the generated files.
