# Wasteland Coasters

![Wasteland Coasters](nexus/images/01-title.jpg)

A settlement mod for Fallout 4. Snap coaster track together in the workshop, connect it to the station with one key and ride it with a camera that tilts with the track. It also has ten ready-made coasters, a swing ship, a carousel, spinning teacups, a drop tower, Ferris wheels, a monorail, and switches the passing cart sets off.

This repository holds the sources. The mod files go on Nexus Mods. 한국어 안내는 [README.ko.md](README.ko.md)에 있습니다.

## How it works

- **Track planner.** `src/track.py`, `src/plan.py` and `src/prefabs.py` lay out the pieces and work out the speed along the track. `src/P1NRCClose.inc` does the same in the game and searches for the way back to the station.
- **Ride.** The cart moves from point to point with `SplineTranslateTo`. `src/P1NRCStation.psc.in` is the station, `src/P1NRCCart.psc` the cart, `src/P1NRCRide.psc` the other rides and `src/P1NRCMono.psc` the monorail. On the monorail the game's own view key switches between the seat and the front window.
- **Camera.** `view-plugin` is an F4SE plugin that turns the first-person camera with the cart or the seat and draws companions and settlers in the other seats.
- **Models.** `rides-kit` and `station-kit` hold the Blender scripts and the converters to NIF. Parts built from the game's own models are made on your machine from your installed game.

| Folder | Contents |
|---|---|
| `src` | Track design, plugin and NIF writers, Papyrus scripts, release packer |
| `station-kit` | Platforms, stair towers, landings, legs |
| `rides-kit` | Swing ship, drop tower, Ferris wheels, carousel, teacups, monorail, switches |
| `view-plugin` | F4SE camera plugin (CommonLibF4) |
| `test` | Checks that run in a separate copy of the game |
| `film`, `nexus` | Video editing, parts guide and page text |

## Building

You need Fallout 4 with the Nuka-World and Wasteland Workshop DLC, Python 3 with NumPy and Pillow, and Blender 4.5 for the models.

1. Bake the sheets: `blender -b -P rides-kit/model/bake.py -- 2048 <sheet names>`
2. Convert the models: the `rides-kit/export_*.py` scripts
3. Build the kit: `python src/coaster_kit.py`
4. Pack the release: `python src/release.py <version>`
5. Camera plugin: `view-plugin/build.bat <CommonLibF4> <spdlog> <output folder>`

The scripts also use a few shared helpers from my other projects (NIF, BA2 and ESM readers, a Papyrus compiler wrapper) that are not in this repository, so it does not build as it stands. No game files, built models or videos are stored here.

## Tested

The tests in the game were done on version 1.11.240. For the seat view on older versions, `test/standing.py` rides with a test build of the plugin that undoes what the camera hooks set. The happiness bonus of the rides (`JOY` in `src/coaster_kit.py`) and the cheering after a ride have not been checked in the game. The plugin is also built for 1.10.984 and 1.10.163. I have not run it there myself, but a player on 1.10.163 reported that the seat view works since 1.1.1. The [work log](WORKLOG.ko.md) (Korean) lists what was tested in the game and what was not.

## Licence

`view-plugin` is free software under the [GNU GPL, version 3](view-plugin/LICENSE.txt). For anything else here, please ask before you reuse it. Fallout 4 and its assets belong to Bethesda Softworks. This project has no connection to Bethesda or to any real amusement park.

## Credits

- The F4SE team, and the author of Address Library for F4SE Plugins
- The [CommonLibF4](https://github.com/alandtse/CommonLibF4) contributors and [spdlog](https://github.com/gabime/spdlog)
- Bryant-21 (Fusion Vehicles): the [open-source vehicle plugin](https://github.com/Bryant-21/b21_vehicles) was a helpful reference for the first-person ride camera. No code from it is included.
- Video music: "Main Theme" from [OpenRCT2](https://openrct2.io/) by Allister Brimble, CC BY-SA 4.0
- Made with the help of AI tools, for code, modelling, some textures and text
