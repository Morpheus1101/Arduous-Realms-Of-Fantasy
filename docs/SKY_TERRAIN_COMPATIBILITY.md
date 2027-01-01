# Optional Sky terrain compatibility

Arduous provides 35 native grass slabs, 35 soil slabs and 40 biome stone slabs
regardless of installed mods. Their registry IDs, texture palettes and crafting
recipes are owned by Arduous so uninstalling a Sky integration does not remove
Arduous slabs from a saved world.

Sky's Grass Slabs API v1 receives the 35 matching full grass/soil forms and
all valid slab orientation/water states, including full-grass support conversion.
Grass Slabs alone still owns its own vanilla smoothing algorithm.

Sky's Terrain Smoother API v1 receives 110 explicit full-material-to-bottom-slab
mappings, including the matching dirt support for grass. This gives Arduous
palette-preserving slab smoothing; in finer smoothing modes the Smoother falls
back to the registered slab (no new quarter-step/corner shapes are provided).
The Smoother retains its own player settings and controls the smoothing pass.
Its required Sky's Building Pieces dependency must match Minecraft.
No dependency is mandatory for Arduous. Unsupported APIs are logged and skipped.
Use only matching NeoForge builds, and verify new chunks with all mods enabled.
