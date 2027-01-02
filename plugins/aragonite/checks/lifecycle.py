"""Exercise the installed package in an isolated Calcite process with a disposable save."""

from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import time

root = Path(__file__).resolve().parents[1]
host = Path(os.environ["CALCITE"]).resolve()
fixtures = Path(os.environ["CALCITE_FIXTURES"]).resolve()


def exercise(server, log, steps):
    offset = 0
    for command, expected in steps:
        if command:
            server.stdin.write(command + "\n")
            server.stdin.flush()
        deadline = time.monotonic() + 40
        while time.monotonic() < deadline and server.poll() is None:
            output = log.read_text(errors="replace")
            match = output.find(expected, offset)
            if match >= 0:
                offset = match + len(expected)
                break
            time.sleep(0.1)
        else:
            raise RuntimeError(f"Expected {expected!r} after {command!r}\n{log.read_text()[-2000:]}")


def run(directory, steps, probe=None, ready=()):
    log = directory / "console.log"
    with log.open("w") as stream, subprocess.Popen(
        [host, "nogui"], cwd=directory, stdin=subprocess.PIPE, stdout=stream,
        stderr=subprocess.STDOUT, text=True,
    ) as server:
        try:
            exercise(server, log, [("", "Done (")])
            # Dynamic worlds can finish opening in either order after startup.
            for name in ready:
                exercise(server, log, [("", f"{name} is ready.")])
            exercise(server, log, steps)
            if probe:
                probe(server, log, exercise)
        finally:
            if server.poll() is None:
                server.stdin.write("stop\n")
                server.stdin.flush()
                try:
                    server.wait(timeout=45)
                except subprocess.TimeoutExpired:
                    server.terminate()
                    raise
    if server.returncode or "[Plugin Host/ERROR]" in log.read_text():
        raise RuntimeError(log.read_text()[-2000:])


with tempfile.TemporaryDirectory(prefix="aragonite-") as temp:
    directory = Path(temp)
    (directory / "cache").mkdir()
    (directory / "plugins").mkdir()
    (directory / "templates/example/region").mkdir(parents=True)
    for path in ["eula.txt", "cache/vanilla-26.4.1.data"]:
        shutil.copyfile(fixtures / path, directory / path)
    (directory / "server.properties").write_text(
        "server-ip=127.0.0.1\nserver-port=28741\nlevel-type=minecraft:flat\n"
    )
    (directory / "calcite.properties").write_text(
        "heartbeat=false\nworld-templates=templates\ntrusted-plugins=worlds\nrequire-trusted-plugins=true\n"
    )
    package = directory / "plugins/worlds.calcite"
    if previous := os.environ.get("ARAGONITE_030"):
        shutil.copyfile(previous, package)
        run(directory, [
            ("worlds create legacy overworld -345", "legacy is ready."),
            ("worlds create closed nether 26", "closed is ready."),
            ("worlds unload closed", "Saved and unloaded closed."),
        ])
        shutil.copyfile(root / "worlds.calcite", package)
        run(directory, [
            ("mvinfo legacy", "legacy  (overworld, seed -345)"),
            ("mvinfo closed", "closed  (nether, seed 26)"),
            ("", "autoload=false"),
            ("mvlist", "legacy (overworld) - ready"),
            ("", "closed (nether) - offline"),
        ], ready=["legacy"])
    else:
        shutil.copyfile(root / "worlds.calcite", package)
    run(directory, [
        ("mvtarget green alpine", '"worlds:green" = "alpine"'),
        ("mvcreate green amplified -51", "green is ready."),
        ("mvtarget green other", "Do not retarget existing terrain."),
        ("worlds modify green alias park", "Saved green alias"),
        ("worlds create park", "already exists"),
        ("worlds modify green pvp false", "Saved green pvp"),
        ("worlds modify green autoload true", "Saved green autoload"),
        ("mv modify green keepspawn true", "Set a spawn first."),
        ("mvmodify green hunger false", "Saved green hunger"),
        ("mv modify green voiddamage false", "Saved green voiddamage"),
        ("mvmodify green beds true", "Saved green beds"),
        ("mvmodify green anchors true", "Saved green anchors"),
        ("mvtemplates", "example "),
        ("mvclonearea example piece overworld 16 0 0 0", "Specify minimum"),
        ("mvclonearea example piece overworld -16 -16 16 16", "piece is ready."),
        ("mvinfo piece", "Template region bounds: -16 -16 to 16 16"),
        ("mvunload piece", "Completed unload for piece."),
        ("mv generate plaza flat 42 desert false 1*bedrock,4*sandstone", "plaza is ready."),
        ("mv regenerate plaza twin 19", "twin is ready."),
        ("mvinfo twin", "twin  (flat, seed 19)"),
        ("", "biome=desert structures=false layers=1*bedrock,4*sandstone"),
        ("mvcopyrules green twin twin", "Copied gameplay rules"),
        ("mvinfo twin", "hunger=false"),
        ("", "biome=desert structures=false"),
        ("", "beds=false anchors=false"),
        ("", "pvp=false"),
        ("mvunload twin", "Completed unload for twin."),
        ("mv generate ice overworld 27 snowy_plains true default", "ice is ready."),
        ("mvunload ice", "Completed unload for ice."),
        ("worlds snapshot green green", "Completed snapshot for green."),
        ("mvcopy green museum", "museum is ready."),
        ("mvinfo museum", "museum  (amplified, seed -51)"),
        ("mvreset plaza other", "Repeat the canonical world name"),
        ("mvreset plaza plaza", "Completed reset for plaza."),
        ("mvload plaza", "plaza is ready."),
    ])
    run(directory, [
        ("mv info plaza", "biome=desert structures=false layers=1*bedrock,4*sandstone"),
        ("worlds info green", "green park (amplified, seed -51)"),
        ("", "hunger=false"),
        ("", "beds=true anchors=true"),
        ("", "voiddamage=false"),
        ("", "pvp=false"),
        ("worlds delete green other", "Repeat the canonical world name"),
        ("worlds rollback green green", "Completed rollback for green."),
        ("worlds load green", "green is ready."),
        ("worlds delete green green", "Completed delete for green."),
        ("mvlist", "plaza (flat) - ready"),
    ], ready=["green", "plaza", "museum"])
    assert not (directory / "world/dimensions/worlds/green").exists()
    print("Lifecycle and restart checks passed.")

    if provider := os.environ.get("LUXPERMS"):
        from admission import check_logins, check_restart

        shutil.copyfile(provider, directory / "plugins/luxperms.calcite")
        (directory / "plugins/capabilities.toml").write_text('[plugins.luxperms]\ngrant = ["providers"]\n')
        (directory / "plugins/worlds/config.toml").write_text('welcome_world = "plaza"\n')
        (directory / "calcite.properties").write_text(
            "heartbeat=false\ntrusted-plugins=worlds,luxperms\nrequire-trusted-plugins=true\n"
        )
        (directory / "server.properties").write_text(
            "server-ip=127.0.0.1\nserver-port=28741\nlevel-type=minecraft:flat\n"
            "online-mode=false\nenforce-secure-profile=false\nnetwork-compression-threshold=-1\n"
            "view-distance=3\nsimulation-distance=3\n"
        )
        run(directory, [("mvmodify plaza limit 1", "Saved plaza limit")], check_logins, ready=["plaza"])
        run(directory, [("mvinfo plaza", "spawn=2.5 -59.0 2.5")], check_restart, ready=["plaza"])
        print("Login and LuxPerms checks passed.")
