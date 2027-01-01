# Optional Minecraft Mineralogy / OreSpawn integration

Arduous owns its biome surfaces: 35 terrestrial grass/soil pairs, shallow biome stone,
mountain exposures and ocean stone. The shallow material overlay is constrained by
Minecraft’s above-preliminary-surface condition and does not replace the native deep
stone/deepslate fallback or the native ore-vein rules. As a result, the underlying
vanilla stone remains available to geology/ore mods that replace vanilla stone.
Vanilla ore features may replace the custom stone through the vanilla
`minecraft:stone_ore_replaceables` block tag.

When using Minecraft Mineralogy with its matching OreSpawn version, keep terrain
strata replacement restricted to vanilla stone and deepslate (and other explicitly intended
vanilla deep hosts, if supported). Do not include Arduous stone, grass or dirt
as Mineralogy terrain-replacement hosts. In particular, if modifying an OreSpawn
world-generation configuration, avoid a broad ore-replaceable tag as a
**terrain-strata** replacement host: that tag includes Arduous stone for
ordinary ore feature compatibility. The optional tags
`#arduousfantasy:surface_terrain` and `#arduousfantasy:biome_stone` identify
Arduous surface materials for pack authors. No mandatory dependency or runtime
configuration rewrite is introduced. Mineralogy and OreSpawn must themselves
have compatible builds for the Minecraft version in use; the integration is
not a substitute for those mods' version support.

Create a fresh world or visit new chunks after upgrading; existing generated
stone-only surfaces are not automatically rewritten. Back up existing worlds.
Test both an Arduous-only world and a world with the intended Mineralogy/OreSpawn
pair, checking the terrain layers and generated underground deposits before
publishing a modpack. Compatibility with a specific pair must be verified in
a real generated world; standalone Arduous tests do not certify third-party
runtime behaviour.

Mineralogy provider details: `terrain_dimensions.minecraft:overworld.host_blocks` and optional `host_tags` determine strata hosts. See the installed OreSpawn guide and the original [Mineralogy provider documentation](https://github.com/MinecraftModDevelopmentMods/MinecraftMineralogy/blob/master-26.3-neo/docs/PROVIDER.md).
