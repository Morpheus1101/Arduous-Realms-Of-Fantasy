package com.arduous.fantasy;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.BonemealableBlock;
import net.minecraft.world.level.block.BonemealSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;

/** Palette-specific grass spreads only onto its matching soil, never vanilla dirt. */
final class FantasyGrassBlock extends Block implements BonemealableBlock {
    private final String soilId;

    FantasyGrassBlock(String soilId, Properties properties) {
        super(properties);
        this.soilId = soilId;
    }

    private static boolean covered(ServerLevel level, BlockPos pos) {
        BlockPos above = pos.above();
        BlockState cover = level.getBlockState(above);
        return cover.isSolidRender() || cover.getFluidState().isSource();
    }

    @Override
    protected void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        Block soil = ArduousFantasy.CATALOG.get(soilId).get();
        if (covered(level, pos)) {
            level.setBlockAndUpdate(pos, soil.defaultBlockState());
            return;
        }
        if (level.getMaxLocalRawBrightness(pos.above()) < 9) return;
        for (int i = 0; i < 4; i++) {
            BlockPos target = pos.offset(random.nextInt(3)-1, random.nextInt(5)-3, random.nextInt(3)-1);
            if (level.getBlockState(target).is(soil) && !covered(level, target)) {
                level.setBlockAndUpdate(target, defaultBlockState());
            }
        }
    }
    @Override
    public boolean isValidBonemealTarget(LevelReader level, BlockPos pos, BlockState state, BonemealSource source) {
        return level.isEmptyBlock(pos.above());
    }

    @Override
    public boolean isBonemealSuccess(Level level, RandomSource random, BlockPos pos, BlockState state, BonemealSource source) {
        return true;
    }

    @Override
    public void performBonemeal(ServerLevel level, RandomSource random, BlockPos pos, BlockState state, BonemealSource source) {
        String biome = soilId.substring(0, soilId.length() - "_dirt".length());
        String[] plants = {"_bloom", "_frond", "_sporepod", "_spiral"};
        // Fertilise only the matching grass: do not replace other biomes, crops or existing plants.
        for (int i = 0; i < 17; i++) {
            BlockPos ground = i == 0 ? pos : pos.offset(random.nextInt(7)-3, 0, random.nextInt(7)-3);
            BlockPos target = ground.above();
            if (!level.getBlockState(ground).is(this) || !level.isEmptyBlock(target)) continue;
            BlockState plant = ArduousFantasy.CATALOG.get(biome + plants[random.nextInt(plants.length)]).get().defaultBlockState();
            if (plant.canSurvive(level, target)) level.setBlockAndUpdate(target, plant);
        }
    }

    BlockState grazedState() {
        return ArduousFantasy.CATALOG.get(soilId).get().defaultBlockState();
    }

}
