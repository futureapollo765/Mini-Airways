# Mini Airways

**[Play on Scratch](https://scratch.mit.edu/projects/1454394027/) · [Download the latest SB3](https://github.com/futureapollo765/Mini-Airways/releases/latest/download/Mini-Airways.sb3) · [Browse all versions](https://github.com/futureapollo765/Mini-Airways/releases)**

Build an island airline in Scratch 3. Start with a single route, open new sectors and keep up to 24 airports moving. How many passengers can you deliver before a terminal overflows?

**To play online**, click the green flag, then **Start Game → New Game → Start network**. Draw a route between the first two airports.

**To play offline or edit a specific version**, find the version under [Releases](https://github.com/futureapollo765/Mini-Airways/releases) and choose **Assets → Mini-Airways.sb3**. Open it in Scratch or TurboWarp Desktop with **File → Load from your computer**. The project uses standard Scratch blocks and Pen. All six music tracks are included.

| Before the green flag | Home |
| --- | --- |
| ![Mini Airways project thumbnail with a jet over the islands](docs/thumbnail.png) | ![Home with the three menu buttons, World best and Your best](docs/home.png) |

The [thumbnail](docs/thumbnail.png) appears once per fresh project load. The green flag goes straight to the home menu. Stopping the game leaves the last frame visible. Restarting, returning home and loading a save all skip the cover.

## Your first week

1. Drag from BAY to KAI. You can also tap BAY, choose **Connect** and tap KAI. Each new link uses one aircraft, one route permit and a gate at each airport.
2. When another airport opens, connect it to the network. Passengers transfer automatically along the fastest available path. Only arrivals at their final destination count toward PAX.
3. Tap an airport to inspect demand by destination. The ring eases toward the new queue size. The count and warning color update immediately. Amber starts at 70% capacity. A terminal that stays full for 20 simulation seconds ends the run.
4. Tap a line or its midpoint to manage a flight. **Menu → Routes** works even when lines overlap. Add a second plane or apply a seat kit. On a paired route, **Other plane** switches the selected aircraft and **Recall other** brings the other aircraft back after landing. Recall the extra before rerouting.
5. Each week supplies more aircraft and links. Choose a bonus aircraft, gate permit, terminal expansion or seat kit. Spend permits and expansions at an airport and kits on a plane. A gray lock explains why an upgrade is unavailable. Tapping it leaves the panel open and uses no supplies.

| Route map | 3D view |
| --- | --- |
| ![The week-eight network in 2D](docs/chart.png) | ![The week-eight network with all 16 airports](docs/terrain.png) |

*Both previews replay Pen commands from the same paused week-eight save at twice the stage resolution.*

[Watch the 15-second camera tour](docs/camera-tour.mp4) to see a network tilt, rotate, pan and return to the chart. The clip replays the game’s Pen commands at 30 frames per second and shows the gray locks on airport and aircraft upgrades.

**2D and 3D share a single map.** Press **V** or tap the view button to tilt the chart. You can reverse the tilt at any time. The camera keeps its center and zoom, and the route distances stay fixed. In 3D the three round controls on the right select **Orbit**, **Pan** or **Reset** from top to bottom. Mint marks the active drag mode. Hover over a control to see its name. The hint above the inventory follows the current drag mode. The bottom bar always shows Fleet, Links, Hall, Permits and Kits.

## Map and time controls

| Action | Controls |
| --- | --- |
| Pause and plan | **Space** or the pause button. Use **3x** to toggle speed. |
| Pan and zoom | Drag empty water in 2D or choose **Pan** in 3D. Arrow keys pan in both views. Use **− / +** or **Z / X** to zoom. |
| Find an airport | Hover over an edge dot to see its code. Tap to center the airport, or use **Connect** and choose its dot. **Locate** goes to the most urgent full terminal or the newest airport. |
| Expand the chart | Tap **Sectors** or press **M**. Choose a neighboring sector to open, or select an open area and tap **Locate**. |
| Show the network | **Fit** or **F** restores the overview. **Reset** also resets the 3D camera. |
| Inspect terrain | Choose **3D** or press **V**. Drag water in **Orbit** mode, or use **A / D** to rotate and **W / S** to tilt. |
| Change preferences | Open **Settings** for music, labels, sound effects and **Reduce motion**. Turn on **Reduce motion** to freeze the menu flights and switch regions, gauge levels and views instantly. **Guide → Events** explains disruptions and rewards. |

Eight starting regions unlock with career deliveries. Use the fixed arrows to change the map preview. A lightning badge means flights slow down. A crescent pauses departures. Fly a passenger directly from the pickup to the destination before a charter expires to earn a seat kit. **Daily run** uses the local date. **Play again** restarts the previous run from day one with its original seed.

## Grow one network to 24 airports

Each region has 16 scheduled airports in its home area. Open eight surrounding sectors in any connected order during the same run. Your first expansion unlocks at **50 delivered passengers**. The later milestones are 200, 500, 900, 1,400, 2,000, 2,750 and 3,600. They use the current network’s PAX total. Opening a sector keeps your score intact.

1. When **Sectors** turns gold, open the map. Start on any side of Home. A corner becomes eligible once a sector sharing an edge with it is open.
2. Select **Open sector**. The game pauses and frames the new airport alongside the nearest available gate. You receive a plane, a route permit and a gate permit. The new terminal holds 90 passengers.
3. Connect the airport before pressing **Play**. Existing routes keep their endpoints, and scheduled airports continue to appear. Long-haul aircraft travel faster and demand arrives in more widely spaced waves as the network grows.
4. Use **Fit** for the whole network or **Sectors → Home → Locate** for the original islands. At the widest zoom, small markers show queue sizes. Hover for an airport code or zoom in for the full gauges. **Guide → Growth** covers expansion and autosaves.

| Opening the last sector | The expanded network |
| --- | --- |
| ![Palm available beside seven open sectors](docs/sectors.png) | ![All 24 airports connected on one chart](docs/expanded.png) |

**[Try the expanded save](docs/expanded.txt)** in **Start Game → Load Game**. This paused week-eight network earned all eight sectors and delivered 3,606 passengers using normal weekly supplies.

## Music

Open **Settings → Music** at home or **Menu → Music** during a run. The playlist plays six mellow instrumentals in shuffled order, about 15 minutes in total. All six play before the next shuffle, and the first track of a new shuffle always differs from the last one.

- Tap a title to start a new shuffle with that song. **Next** skips ahead.
- **Mute** silences the music while the playlist continues. **Sound effects** controls the chime independently.
- The playlist plays offline. Loading a save leaves the song and music preference alone.

[Track list, sources and Scratch credits](music/README.md) · [Preview the playlist](docs/music.png)

## World best

Home and **Start Game → New Game → Logbook** show the most passengers delivered in one continuous run. A passenger counts once, on arrival at their final destination. If you load a save, the world record counts only deliveries you make after loading. **Your best** keeps the full passenger total from your session or save. The Logbook also shows your top three completed runs and six milestones.

To compete together, play the same shared project on Scratch with cloud access. [TurboWarp uses its own cloud service](https://docs.turbowarp.org/cloud-variables). Home and Logbook use the same labels.

| World best | Meaning |
| --- | --- |
| Syncing… / No data | The game is waiting for its first valid score. You can play offline. A late score appears automatically. |
| PAX | Highest score received from the connected service in this session. |
| saved | A previous record verified by the publisher is higher than the data received so far. |
| local | This tab sent a new score or attempted a manual restore. Scratch changes the local value immediately, so delivery is unconfirmed. |

The game uses one cloud variable, `☁ World best PAX`. Zero is the empty file value. The game waits for a positive whole number to remain stable for two seconds, then checks the latest value again before sending a new record. A tie, lower score, loaded total or missing update cannot start a submission. If two players set records at once, the player who earned the higher score can retry it once. Scratch accepts independent writes, so older clients and simultaneous submissions can still change the server value.

Only the passenger count leaves the game. The game never reads usernames or sends save codes. [Scratch’s public cloud log](https://scratch.mit.edu/cloudmonitor/1454394027/) can associate updates with your Scratch username.

## Save and resume

### Autosaves

Choose **Start Game → Autosaves** or **Menu → Autosaves**. Select one of the three newest checkpoints by region, airport count, week, day and delivered passengers, then choose **Resume**. The network opens paused. Restoring an older slot moves it to the top and keeps the other two available.

After an overflow, **Resume checkpoint** goes straight back to the latest checkpoint in that run. **Autosaves** lets you go back further. **Play again** starts over.

The three slots are shared across networks in this copy. The game saves when you start or load a network, every two game days, after opening a sector and when returning to the main menu. Consecutive openings and the new airport’s first connections while paused share a checkpoint. If a terminal is over 90% full or an overflow alarm is running, automatic updates keep the previous checkpoint. The timer tries again the following day.

| Choose a checkpoint | Recover after a loss |
| --- | --- |
| ![Three local autosaves with airport counts, dates and PAX](docs/autosaves.png) | ![Terminal overflow with Resume checkpoint, Autosaves, Play again and Main menu](docs/overflow.png) |

**Export a code before closing or reloading the project.** Slots survive the green flag while the project stays open. They live in local Scratch lists, so saving an edited project file can also include those slots. The distributed SB3 starts empty. No checkpoint is sent to the cloud.

### Portable save codes

- Choose **Menu → Save Game**. In the editor, right-click the **SaveCode** list and select **Export**. The visible row can be shortened with an ellipsis. The exported text contains the whole code.
- Without list export, choose **Read code** and join the pages in order. Keep the prefix. Original networks use `MA1-`, expanded networks use `MA2-` to include their chosen sectors. Spaces and line breaks are optional.
- Choose **Start Game → Load Game**, paste the complete code and press Enter. A valid network opens paused. Submit an empty answer to cancel. Damaged codes are checked before the running game is replaced.
- A checkpoint or code restores your career, logbook, settings, network and camera. Camera coordinates and angles are rounded. Rewinding also rewinds your eligible deliveries. Loading a code or pressing the green flag starts fresh record credit, so previous deliveries cannot be submitted again.

**[Try the original week-eight save](docs/week-8.txt)** to explore a full home region with all eight expansions available. Copy its text into **Load Game**. It opens in 3D with 16 airports, 19 aircraft and 4,006 delivered passengers. Time is paused just before the next weekly supply. Check BAY and OAK before pressing Play.

## Credits and permissions

[Mini Airways on Scratch](https://scratch.mit.edu/projects/1454394027/) by [FutureApollo765](https://scratch.mit.edu/users/FutureApollo765/) is an unofficial project inspired by [Mini Airways](https://miniairways.co/play). The island charts, artwork, interface, chime and Scratch scripts are original.

- The author's original material shared on Scratch is available under [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/). When sharing a remix, credit FutureApollo765, link the Scratch project and license, describe your changes and follow the share-alike terms.
- [HoliznaCC0's music](music/README.md) is under CC0 1.0. The track list includes the sources and edits.
- The generator, tests, documentation and unpublished additions have separate terms. Read the [repository license](LICENSE) before reusing them. A GitHub release does not by itself establish that a version was shared on Scratch.

## Rebuild and test

The editor opens on the small **Airport input** sprite for a faster start. Select **Dispatch** for the game logic, Pen rendering and menu costumes. The repository includes both the [editable SB3](Mini%20Airways.sb3) and its generator. Rebuilding overwrites the SB3, so save any direct Scratch edits separately. Use Python 3.10 or later, Node.js 24 with npm, and either Arial or Liberation Sans in regular and bold TTF files. Set `MA_FONT_DIR` if the generator cannot locate the fonts. The checked-in build uses Arial on macOS.

```sh
npm ci --ignore-scripts
npm run build
npm test
```

- `network.py` contains the simulation, menus, motion and route controls. `terrain.py` prepares one set of contour paths and heights. `camera.py` projects the islands, airports and flight arcs together. `movement.py` handles the springs and interactive controls.
- `thumbnail.py` draws the Stage backdrop. The build exports the identical PNG to `docs/thumbnail.png`. Every Pen frame starts with a full-stage background, so the cover stays hidden until a fresh load.
- `art.py` draws the original artwork. `display.py` translates drawing operations to Pen lines and costume stamps. Twenty-four transparent input targets remember quick airport presses. The separate clone renderer has been retired.
- `music.py` defines the Stage playlist and shuffle. The six files in `music/` are ready for offline builds. `test-music.js` checks playback order, track selection, muting and navigation using simulated sound completions.
- `sectors.py` maps stable network IDs to physical sites. `test-sectors.js` checks unlocks, the projection cache, edge selection, 24-airport recovery, the third route page and 120 aircraft on 60 links.
- `codec.py` generates the MA1 and MA2 encoder and decoder. `checkpoints.py` manages three local snapshots. `test-checkpoints.js` exercises safe saves, slot rotation, paused edits, invalid codes and recovery after overflow. `build.py` compiles a limited Python syntax into editable Scratch blocks, generates the chime and packages the assets.
- `audit.py` checks the archive, asset hashes and sizes, block references, starting state and common privacy risks. `test.js` runs the packaged game in Scratch VM, including transfers, overload, replay, timing, navigation, the camera transition, terrain alignment, disabled upgrades, save integrity and a 40-route stress case.
- `test-cloud.js` runs independent players and passes scores through the Scratch cloud interface in memory. It checks the digits and labels on both menus, silent connections, delayed and invalid data, separate servers, saved records, ties and simultaneous records without contacting a public server.
- `test-restore.js` runs the upload copy in Scratch VM. It clicks the publisher's recovery block and checks that delayed scores, invalid input, ties and repeated clicks cannot lower the record.

To run the same checks against a local TurboWarp VM checkout, set `TURBOWARP_VM` to its module path. Set `TW_COMPILE=0` to also test the interpreter. For publication, use the clean build from the generator so it contains no play session or pasted code.

### Updating an existing Scratch leaderboard

GitHub releases start with an empty leaderboard. To preserve a verified high, check the project’s Scratch cloud history and run `python3 tools/scratch_upload.py --best N` with the highest verified passenger count in place of `N`. The tool audits the release and creates a separate SB3 in `dist/`. Use this file only for the project whose history you checked. Never transfer scores between Scratch and TurboWarp.

The upload copy displays the verified count as **saved** until the server catches up. Normal play can submit only a newly earned score above both the saved count and the highest score seen in the session. The green flag never submits the saved count.

1. Open the existing project’s editor, use **File → Load from your computer**, then **Save now**. Reopen the project in a fresh signed-in tab with cloud access.
2. Check the cloud history again. Under **See inside → Variables**, click the `☁ World best PAX` reporter to read the current score. If a higher record exists or the variable already matches the saved record, skip the restore.
3. Only if the saved record still stands and the variable is lower, select **Airport input → Code** and click the yellow **broadcast [Restore record]** block once. Wait eight seconds. It checks for changes before sending the saved count and can send it only once per open copy. Avoid saving the running editor state over the clean upload.
4. Open the same project in another signed-in tab and press the green flag. Confirm the record in the cloud log and look for **PAX** next to the score on Home. **Saved** or **local** alone cannot confirm a server update. If the server keeps returning zero, automatic submissions stay paused.

## Version history

Starting with **v1.0.0**, each [release](https://github.com/futureapollo765/Mini-Airways/releases) includes an editable `Mini-Airways.sb3` and its `SHA256SUMS.txt` checksum. Keep a copy of your save code before switching versions. Earlier builds may not recognize features introduced later.

When a push to `main` changes `Mini Airways.sb3`, the [release workflow](.github/workflows/release.yml) checks the committed file and runs the game tests before publishing the next patch version. Documentation edits leave the release history unchanged. Maintainers can retry from **Actions → Release Mini Airways → Run workflow** on `main`. The workflow skips an already released build and leaves older downloads intact.
