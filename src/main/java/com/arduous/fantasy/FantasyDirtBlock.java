package com.arduous.fantasy;

import net.minecraft.core.Direction;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.common.ItemAbilities;
import net.neoforged.neoforge.common.ItemAbility;

/** A soil family accepts native and modded hoe abilities without losing its palette. */
class FantasyDirtBlock extends Block {
    private final String farmlandId;
    private final String pathId;

    FantasyDirtBlock(String soilId, Properties properties) {
        super(properties);
        this.farmlandId = soilId.substring(0, soilId.length() - "_dirt".length()) + "_farmland";
        this.pathId = soilId.substring(0, soilId.length() - "_dirt".length()) + "_dirt_path";
    }

    @Override
    public BlockState getToolModifiedState(BlockState state, UseOnContext context, ItemAbility ability, boolean simulate) {
        if ((ability == ItemAbilities.HOE_TILL || ability == ItemAbilities.SHOVEL_FLATTEN) && context.getItemInHand().canPerformAction(ability)
                && context.getClickedFace() != Direction.DOWN
                && context.getLevel().getBlockState(context.getClickedPos().above()).isAir()) {
            return ArduousFantasy.CATALOG.get(ability == ItemAbilities.HOE_TILL ? farmlandId : pathId).get().defaultBlockState();
        }
        return super.getToolModifiedState(state, context, ability, simulate);
    }
}
