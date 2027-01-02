# Multiverse-Core compatibility

Aragonite 0.5.0 is a functional alternative for basic multiworld servers on Calcite. It uses its own commands, permissions, templates and save format. A Bukkit server cannot replace its jar and keep the old configuration. Use the command reference in README.md.

Compared against the Multiverse-Core [commands](https://github.com/Multiverse/Multiverse-Core/tree/2c957dc00ed68131592f303ec45ff4743f5c18a9/src/main/java/org/mvplugins/multiverse/core/commands) and [world properties](https://github.com/Multiverse/Multiverse-Core/blob/2c957dc00ed68131592f303ec45ff4743f5c18a9/src/main/java/org/mvplugins/multiverse/core/world/WorldConfigNodes.java). Test target [03ea4ac2](https://github.com/ellipog/calcite/tree/03ea4ac2963d29870566ea5790abbb6a624041f4), API 1.190.

| Workflow | Current coverage | Remaining gap |
| --- | --- | --- |
| World administration | List, info, who, access check, metadata, aliases, descriptions, hiding, autoload, load, unload and unregister | Manages its own namespace. No adoption of arbitrary Bukkit folders or managed access to vanilla worlds. |
| Creation | Seeded noise presets, inherited generation, templates, flat layers, fixed biomes, structure selection, pin previews and saved provider checks | Named generator claims require startup configuration. No runtime provider switch. |
| Cloning and regeneration | Template listing, full and region-filtered copies, snapshot copy, rollback, regeneration under the same or a new ID, confirmed delete | Copies use the last snapshot and require unpinned generation. Opening a template does not discover its original settings. |
| Movement | Staff sends, evacuation, visiting a player, exact positions, spawn, anchors, coordinates and return | Supports /mv aliases and w:, a:, p:, e: forms with Aragonite arguments. No arbitrary selectors or full Bukkit grammar. Position safety is a block check, not a border or mob guarantee. |
| Entry | Destination permission, private defaults, source exclusions, final login admission, transfer capacity checks and XP fares | No Vault economy. External travel is free. Concurrent transfers can race. Paid teleports lack a request ID. |
| Join and death | First-join placement, final login checks, configurable respawn route and separate bed and anchor choices | The operator maintains safe welcome coordinates. Cold respawn terrain can still need a second move. |
| Gameplay | Native PvP, difficulty, spawning, weather, clock and border. Player mode, flight, hunger and healing policies. | General per-world gamerules, prevention of advancement awards, exact hunger behavior and border damage/warning settings remain unavailable. Creative inventory is shared. |
| Entities | Spawn reason and type exclusions, spawn chunk renewal and a local, type-specific purge | No category tick rates or bounded all-world purge. |
| Portals | Block use or redirect players to managed spawns | No formation rules, native scaling or entity-aware exit construction. Portal construction may already have occurred before player redirection. |
| Operations | Help, version, diagnostics and native Calcite plugin reload | Includes a settings-only migration preview. No remote debug uploads or Bukkit plugin API compatibility. Edit static config in TOML. |

Multiverse-Inventories, Multiverse-Portals and other separate add-ons are outside this comparison. The plugin does not isolate inventories, advancements or player data across worlds.
