package com.arduous.fantasy;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.PathBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.gameevent.GameEvent;

/** Native path shape, with matching soil on covering, placement and drops. */
final class FantasyPathBlock extends PathBlock {
    private final String soilId;
    FantasyPathBlock(String soilId, Properties properties) {
        super(ArduousFantasy.CATALOG.get(soilId).get(), properties);
        this.soilId = soilId;
    }

    private BlockState soil() {
        return ArduousFantasy.CATALOG.get(soilId).get().defaultBlockState();
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().canSurvive(context.getLevel(), context.getClickedPos())
            ? defaultBlockState() : pushEntitiesUp(defaultBlockState(), soil(), context.getLevel(), context.getClickedPos());
    }

    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (!state.canSurvive(level,pos)) {
            BlockState next = pushEntitiesUp(state, soil(), level, pos);
            level.setBlockAndUpdate(pos,next);
            level.gameEvent(GameEvent.BLOCK_CHANGE, pos, GameEvent.Context.of(next));
        }
    }
}
