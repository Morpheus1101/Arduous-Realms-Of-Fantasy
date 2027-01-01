package com.arduous.fantasy;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.state.BlockState;

/** Matching soil and grass slabs keep their orientation and water state. */
final class FantasySoilSlab extends SlabBlock {
    private final String biome;
    private final boolean grass;
    FantasySoilSlab(String biome, boolean grass, Properties properties) {
        super(properties);
        this.biome = biome;
        this.grass = grass;
    }
    private Block block(String suffix) {
        return ArduousFantasy.CATALOG.get(biome + suffix).get();
    }
    private static boolean darkOrWet(ServerLevel level, BlockState state, BlockPos pos) {
        return state.getValue(WATERLOGGED) || level.getBlockState(pos.above()).getFluidState().isSource()
                || level.getMaxLocalRawBrightness(pos.above()) < 4;
    }
    @Override
    protected void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (grass) {
            if (darkOrWet(level, state, pos) || level.getBlockState(pos.above()).isSolidRender(level, pos.above())) {
                level.setBlockAndUpdate(pos, block("_dirt_slab").defaultBlockState()
                        .setValue(TYPE, state.getValue(TYPE)).setValue(WATERLOGGED, state.getValue(WATERLOGGED)));
            }
            return;
        }
        if (darkOrWet(level, state, pos) || level.getMaxLocalRawBrightness(pos.above()) < 9 || level.getBlockState(pos.above()).isSolidRender(level, pos.above())) return;
        // A matching patch of full grass or grass slabs can green this slab.
        Block grassBlock = block("_grass_block");
        Block grassSlab = block("_grass_slab");
        for (BlockPos near : BlockPos.betweenClosed(pos.offset(-1,-1,-1), pos.offset(1,1,1))) {
            BlockState source = level.getBlockState(near);
            if (source.is(grassBlock) || source.is(grassSlab) && !source.getValue(WATERLOGGED)) {
                level.setBlockAndUpdate(pos, grassSlab.defaultBlockState()
                        .setValue(TYPE, state.getValue(TYPE)).setValue(WATERLOGGED, false));
                return;
            }
        }
    }
}
