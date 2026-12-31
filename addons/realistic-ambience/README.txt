ARDUOUS: REALMS OF FANTASY Minecraft 26.1.2
OPTIONAL REALISTIC AMBIENCE ADD-ON — Minecraft 26.1.2 NeoForge

This folder contains TWO Minecraft packs. Enable both for the full experience.

1. Arduous_Realistic_Ambience_MC26.1.2_DataPack.zip
   Singleplayer: add it through the Data Packs menu when creating a new world, or put it in the world's datapacks folder while closed and restart. Prefer a fresh beta world.
   Dedicated server: place in the new world's datapacks folder before first startup, and set the pack order in server.properties:
       initial-enabled-packs=vanilla,mod_data,file/Arduous_Realistic_Ambience_MC26.1.2_DataPack.zip
   Keep the optional pack AFTER mod_data so its biome sound overrides take priority. Use the exact filename, and retain any other required datapacks. For an existing world, explicitly enable the pack last and restart with a backup.

2. Arduous_Realistic_Ambience_MC26.1.2_ResourcePack.zip
   Put in resourcepacks/ on every client, enable it in Options > Resource Packs.
   The server can optionally distribute this resource pack via its standard resource-pack URL configuration. A resource pack is required because Minecraft datapacks alone cannot supply client-side OGG audio.

The mod JAR must be installed on the client and the server. No extra mod is required.
Keep the ambience datapack above any other datapack which replaces an entire Arduous biome definition.
The 26.1.2 datapack format is 101.1 and client resource pack format is 84.0. Relative to the 26.1.2 base mod, the add-on changes the minecraft:audio/ambient_sounds loop only. World generation, structures, recipes, biome selection, and blocks are otherwise unchanged; other biomes' data is untouched.

40 original biome-specific, looped, 14-second OGG soundscapes (one unique mix per biome) built from the successful original natural ambience generation and the base mod's existing forest, meadow, wetland, and mountain environmental beds. Natural and fantasy environment profiles are layered, level-matched, and crossfaded. One requested source generation was unavailable, so the forest/wetland/ridge profiles reuse the base environmental effects and are approximations rather than independent field recordings.

The profiles are catalogued in AMBIENCE_PROFILES.json. The audio files have been decoded and checked for duration, level, pack mappings and archive integrity. Direct subjective sound review and in-client playback are not verified in this environment.
