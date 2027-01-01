# Aragonite 0.3.0

Aragonite manages additional Anvil worlds on one Calcite server. Each definition has a name, a generator preset, a signed 64-bit seed and a startup setting. Players share inventory and progression. The plugin checks entry without changing vanilla portal routing, bed locations or terrain.

## Install

1. Use Minecraft 26.4.1 (protocol 779) with Calcite plugin API 1.170. The reference build is Calcite commit `56cf12c9`. The release includes native Linux x86-64-v3 (AVX2) and ARM64 (ARMv8-A) libraries. No client mod is required.
2. Verify the release with `sha256sum -c SHA256SUMS` in the directory containing both downloads. Native plugins run directly in the server process. Back up the entire save and its plugin data together.
3. With the server stopped, copy the intact archive to `plugins/worlds.calcite`. Keep other copies and loose plugin files outside `plugins/`. Leave the host on Anvil storage.
4. If strict mode is enabled, add `worlds` to the existing comma-separated trust list in `calcite.properties` after reviewing the code. A minimal strict installation has these settings.

```properties
require-trusted-plugins=true
trusted-plugins=worlds
```

Preserve existing trusted IDs. Check that `plugins/capabilities.toml` does not deny `commands`, `events`, `persistence`, `dynamic_worlds`, `world_write` or `player_admin`. The last capability is new in 0.3.0 and lets the plugin disconnect unauthorized arrivals. Start the server and check for `Loaded plugin worlds 0.3.0`.

## Commands

| Command | Default access | Effect |
| --- | --- | --- |
| `/worlds list` | Everyone | List managed worlds with presets and current status. |
| `/worlds create <name> [preset] [seed]` | Operator level 2 | Queue a new definition. Defaults to overworld and a random seed. |
| `/worlds unload <name>` | Operator level 2 | Save, close and disable startup opening. If already offline, disable startup opening. |
| `/worlds load <name>` | Operator level 2 | Reopen using the original settings and enable startup opening. |
| `/worlds tp <name>` | Players | Find a safe landing in an open managed world. |
| `/worlds back` | Players | Return to the center of the previous departure block, preserving view direction. |

Tab completes world names after `/worlds tp `, `/worlds load ` and `/worlds unload `. Suggestions respect access, typed prefix and operation state. A failed open can be retried with load or disabled with unload.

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
| `worlds.bypass` | Nobody | Ignore destination restrictions only |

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

The plugin filters world listings, checks tp and back during landing selection, and checks cancellable cross-world teleports, including redirected portals. On join and world change it checks the actual destination. After respawn it checks again on the next tick, including same-world respawns. A denied arrival triggers a disconnect. The client can receive the position or world data first. Another plugin can cancel a kick. This is unsuitable for keeping terrain confidential. Changing a rule does not automatically remove current occupants. Management permissions remain server-wide. Avoid giving an untrusted player load or unload rights.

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

Wait for `ready` before travel and `offline` before reopening. Opening and saving happen asynchronously. If an unload fails, check the server log for players, busy chunks or I/O errors. Have players leave, let chunk work finish and retry. The manager never kicks players or issues a reset, rollback or deletion.

## Travel and recovery

The landing is a checked entry point near the origin, independent of the vanilla respawn setting. The search samples up to nine chunks along X. In the Nether it scans below the roof. It requires a dry, solid full block with two air blocks above and rejects falling blocks and hazardous floors such as magma. A search may generate chunks. It can miss suitable land. It does not check mobs, nearby hazards, borders, plugin redirects or changes after the check.

A confirmed move replaces the player's single saved return point. Repeating back swaps between two locations. An unavailable or obstructed destination leaves the point intact. Players should depart from solid ground. If a location becomes unsafe, an operator can restore the footing and clearance or use vanilla teleport commands. Wait for travel to finish before reloading. Calcite drops outstanding result callbacks on reload, so a move already underway can lose its return update.

Keep `plugins-data/worlds/` beside the save and `dimensions/worlds/<name>/` inside the save together in backups. Never edit generated metadata to bypass a mismatch. Calcite may reopen an existing folder with identical settings. Use a fresh name and avoid reusing folders. After startup, enabled definitions reopen automatically. An unsuccessful open shows `unavailable`. Check the server log, correct the underlying problem and retry load. Unload the offline definition to suppress future startup attempts. Names stay reserved. There is no import, overwrite or forget command.

## Terrain providers

Presets pair the dimension types `minecraft:overworld`, `minecraft:the_nether` and `minecraft:the_end` with noise settings `minecraft:overworld`, `minecraft:nether` and `minecraft:end`. The creation API has no generator-plugin selector. A separate provider must claim the actual dimension ID or a matching wildcard when it loads. Where multiple providers already claim a new destination, an operator can choose between them in `plugins/overrides.toml` before generating terrain.

```toml
[worldgen]
"worlds:quarry" = "example_provider"
```

This is illustrative. A pin cannot create a missing claim. Check the provider's configuration and saved generator history before making changes. Beta 0.11.3 claims only the two vanilla Overworld and Nether IDs. It would need separate support for named targets, including the correct terrain mode and per-target configuration. Calcite documents that `worldgen_raw_seed()` receives the supplied dynamic seed. Selecting an arbitrary provider at creation time would require a host API or a cooperating provider. Custom Beta worlds are untested and unsupported here.

## Build and verify

The source archive includes the matching MIT-licensed Calcite SDK and its notice under `worlds/assets/`. Use Calx `0.1.0-nightly.202612252353` and the matching Calcite executable on Linux with Bash and binutils.

```sh
export PATH="/path/to/calx/bin:$PATH"
export CALCITE=/path/to/calcite
./build.sh
unzip -l worlds.calcite
readelf -h build/linux-*.so
```

The script packages the native architecture by default. To combine native builds, run it separately on each architecture, copy both libraries into a fresh `worlds/native/` beside the manifest and assets, then run `"$CALCITE" --pack-plugin worlds`. An x64 build can also set `ARM_CALX` to a Bash runner for ARM Calx and `ARM_CC` to a cross-compiler wrapper. The runner must support executing ARM attribute helpers as well as the compiler. Use a clean build path and inspect generated binaries for embedded local paths before publication.

See [the test procedure](TESTING.md) and [the publishing guide](PUBLISHING.md).
