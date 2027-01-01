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
