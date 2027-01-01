# Aragonite

Run a resource world, an extra Nether or a separate End alongside your usual dimensions. Operators create, load and unload worlds. Use Calcite permissions to control entry and filter command suggestions. List private destinations in `restricted_worlds` to require an explicit grant even when a permissions provider is missing. Players can list destinations, travel to a checked landing spot and return to their previous location.

Use `/worlds create quarry overworld 12345`, wait for `/worlds list` to show ready, then use `/worlds tp quarry` and `/worlds back`. An unload saves the world and turns off automatic opening. Load it to resume. No delete or reset command is included.

Requires Calcite API 1.170 with dynamic worlds and Anvil storage. Players share inventories. This plugin does not isolate gameplay or provide custom generators.
