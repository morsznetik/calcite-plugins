Use Beta 1.7.3 world generation in both the Overworld and the Nether while keeping modern gameplay. The End keeps its existing generator.

## Overworld

The Overworld generates from Y 0 through 127 with Beta terrain, caves, beaches, trees, ores, springs and dungeons. Modern Overworld structures are disabled.

## Nether

The Nether has a bedrock floor and roof, netherrack caverns, lava seas, soul sand, gravel, glowstone, mushrooms and fire. It uses Nether Wastes throughout, without fortresses, bastions or modern Nether biomes.

## Seeds and exploration

Try seed `0` for the forested hills in the gallery or seed `5` for the Nether cutaway. Each seed determines terrain in both dimensions.

The plugin uses a fixed order when placing features across chunk boundaries. Trees, ores and other details can differ from an old save where players explored chunks in a different order.

## Starting a world

1. Back up your server and choose a fresh world. Existing chunks keep their terrain and biomes.
2. Install the plugin as the only terrain provider for both dimensions. If strict plugin trust is enabled, trust `beta173` and grant the `providers` capability.
3. Set your numeric world seed before starting the server. Keep the same population layout when upgrading.

Players can join with an unmodified Java Edition client. The plugin runs natively on the server and needs no Minecraft client JAR.
