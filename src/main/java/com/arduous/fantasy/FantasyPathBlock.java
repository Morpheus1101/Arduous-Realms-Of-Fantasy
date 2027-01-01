package com.arduous.fantasy;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.DirtPathBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.item.context.UseOnContext;
import net.neoforged.neoforge.common.ItemAbilities;
import net.neoforged.neoforge.common.ItemAbility;

/** Native path shape, with matching soil on covering, placement and drops. */
final class FantasyPathBlock extends DirtPathBlock {
    private final String soilId;
    FantasyPathBlock(String soilId, Properties properties) {
        super(properties);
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

    @Override
    public BlockState getToolModifiedState(BlockState state, UseOnContext context, ItemAbility ability, boolean simulate) {
        if (ability == ItemAbilities.HOE_TILL && context.getItemInHand().canPerformAction(ability)
                && context.getClickedFace() != Direction.DOWN && context.getLevel().isEmptyBlock(context.getClickedPos().above())) {
            return ArduousFantasy.CATALOG.get(soilId.substring(0, soilId.length()-"_dirt".length())+"_farmland").get().defaultBlockState();
        }
        return super.getToolModifiedState(state, context, ability, simulate);
    }
}
