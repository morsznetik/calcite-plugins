# Aragonite

Manage multiple worlds on one Calcite server. Create a resource world, build a lobby or run an extra Nether. Players can use named anchors, teleport to a checked landing and return to their departure block. Use `/mv` for help or `/mvtp w:quarry` for world travel. Operators can set PvP, difficulty, mob spawning, time, weather, borders and player limits separately.

Run `/worlds create quarry overworld 12345`, wait for `/worlds list` to show ready, then use `/worlds tp quarry` and `/worlds back`. Use `/worlds help` for the other commands. Configure private destinations in `restricted_worlds` and grant access with a Calcite permission provider.

Back up your save and plugin data before using snapshot, rollback or deletion. Templates must be prepared offline. Inventory and progression remain shared, including when switching to creative mode. Aragonite uses Calcite commands, permissions and save formats. It does not import Bukkit plugin configurations.

Plan a new dimension with `/worlds target quarry alpine`. This previews a Calcite provider pin. The terrain plugin must claim `worlds:quarry` at startup. The source package includes a saved generator checker. Use `/worlds copy` for snapshots without generator pins. The confirmed `/worlds reset` operation replaces the last snapshot and regenerates an empty world in place.

Requires Calcite API 1.190 or later with Anvil storage and dynamic worlds. Set a safe spawn with `/worlds setspawn` before using `welcome_world`. Aragonite checks access and capacity before login completes.
