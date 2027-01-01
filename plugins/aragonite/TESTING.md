# Release checks

Use a fresh disposable server directory, a locally accepted EULA and the matching vanilla cache. Bind only to loopback. Keep authentication enabled for ordinary clients. The local protocol fixture used an isolated offline server on 127.0.0.1 and never connected to a public game server.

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
