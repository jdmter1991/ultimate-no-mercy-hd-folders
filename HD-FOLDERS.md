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
