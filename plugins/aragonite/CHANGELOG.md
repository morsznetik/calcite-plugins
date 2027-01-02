# 0.5.0

- Require Calcite API 1.190. Preview named dimension pins with `/worlds target` and check saved terrain providers with `tools/generators.py`.
- Copy an unpinned snapshot to a fresh world with `/worlds copy`. A failed copy keeps its source for retry.
- Regenerate an empty managed world in place with `/worlds reset`. This replaces the existing snapshot. Back up first and review who has `worlds.destroy`.

# 0.4.0

- Require Calcite API 1.187. Route true first joins before placement and check access and capacity at final admission. Set an explicit safe spawn for the welcome world. Add flat recipes, fixed biomes, structure selection, partial template clones and spawn chunk retention.
- Add /mv shortcuts, travel prefixes, gameplay rule copying, permission exemptions, spawn reason filters and a Multiverse settings preview. Players must request file operations before confirming them.

- Add per-world policies, travel from specific source worlds, named anchors, checked spawn and coordinate travel, staff transfers, custom routes and XP fares.
- Support more noise presets, inherited server generation, operator templates and regeneration under a new name. Add snapshot, rollback, unregister and deletion with separate permission checks.
- Preserve 0.3 definitions. Review the new permission nodes, shared inventory risks, respawn fallback and destructive operations in README.md before enabling them.

# 0.3.0

- List private destinations in `restricted_worlds` to require explicit permission even without a provider.
- Check entry on join, world change and respawn. Unauthorized arrivals are disconnected using the new `player_admin` capability.
- Suggest accessible worlds by prefix and current status for tp, load and unload. Stop pending landing searches when their destination is closing.

# 0.2.0

- Replace the two broad permission nodes with six command nodes. Update existing rules before upgrading.
- Filter listings and enforce per-world entry permissions for tp, back and cancellable cross-world teleports.
- Add an explicit destination bypass and verify LuxPerms 0.2.2 user and group rules.

# 0.1.0

- Create named Overworld, Nether and End worlds with random or explicit seeds.
- Save and reopen definitions across restarts, track pending operations and refuse occupied unloads.
- Separate operator management from player travel with two permissions.
- Check landing blocks before travel and save a return point after a confirmed teleport.

This release targets Calcite API 1.170 on Linux. It provides no destructive world commands or custom terrain provider.
