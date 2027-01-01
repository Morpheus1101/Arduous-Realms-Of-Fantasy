# Boat and plank compatibility: Minecraft 26.1.2

## Content
- 30 ordinary boats and 30 boats with chests; one stack per item, native dispenser behavior and vanilla-style boat mechanics.
- Five **matching** fantasy planks create their corresponding boat. One matching boat plus one chest creates its chest boat.
- Every generic vanilla plank recipe accepts every fantasy plank via existing Minecraft tags. Fantasy slabs also satisfy the wooden slab tag where required.
- Carved wood still uses four matching planks and yields four blocks: use two planks on the top-left and two on the bottom-right of a 3×2 grid. The previous 2×2 shape conflicted with crafting tables.
- Six fantasy planks plus a stick create three functional oak signs. This is a vanilla-colour fallback; new custom sign blocks and hanging signs are not introduced. Bamboo-only rafts/mosaic and vanilla material-coloured products remain specific to their native wood types.
- Native matching fantasy boat/chest boat drops, creative inventory, original matching textures, recipe book unlocks, and JEI/REI's ordinary crafting recipe indexing.

## Data-level audit
Loaded 1515 native Minecraft recipes, identified 40 generic plank crafting recipes and checked 1590 shaped/shapeless grids (30 wood families plus matching wood-product, boat, chest boat, carved wood and sign grids). No missing or competing crafting outputs in this audit.

Recipes accepting generic planks:
- barrel
- beehive
- black_bed
- blue_bed
- bookshelf
- bowl
- brown_bed
- cartography_table
- chest
- chiseled_bookshelf
- crafting_table
- cyan_bed
- fletching_table
- gray_bed
- green_bed
- grindstone
- jukebox
- light_blue_bed
- light_gray_bed
- lime_bed
- loom
- magenta_bed
- note_block
- orange_bed
- pink_bed
- piston
- purple_bed
- red_bed
- shield
- smithing_table
- stick
- tripwire_hook
- white_bed
- wooden_axe
- wooden_hoe
- wooden_pickaxe
- wooden_shovel
- wooden_spear
- wooden_sword
- yellow_bed

## Regression instructions
Run the checked-in Python checks, then native GameTests using the project Gradle wrapper with -PgameTests=true runGameTestServer. The live test enumerates Minecraft recipes from the actual server recipe manager rather than a fixed list, checks all 30 fantasy planks and corresponding slabs, and exercises the custom recipe outputs and boat entities. Use tools/audit_native_planks.py with the patched Minecraft development JAR and, for pre-26 releases, its separate client-extra resource JAR to repeat the static audit. Manual client placement, rendering, paddling, chest opening and multiplayer travel still require in-game testing.
