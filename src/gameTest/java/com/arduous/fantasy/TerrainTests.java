package com.arduous.fantasy;

import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;

/** Native registry, tag and covered-grass decay tests for all terrestrial biomes. */
final class TerrainTests {
    private static void check(GameTestHelper helper, boolean ok, String message) {
        helper.assertTrue(ok, net.minecraft.network.chat.Component.literal(message));
    }
    static void run(GameTestHelper helper) {
        var level = helper.getLevel();
        BlockPos pos = helper.absolutePos(new BlockPos(1, 2, 1));
        var previous = level.getBlockState(pos);
        var previousAbove = level.getBlockState(pos.above());
        try {
            for (String biome : TerrainCatalog.ALL_BIOMES) {
                Block slab = ArduousFantasy.CATALOG.get(biome + "_stone_slab").get();
                check(helper, slab instanceof net.minecraft.world.level.block.SlabBlock, "Missing stone slab " + biome);
                check(helper, slab.defaultBlockState().is(BlockTags.MINEABLE_WITH_PICKAXE), "Missing stone slab mining tag " + biome);
            }
            for (String biome : TerrainCatalog.BIOMES) {
                Block grassSlab = ArduousFantasy.CATALOG.get(biome + "_grass_slab").get();
                Block dirtSlab = ArduousFantasy.CATALOG.get(biome + "_dirt_slab").get();
                check(helper, grassSlab instanceof FantasySoilSlab && dirtSlab instanceof FantasySoilSlab, "Missing matching slabs " + biome);
                level.setBlockAndUpdate(pos, grassSlab.defaultBlockState().setValue(net.minecraft.world.level.block.SlabBlock.TYPE, net.minecraft.world.level.block.state.properties.SlabType.TOP));
                level.setBlockAndUpdate(pos.above(), Blocks.STONE.defaultBlockState());
                ((FantasySoilSlab) grassSlab).randomTick(level.getBlockState(pos), level, pos, RandomSource.create(42));
                check(helper, level.getBlockState(pos).is(dirtSlab) && level.getBlockState(pos).getValue(net.minecraft.world.level.block.SlabBlock.TYPE) == net.minecraft.world.level.block.state.properties.SlabType.TOP, "Grass slab decay lost orientation " + biome);

                Block grass = ArduousFantasy.CATALOG.get(biome + "_grass_block").get();
                Block dirt = ArduousFantasy.CATALOG.get(biome + "_dirt").get();
                Block stone = ArduousFantasy.CATALOG.get(biome + "_stone").get();
                check(helper, grass instanceof FantasyGrassBlock && grass != dirt, "Wrong grass block " + biome);
                check(helper, grass.defaultBlockState().is(BlockTags.DIRT) && dirt.defaultBlockState().is(BlockTags.DIRT), "Missing dirt block tags " + biome);
                check(helper, grass.asItem().getDefaultInstance().is(ItemTags.DIRT) && dirt.asItem().getDefaultInstance().is(ItemTags.DIRT), "Missing dirt item tags " + biome);
                check(helper, grass.defaultBlockState().is(BlockTags.MINEABLE_WITH_SHOVEL) && dirt.defaultBlockState().is(BlockTags.MINEABLE_WITH_SHOVEL), "Missing shovel tags " + biome);
                check(helper, stone.defaultBlockState().is(BlockTags.STONE_ORE_REPLACEABLES), "Missing ore host tag " + biome);
                level.setBlockAndUpdate(pos, grass.defaultBlockState());
                level.setBlockAndUpdate(pos.above(), Blocks.STONE.defaultBlockState());
                ((FantasyGrassBlock) grass).randomTick(grass.defaultBlockState(), level, pos, RandomSource.create(42));
                check(helper, level.getBlockState(pos).is(dirt), "Covered grass did not become matching dirt " + biome);
            }
        } finally {
            level.setBlockAndUpdate(pos, previous);
            level.setBlockAndUpdate(pos.above(), previousAbove);
        }
    }
}
