package com.arduous.fantasy;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.FarmlandBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.gameevent.GameEvent;
import net.neoforged.neoforge.common.CommonHooks;
import net.neoforged.neoforge.common.FarmlandWaterManager;

/** Native farmland, with all dirt-reversion paths preserving the original biome soil. */
final class FantasyFarmlandBlock extends FarmlandBlock {
    private final String soilId;
    FantasyFarmlandBlock(String soilId, Properties properties) {
        super(properties);
        this.soilId = soilId;
    }

    private BlockState dirt() {
        return ArduousFantasy.CATALOG.get(soilId).get().defaultBlockState();
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().canSurvive(context.getLevel(), context.getClickedPos())
                ? defaultBlockState() : dirt();
    }

    private void revert(Entity source, BlockState state, Level level, BlockPos pos) {
        BlockState next = pushEntitiesUp(state, dirt(), level, pos);
        level.setBlockAndUpdate(pos, next);
        level.gameEvent(GameEvent.BLOCK_CHANGE, pos, GameEvent.Context.of(source, next));
    }

    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (!state.canSurvive(level, pos)) revert(null, state, level, pos);
    }

    @Override
    protected void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        int moisture = state.getValue(MOISTURE);
        boolean hydrated = level.isRainingAt(pos.above()) || FarmlandWaterManager.hasBlockWaterTicket(level, pos);
        if (!hydrated) {
            for (BlockPos fluid : BlockPos.betweenClosed(pos.offset(-4, 0, -4), pos.offset(4, 1, 4))) {
                if (state.canBeHydrated(level, pos, level.getFluidState(fluid), fluid)) {
                    hydrated = true;
                    break;
                }
            }
        }
        if (hydrated) {
            if (moisture < MAX_MOISTURE) level.setBlock(pos, state.setValue(MOISTURE, MAX_MOISTURE), 2);
        } else if (moisture > 0) {
            level.setBlock(pos, state.setValue(MOISTURE, moisture - 1), 2);
        } else if (!level.getBlockState(pos.above()).is(BlockTags.MAINTAINS_FARMLAND)) {
            revert(null, state, level, pos);
        }
    }

    @Override
    public void fallOn(Level level, BlockState state, BlockPos pos, Entity entity, double fallDistance) {
        if (level instanceof ServerLevel serverLevel && CommonHooks.onFarmlandTrample(serverLevel, pos, dirt(), fallDistance, entity)) {
            revert(entity, state, level, pos);
        }
        // Block's ordinary landing damage, without calling the parent's vanilla-dirt trample path again.
        entity.causeFallDamage(fallDistance, 1.0F, entity.damageSources().fall());
    }
}
