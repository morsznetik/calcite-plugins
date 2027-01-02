# Release checks

Use a fresh disposable server directory, a locally accepted EULA and the matching vanilla cache. Bind only to loopback. Keep authentication enabled for ordinary clients. The local protocol fixture used an isolated offline server on 127.0.0.1 and never connected to a public game server.

## 0.5.0

Run the lifecycle suite below against Calcite 03ea4ac2 (API 1.190). Linux x64 native and a WASM-only repack passed with LuxPerms 0.2.2 and the 0.3.0 upgrade fixture. Linux ARM64 under QEMU and Windows x64 under Wine loaded and reported ABI 1.190. Windows ARM64 and both macOS libraries received file-format inspection only.

On an isolated server, two test plugins used `@generator` with mask 45 for both `worlds:one` and `worlds:two`. The low generator filled stone to Y 32 and high to Y 64, adding 16 for seed 43. Opposite pins selected low for one (42) and high for two (43). A client landed at Y 32 and 80. The flat control stayed at Y -59. After removing the test overrides and restarting, fresh chunks at X/Z 1600 had the same respective heights. The saved history checker accepted both providers and rejected a reversed expectation.

An occupied reset was refused. After evacuation and reset, the diamond block at 4 -59 4 was absent from the new terrain and present in the snapshot copy. After rollback and restart both worlds retained it. Calcite refused to copy a pinned snapshot. The pending copy blocked reset until the failed definition was removed.

Beta173 0.11.4 kept its vanilla claims while a named noise world and flat control remained separate across restart. A separate experimental named-target Beta build produced repeatable landings at Y 68 and 115 in the Overworld and Nether targets with seed 42. The control stayed at -59. This test does not validate the marketplace 0.12.0 package or terrain fidelity.

## 0.4.0

From this directory, build the package, then run the test below. Supply a fixture directory containing an already accepted `eula.txt` and the matching `cache/vanilla-26.4.1.data`. It copies only those files and the local package. Port 28741 on loopback must be free. It removes its temporary save on exit.

```sh
CALCITE=/absolute/path/to/calcite CALCITE_FIXTURES=/path/to/fixture agent-python checks/lifecycle.py
```

Set `ARAGONITE_030` to an existing 0.3.0 package to also exercise an upgrade with one enabled and one disabled definition. The suite checks template discovery, clonearea bounds and opening from an empty template, flat recipe persistence and regeneration, fixed biome creation, gameplay rule copying, alias conflicts, snapshot, restart, rollback and deletion in the disposable save.

Set `LUXPERMS` to a local LuxPerms 0.2.2 package to include the login tests. The disposable fixture grants LuxPerms the providers capability and enables offline login without compression only on loopback. The protocol 779 probe sets a welcome spawn, holds one connection in configuration while another takes the final slot, then checks refusal before a play position arrives. After restarting with a revoked grant it checks refusal on the first connection and retries after restoring access.

On Calcite c0a426f9 (API 1.187), the native Linux x64 package and a WASM-only repack both passed lifecycle, upgrade, restart and LuxPerms login tests. Manual client checks also covered an existing player returning to the Overworld, a new player without access falling back to vanilla placement, and a saved player with a limit exemption reconnecting to a full private lobby. One LuxPerms permission call exceeded its tick budget during plugin reload. Recheck permissions after a reload and inspect the server log for provider warnings.

### API 1.186 checks

On Calcite 5739b36b (API 1.186), the lifecycle suite passed with native Linux x64 and a WASM-only repack. The upgrade test passed on Linux x64. With LuxPerms 0.2.2, a loopback client reached a desert flat world at Y -59 using w:, a:, p: and e: travel. A missing position grant denied exact travel. A 42 XP fee refused the trip until the fee exemption was granted. A mode exemption restored survival after policy refresh. Command-spawned cows were blocked and then allowed. An occupied world refused to unload. Two empty worlds unloaded and reopened in a batch. A player's snapshot request required a matching confirmation for that world.

For the API 1.187 package, the Linux ARM64 and Windows x64 libraries initialized and reported ABI 1.187 under QEMU and Wine respectively. Other cross targets received file-format inspection only. No native Windows or macOS server or cross-platform speed comparison was run. Coverage excludes exact structure placement, copying nonempty region contents, real bed and anchor deaths and saturation of terrain tickets.

### API 1.181 checks

Additional local testing on Linux x64 used Calx 0.1.0-nightly.202612312234 and Calcite 9c1a4ccd, API 1.181. The following checks span the development builds and packaged candidate.

- Upgrade from 0.3.0 with one enabled and one disabled definition. Confirm the original signed seeds and startup states. Reload with `plugin reload worlds`.
- Check a flat Overworld mirror by travelling to Y -60. Open large biomes, caves and floating islands. Copy an offline template both by explicit settings and by base generation. Forget an offline copy. Regenerate under a different name.
- Use two clients to verify a one-player limit, and check denial of staff commands as a non-operator. Confirm a hidden destination disappears from list and that exclusion from the current world prevents travel through an alias.
- Set a spawn and an anchor. Use a staff send, player travel, return and exact coordinates. Compare survival, adventure and creative on entry and exit, including flight flags. Check a seven-point fee with zero points, then with seven and verify back.
- Set PvP, difficulty, spawning, clock, border and weather. Disable weather and request thunder. Verify info on a later tick. Block a skeleton summon, allow it again, and purge a pig within a small radius.
- Confirm a cold respawn route by requesting respawn after death. Observe vanilla placement followed by the configured landing. Place an End portal under a player to check a configured route and check that disabling portal use keeps the player in place.
- With a separate provider test build, create named Overworld and Nether targets with seed 42. Visit both and place a marker block in the Overworld. Restart and confirm the provider still loads, both are accessible and the marker remains.
- Install dual-architecture packages under strict mode. Verify the welcome route, reconnect, staff send to an anchor, respawn route, refused occupied snapshot, plugin reload, portal route and provider marker. The ARM64 libraries passed ELF inspection, QEMU loading, runtime initialization and the ABI call.
- On the final package, check meeting another player, refusal when a group exceeds capacity and evacuation of two players to an anchor. Verify occupancy changes from 2 to 0 before unloading. Reopen, check the marker and visit both provider worlds. With natural regeneration disabled, verify autoheal restores 14 health to 20, then disable it and verify health stays at 14 after another six points of damage. Confirm food returns to 20 during a hunger test.

- On the final Linux x64 package, run LuxPerms 0.2.2 in strict mode with the providers grant. Add vault to `restricted_worlds`. A non-operator could see only hub until the builders group granted `worlds.access.vault`. Granting `worlds.manage` and `worlds.send` allowed changing PvP and requesting travel without granting snapshot or delete. A direct denial overrode group access for list, tp, back and send. Revoking manage blocked modify. The denial survived Aragonite reload and server restart. Removing the direct denial restored group visibility. Restarting without LuxPerms hid vault and denied entry again.

Native ARM gameplay, high concurrency, hot process handoff, hunger and healing behavior under sustained gameplay, every preset's terrain fidelity and failure injection during file operations remain unverified.

## Operator checks

Run the following on the console. Check each reply and wait for the requested state before the next group.

```text
worlds list
worlds create quarry overworld -123
worlds create ember nether 1
worlds create island end 0
worlds create random
worlds list
```

Each world should reach ready. Submit two load requests together after unloading a world. Only one should queue. Try a duplicate create, `worlds create Bad`, `worlds create what flat` and `worlds load missing`. None should change the definitions.

## Player and persistence checks

1. As a non-operator, try `/worlds create forbidden` and confirm no world appears. Check `/worlds list` and `/worlds back` before a first trip.
2. Stand on a dry full block and use `/worlds tp quarry`. Check the destination dimension, footing and headroom. Run `worlds unload quarry` from the console while inside. It must refuse. Place a marker away from the landing.
3. Obstruct the departure block in the disposable original dimension. Back should refuse. Clear the obstruction and retry. Confirm arrival at the original block. Visit ember and island and return after each. Send another trip while searching and check that it is refused.
4. Save and unload quarry. Try returning to it while offline. Load it and verify the marker. Reload with `plugin reload worlds` and recheck list and travel. Leave at least one world offline and one enabled. Stop normally and restart with the same save. Verify both states, the marker and the saved return point.
5. To exercise a settings mismatch on disposable data only, stop the test server, create a fresh unused folder under `world/dimensions/worlds/` and copy in only the metadata file `calcite-world.dat` from a test world with a different seed. Request that name with the wrong seed. Check for an open failure, then retry load. Unload the unavailable definition to disable startup retries. Never change real world metadata.

## Coverage for 0.1.0

Tested on Linux x64, Calcite 56cf12c9, protocol 779, using console commands and a local protocol client. All three presets supported round trips. Blocked return, missing target, occupied unload, invalid inputs, overlapping requests, mismatched metadata, saved unload, marker persistence, cold startup and plugin reload were exercised during development. The final two-platform archive was installed in strict mode and checked for startup state, marker and return persistence, reload, occupied refusal, travel, creation and saved unload.

Both ELF headers and archive contents were inspected. The ARM64 library loaded under QEMU. Native ARM64 gameplay, hot process handoff, production concurrency, crash recovery, disk failures and third-party generators remain unverified.

## Permissions in 0.2.0

Tested with the approved LuxPerms 0.2.2 WASM archive (SHA-256 `1c0f2cd05f1f652b25d4ce3db7b3ae1dc874c0d1c04fce2df7fb8fa898f72afe`) on Linux x64 with strict mode and Wasmtime 48.0.11. The server and player were local. The ARM64 library passed an emulated load check only.

1. As a non-operator, try create, load and unload separately. Grant each command using `lp user WorldTester permission set worlds.create true` and the corresponding load and unload nodes. Verify that a create grant alone leaves unload unavailable.
2. Follow the group example in the README. Check the list before and after the membership change. Verify the default denial and higher-weight member grant. Deny a world directly and confirm it disappears. Deny list, back and teleport individually and check the remaining commands.
3. Travel to ember, return, then deny ember and wait a tick. Both tp and back should refuse. Use `execute in worlds:ember run teleport WorldTester 72.5 89 2.5` only with the checked test landing for seed 1. Confirm the player stays outside. Grant `worlds.bypass`, wait a tick and repeat. Check that the player enters and still needs command permissions.
4. Restart and confirm inherited rules and individual decisions persist. Reload Aragonite and verify tp and back still respect denial. Same-tick permission changes can retain the old answer. Actual portal use, respawn, reconnect into a restricted world and third-party teleport plugins were not tested.

## 0.3.0 release checks

The following checks used two independent protocol 779 clients on Linux x64 and the same LuxPerms build as 0.2.0. All routing experiments used disposable saves. The temporary test plugin and server data are excluded from both downloads.

- Configure `restricted_worlds = ["quarry"]`. Grant only Walker access to quarry. Compare actual completion responses for Walker and Scout after `/worlds tp ` and a partial name. Only Walker should see quarry. Test load and unload with their permissions. A mismatched offline world should appear for load and be absent for tp.
- Send both clients to island together. While occupied, request unload and verify refusal. Return both clients and compare their separate departure positions. Repeat with a permission revoked for only one return destination. In a separate race against terrain preparation, the busy save was refused and both teleports completed. A subsequent unload succeeded after everyone left. One earlier return refused an unsafe block. The final package round trip used two known clear departure blocks.
- Place an End portal block at the player's feet on a disposable save. An ordinary portal from the managed End reached the vanilla End. For the restricted route, an early test handler redirected portal teleports to the loaded quarry landing. A player without access remained in the Overworld. A granted player reached quarry.
- An early test handler also set the respawn world and position to quarry. After death and a client respawn request, a granted player stayed there. Revoking the grant and respawning again in the same dimension caused a disconnect. Reconnecting without access disconnected the player again. Restoring the grant allowed login. The client received position data before disconnection.
- Change the restriction array to a string and reload. The server rejected the malformed configuration and retained the running plugin. Restore the array and reload. Stop normally and remove LuxPerms from the test installation. The previously granted player lost quarry completion and entry. A fresh installation without config generated an empty array.
- The final dual-architecture archive loaded in strict mode with and without LuxPerms. The portal and respawn fixture was removed before final installation checks. ARM64 passed ELF inspection and an emulated library load. Native ARM64 gameplay, large player counts and hot process handoff remain unverified.

## Linux ARM64 gameplay under local QEMU

Ran the ARM64 Calcite nightly 2027-01-01 (9c1a4cc, Minecraft 26.4.1) with qemu-aarch64 on the Linux x64 host, strict mode, a fresh loopback save and no permissions provider. The process mapped linux-arm64.so from the same 0.3.0 archive used in x64 testing. The protocol client ran on x64.

- Created an End, Overworld and Nether. Saved and unloaded the Nether. After a cold restart only the two enabled definitions reopened.
- At the default 10 ms budget the first create call and two list calls exceeded the CPU budget. Create succeeded on retry. Startup also logged discarded task work before automatic reopening succeeded.
- Raised only the disposable server's Aragonite tick budget to 100 ms. Confirmed list and tab filtering, denial of the private quarry, refusal to unload the occupied End, and an End round trip. One teleport result callback hit the server tick deadline before the return succeeded.
- At 5 ticks per second, an Enderman killed the first player before return. The dead player's move was refused with stale_handle. Repeated on peaceful with a new player after unloading and reopening the End. The player reached (2.5, 63, 2.5) and returned to the original (-27.5, 82, 8.5).

These settings are for emulation only. Native ARM64 timing and LuxPerms on ARM64 remain unverified.
