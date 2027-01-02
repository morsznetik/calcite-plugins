# Aragonite 0.5.0

Aragonite manages additional Anvil worlds on one Calcite server. Each world has its own travel permissions, destinations and gameplay settings. Players share inventory and progression. **Anyone granted creative in a shared world can carry items back to survival.** Use separate servers for untrusted creative access.

## Install

1. Use Minecraft 26.4.1 (protocol 779) and Calcite API 1.190 or later. This release targets [03ea4ac2](https://github.com/ellipog/calcite/commit/03ea4ac2963d29870566ea5790abbb6a624041f4). No client mod is required.
2. Verify the release with `sha256sum -c SHA256SUMS` in the directory containing both downloads. Native plugins run directly in the server process. Back up the entire save and its plugin data together.
3. With the server stopped, copy the intact archive to `plugins/worlds.calcite`. Keep other copies and loose plugin files outside `plugins/`. Leave the host on Anvil storage.
4. If strict mode is enabled, add `worlds` to the existing comma-separated trust list in `calcite.properties` after reviewing the code. A minimal strict installation has these settings.

```properties
require-trusted-plugins=true
trusted-plugins=worlds
```

Preserve existing trusted IDs. Check that `plugins/capabilities.toml` does not deny `commands`, `events`, `persistence`, `dynamic_worlds`, `world_write` or `player_admin`. The last capability is new in 0.3.0 and lets the plugin disconnect unauthorized arrivals. Start the server and check for `Loaded plugin worlds 0.4.0`.

## Commands

| Command | Default access | Effect |
| --- | --- | --- |
| `/worlds list` | Everyone | List managed worlds with presets and current status. |
| `/worlds create <name> [preset] [seed]` | Operator level 2 | Queue a new definition. Defaults to overworld and a random seed. |
| `/worlds unload <name>` | Operator level 2 | Save and close an empty world. Disables automatic opening unless explicitly overridden. |
| `/worlds load <name>` | Operator level 2 | Reopen using the original settings and enable startup opening unless explicitly overridden. |
| `/worlds tp <name>` | Players | Find a safe landing in an open managed world. |
| `/worlds back` | Players | Return to the center of the previous departure block, preserving view direction. |

Tab completion for tp, load and unload filters by permission and current operation. Use canonical names for administration. Travel accepts aliases and `world.anchor`. All commands below follow `/worlds`. Each also accepts `/mv <verb>` and `/mv<verb>` with the same permissions and arguments. Use `/mv` for help. The syntax differs from Bukkit.

- `/mvtp w:plaza` and `/mvtp a:plaza.shop` travel to a world or one of its anchors.
- `/mvtp p:Alex` and `/mvtp e:plaza:6:-59:6` also require `worlds.position`. Coordinates are integer blocks subject to landing checks.
- `/mvload plaza+ice` and `/mvunload plaza+ice` request up to eight named operations independently. Check the log for completion. A refusal leaves other requests intact.
- `/mvcheck Alex plaza` reports permission, availability, source exclusions, capacity and applicable fare. It does not reserve a place or check the player's balance.
- `/mvcopyrules lobby plaza plaza` requires `worlds.manage` and an empty, open destination. It copies mode, flight, hunger, regen, autoheal, weather and mob filters. Explicit PvP, spawning, difficulty and void overrides also transfer. Travel, identity, generation and access settings stay local. Review creative access first.

Four optional permission nodes default to nobody. Grant `worlds.exempt.fee` or `worlds.exempt.limit` to skip that check and `worlds.exempt.mode` or `worlds.exempt.flight` to skip that override when policies next apply. None grants destination access.

### Travel and settings

| Command | Permission | Effect |
| --- | --- | --- |
| `help`, `version`, `generators` | `worlds.list` | Command overview, running API version or built-in preset list. |
| `coords` | `worlds.coords` | Current dimension, position and rotation. |
| `spawn [world]`, `anchors <world>` | `worlds.teleport` | Visit a world's saved spawn or list named destinations. |
| `send <player> <world[.anchor]>` | `worlds.send` | Request travel for an online player. Their entry rules still apply. |
| `evacuate <origin> <world[.anchor]>` | `worlds.send` | Request travel for all occupants before maintenance. Check who again before unloading. |
| `meet <player>` | `worlds.position` | Visit an online player's current managed block, subject to access and safety checks. |
| `position <world> <x> <y> <z>` | `worlds.position` | Move yourself to an exact checked block. |
| `who <world>` | `worlds.who` | List occupants. |
| `info <world>`, `check <player> <world>` | `worlds.manage` | Show saved and live settings or check the player's access grant. |
| `setspawn`, `anchor set <label>`, `anchor delete <label>` | `worlds.manage` | Manage a spawn or anchor in your current managed world. |
| `modify <world> <key> <value>`, `meta <world> <key> <text>` | `worlds.manage` | Edit a setting or add a short note to info. Use `default` to remove metadata. |
| `time <world> <ticks>`, `weather <world> <clear/rain/thunder> [ticks]` | `worlds.manage` | Set a supported clock or weather state. Weather defaults to 6000 ticks. |
| `border <world> <diameter> <x> <z> [ticks]` | `worlds.manage` | Center and resize a border with an optional transition. |
| `gamerule <world> <rule>` | `worlds.manage` | Inspect the effective value. Most rules remain server-wide. |
| `purge <mob> <radius> <same mob>` | `worlds.purge` | Remove matching living non-player entities in a local cube, radius 1-32. Includes named mobs and pets. Region boundaries can prevent the query. |

For a lobby, create a world, travel to it and stand on a clear block. Then run these commands.

```text
/worlds setspawn
/worlds anchor set shop
/worlds modify lobby pvp false
/worlds modify lobby mode adventure
/worlds modify lobby spawning false
/worlds modify lobby weather false
/worlds modify lobby alias hub
/worlds tp hub.shop
```

| Modify key | Values and behavior |
| --- | --- |
| `alias`, `description` | Unique short name or up to 128 bytes of text. Use `default` to clear. |
| `hidden` | true/false. Hide from player lists and tp suggestions. Use access permissions for privacy. |
| `autoload` | true or false overrides load/unload behavior. Use `default` to follow the last successful open or close. |
| `pvp`, `spawning`, `difficulty` | true/false for PvP and general spawning. Difficulty uses 0-3. Use `default` to stop applying an override. Existing host values may persist. Hardcore forces hard. |
| `blockmob`, `allowmob` | Add/remove a vanilla mob ID such as `zombie`. Filters new spawn events only. |
| `blockreason`, `allowreason` | Block or restore new mob spawns by reason. Choose natural, spawner, spawn_egg, breeding, command, plugin, chunk_generation, structure, conversion or other. A blocked type still stays blocked. |
| `beds`, `anchors` | Set true to honor valid beds or respawn anchors before a respawn route. Both default to false. |
| `keepspawn` | Set true after setspawn to renew the spawn chunk every ten ticks. Up to eight worlds. Clearing spawn disables retention. Ticket budgets can delay renewal. |
| `voiddamage` | true or false. Applies four damage per hit below 64 blocks under the build floor when enabled. |
| `mode`, `flight` | survival, creative, adventure or spectator. Flight accepts true/false. Each accepts `default`. Aragonite saves the original mode and ability flags and restores them on exit. Spectators keep flight. |
| `hunger`, `regen`, `autoheal` | true/false. Disabling hunger guards against food loss and refills low food once a second. Disabling regen blocks eating and peaceful healing. Autoheal requests one health point per second independently. |
| `weather`, `portals` | true/false. Block rain and thunder, or prevent portal use from this world. These flags do not control portal construction. |
| `limit`, `fee` | Maximum players and XP points per voluntary cross-world trip through tp, spawn, back, meet or position. Zero disables each. Staff sends, auto-routing and external teleports are free. The server charges only on arrival. |
| `exclude`, `include` | Block or unblock entry from a specific managed source world. Checked before teleport. |
| `respawn`, `nether`, `end`, `overworld` | Managed destination with a saved spawn, or `default` to clear. Portal keys match the vanilla target. By default respawn routing overrides beds and anchors without changing saved respawn points. |
| `spawn` | `default` clears the saved spawn and resumes terrain search. |

Player portal redirects happen after vanilla exit calculation. A blocked or unsafe route cancels travel. Respawns fall back to vanilla placement when a route cannot be used. Cold terrain can require a second move after placement. Caps are admission checks and concurrent transfers can race. Paid moves have no host request ID, so a matching world change within 200 ticks is used to update back.

To set a welcome world, stand on safe ground in the managed world, run `/worlds setspawn`, then set `welcome_world = "lobby"` in `plugins/worlds/config.toml` using its canonical name. Reload the plugin. Keep the saved location safe. Calcite loads the terrain after selecting it and does not check the footing. An empty string disables welcome placement.

Only players with no saved data or previous visit are routed. A missing spawn, inaccessible world or unavailable destination leaves the server's original placement unchanged. A full selected destination refuses login. Returning players keep the server-selected destination. Neither placement uses a paid teleport or creates a back point.

### World files

| Command | Permission | Effect |
| --- | --- | --- |
| `import <name> <template> <preset> <seed>` | `worlds.backup` | Copy an offline template using its original noise settings. |
| `clone <template> <name> [overworld/nether/end]` | `worlds.backup` | Copy an offline template with the selected base world's generator and seed. Defaults to Overworld. |
| `regenerate <original> <new-name> [seed]` | `worlds.create` | Generate a fresh world beside the original. Only generation settings carry over. |
| `snapshot <name> <name>` | `worlds.backup` | Close and replace the world's single snapshot. |
| `copy <original> <new-name>` | `worlds.backup` | Copy the latest snapshot to a fresh name with the original generator settings. Players need access to both names. |
| `reset <name> <name>` | `worlds.destroy` | Save and unload an empty world, overwrite its snapshot and regenerate terrain in place. Load again after completion. |
| `rollback <name> <name>` | `worlds.destroy` | Replace current files with the snapshot. |
| `remove <name> <name>` | `worlds.destroy` | Forget an offline definition and leave files in place. |
| `delete <name> <name>` | `worlds.destroy` | Permanently delete the managed world and snapshot. |

**Back up before file operations.** Players first request the action with one name, then repeat the exact canonical name twice in the second command within 600 ticks. For example, run `/mvsnapshot plaza`, then `/mvsnapshot plaza plaza`. Console and RCON use the second form directly. Snapshot, rollback and delete require an open, empty, idle world created by Calcite. Wait for the completion log before issuing another command. Load a closed snapshot or restored world with `/worlds load`. Rollback restores world files only. Player and plugin records, settings, anchors and return points remain separate. Remove routes referencing a world before deleting or forgetting it.

Reset uses the same confirmation flow as deletion. It leaves the managed settings and coordinates in place. Verify that old spawns and anchors are still safe before admitting players. Rollback restores the pre-reset snapshot. Make an independent backup first.

Copy uses the last completed snapshot, even if the original has since reopened. The destination has its own access rules. Restrict its name before copying private terrain. Calcite refuses snapshots with pinned generators. A failed copy retains its source in `/worlds info` and prevents replacing or deleting the source snapshot. Retry with load or forget the failed destination with remove. Never retarget an existing save.

Set `world-templates=templates` in `calcite.properties` and stage an offline dimension under `templates/example/`. The host copies region, entities, poi and data into a fresh destination. Neither player files nor level.dat are imported. Match the original generator and seed to avoid seams. Templates are ignored if the destination folder already exists. Never copy a live save.

### Generator and template examples

```text
/worlds generate plaza flat 42 desert false 1*bedrock,4*sandstone
/worlds generate ice overworld 27 snowy_plains true default
/worlds templates
/worlds clonearea example museum overworld -16 -16 16 16
```

Generate requires `worlds.create`. Supply name, preset, seed, biome, structures flag and layers from bottom to top. Use vanilla names without a namespace. Use `default` for a preset's ordinary biome or plains on flat, and for layers on noise worlds. Regenerate preserves the recipe under a new name.

Templates and clonearea require `worlds.backup`. Templates lists names and region directory modification times in Unix milliseconds. Clonearea takes a template, new name, base dimension and inclusive minimum then maximum block X Z. It copies **whole region files** intersecting the rectangle. Missing terrain generates using the selected base dimension. Only stage trusted offline templates.

### Multiverse configuration preview

Run `uv run --with pyyaml tools/multiverse.py /path/to/worlds.yml` to print proposed console commands. Review the output before applying commands to existing managed worlds, especially mode, flight and respawn destinations. The script accepts a top-level world mapping or a `worlds` section. It reports skipped properties on stderr. Terrain, permissions, player data, fees and world creation require separate setup.

### Private worlds

Destinations are public by default. To require an explicit grant even if LuxPerms stops loading, put the following in `plugins/worlds/config.toml` before making the worlds available.

```toml
restricted_worlds = ["ember", "quarry"]
```

Use short names. Apply changes with `plugin reload worlds` and check the log. On a rejected reload the previous configuration stays in effect. A missing file generates an empty list. Preserve this file with your server settings. A provider denial alone cannot protect a public destination when the provider is absent.

A listed world requires its access node or the bypass node, even for an operator. Grant access before logging out in a private world. When access is revoked, move occupants out before they disconnect. To recover a blocked account, restore its grant from the console, let it reconnect, move it to an accessible world, then remove the temporary grant.

### Permissions and LuxPerms

| Node | Default | Scope |
| --- | --- | --- |
| `worlds.create` | OP 2+ | Create any managed world |
| `worlds.load` | OP 2+ | Open any saved definition |
| `worlds.unload` | OP 2+ | Save and close any empty managed world |
| `worlds.list` | Everyone | List accessible definitions |
| `worlds.teleport` | Everyone | Use tp |
| `worlds.back` | Everyone | Use back |
| `worlds.access.<name>` | Everyone except for configured private worlds | See and enter this world |
| `worlds.bypass` | Nobody | Ignore destination permission only |
| `worlds.coords` | Everyone | Read own location |
| `worlds.manage`, `worlds.who`, `worlds.send`, `worlds.position`, `worlds.backup` | OP 2+ | See individual commands above |
| `worlds.destroy`, `worlds.purge` | OP 4+ | Destructive file operations and nearby mob removal |

**Upgrade from 0.1.0.** Replace any grants and denials for `worlds.admin` with the first three nodes and `worlds.visit` with the next three. The two old names have no effect. Set the new rules before letting players join. Saved worlds and player records are unchanged.

LuxPerms is optional. On Linux, install the LuxPerms 0.2.2 archive in the plugins directory alongside Aragonite. Use a Calcite distribution with its matching Wasmtime library. In strict mode merge this grant into `plugins/capabilities.toml`.

```toml
[plugins.luxperms]
grant = ["providers"]
```

Check that both plugins load and LuxPerms is the active permissions provider. If multiple providers are installed, select `permissions = "luxperms"` at the top level in `plugins/overrides.toml`. Confirm that the private list and permissions are in effect with a non-operator account.

For example, the following console commands restrict `ember` to a higher-weight group on a new LuxPerms installation. Substitute the player's name and adjust the weight for your existing groups. Set restrictions before creating the world.

```text
lp group default permission set worlds.access.ember false
lp creategroup members 100
lp group members permission set worlds.access.ember true
lp user WorldTester parent add members
lp user WorldTester permission check worlds.access.ember
```

Use the unqualified world name. Equal group weights can leave the default denial in effect. A direct user rule can override the group. Calcite caches answers within a tick. Wait for the next tick after editing rules before testing or moving players.

The plugin filters world listings, checks tp and back during landing selection, and checks cancellable cross-world teleports, including redirected portals. Before each ordinary login completes, Aragonite checks the final managed destination, access grant and current capacity. The limit exemption applies here too. A failed check refuses the login. On join, hot restart handoff and world change it checks the actual destination again. After respawn it checks again on the next tick, including same-world respawns. A failed check after placement requests a kick. The client can receive the position or world data first. Another plugin can cancel a kick. This is unsuitable for keeping terrain confidential. Changing a rule does not automatically remove current occupants. Management permissions remain server-wide. Avoid giving an untrusted player load or unload rights.

Console commands omit the slash. In a command conflict use `/worlds:worlds list` and the same prefix for other commands.

Use 1 to 32 ASCII lowercase letters, digits, underscores or hyphens. The host qualifies `quarry` as `worlds:quarry`. To specify a seed, include the preset first.

```text
/worlds create quarry overworld -123
/worlds create ember nether 1
/worlds create island end 0
/worlds list
/worlds tp quarry
/worlds back
/worlds unload quarry
/worlds list
/worlds load quarry
```

Wait for `ready` before travel and `offline` before reopening. Opening and saving happen asynchronously. If an unload fails, check the server log for players, busy chunks or I/O errors. Have players leave, let chunk work finish and retry.

## Travel and recovery

The landing is a checked entry point near the origin, independent of the vanilla respawn setting. The search samples up to nine chunks along X. In the Nether it scans below the roof. It requires a dry, solid full block with two air blocks above and rejects falling blocks and hazardous floors such as magma. A search may generate chunks. It can miss suitable land. It does not check mobs, nearby hazards, borders, plugin redirects or changes after the check.

A confirmed move replaces the player's single saved return point. Repeating back swaps between two locations. An unavailable or obstructed destination leaves the point intact. Players should depart from solid ground. If a location becomes unsafe, an operator can restore the footing and clearance or use vanilla teleport commands. Wait for travel to finish before reloading. Calcite drops outstanding result callbacks on reload, so a move already underway can lose its return update.

Keep `plugins-data/worlds/` beside the save and `dimensions/worlds/<name>/` inside the save together in backups. Never edit generated metadata to bypass a mismatch. Calcite may reopen an existing folder with identical settings. Use a fresh name and avoid reusing folders. After startup, enabled definitions reopen automatically. An unsuccessful open shows `unavailable`. Check the server log, correct the underlying problem and retry load.

## Terrain providers

In addition to overworld, nether and end, use `amplified`, `large_biomes`, `caves` or `floating_islands` with the Overworld dimension type. `/worlds create flatcopy mirror` inherits the server Overworld generator and seed, including flat generation if configured there. It copies no player builds. Omit the seed for mirror.

Presets pair the dimension types `minecraft:overworld`, `minecraft:the_nether` and `minecraft:the_end` with noise settings `minecraft:overworld`, `minecraft:nether` and `minecraft:end`. The creation API has no generator-plugin selector. A separate provider must claim the actual dimension ID or a matching wildcard when it loads. Where multiple providers already claim a new destination, an operator can choose between them in `plugins/overrides.toml` before generating terrain.

```toml
[worldgen]
"worlds:quarry" = "example_provider"
```

Run `/worlds target quarry example_provider` with `worlds.create` to preview this entry for a new world. The command writes nothing. Configure the provider to claim `worlds:quarry`, merge the entry into the existing table, restart and verify the provider loaded before creating the world. Calcite ignores a pin without a matching claim. Check the log before allowing travel. The base preset shown by `/worlds info` is separate from the provider.

After a clean save, inspect Calcite's recorded generation history from the Aragonite source directory with Python and uv.

```sh
uv run --with nbtlib python tools/generators.py /srv/calcite/world --expect quarry=example_provider
```

Repeat `--expect` for additional destinations. The read-only check requires a saved terrain replacement for each expected name. A wrapper, missing history or a different provider fails the check. A vanilla-only save can have no history file. Keep the provider, config and history with the save. Changing an override cannot safely migrate generated terrain.

Beta173 0.11.4 claims only the vanilla Overworld and Nether. A separate experimental provider with explicit named targets worked in testing. No Beta plugin is bundled. A provider claiming only vanilla IDs cannot generate a named world through a pin or mirror.

## Build and verify

The source archive includes the matching MIT-licensed Calcite SDK and its notice under `worlds/assets/`. Use Calx `0.1.0-nightly.202612312234` and the matching Calcite executable on Linux with Bash and binutils.

```sh
export PATH="/path/to/calx/bin:$PATH"
export CALCITE=/path/to/calcite
./build.sh
unzip -l worlds.calcite
readelf -h build/linux-*.so
```

The script packages Wasm and the local Linux architecture. Install wasm-ld and use `WASM_ONLY=1` for Wasm alone. An x64 build can also set `ARM_CALX` to a Bash runner for ARM Calx and `ARM_CC` to a cross-compiler wrapper. The runner must support executing ARM attribute helpers as well as the compiler. See the [desktop build instructions](../../README.md#desktop-packages) for Windows and macOS. Use a clean build path and inspect generated binaries for embedded local paths before publication.

See [the compatibility matrix](PARITY.md), [the test procedure](TESTING.md) and [the publishing guide](PUBLISHING.md).
