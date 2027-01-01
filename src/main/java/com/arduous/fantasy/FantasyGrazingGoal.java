package com.arduous.fantasy;

import java.util.EnumSet;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.animal.sheep.Sheep;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.event.EventHooks;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;

/** Supplementary grass goal; vanilla grass/short-grass eating goals remain installed. */
final class FantasyGrazingGoal extends Goal {
    private final Sheep sheep;
    private int remaining;
    FantasyGrazingGoal(Sheep sheep) {
        this.sheep = sheep;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }
    static void onJoin(EntityJoinLevelEvent event) {
        if (!(event.getLevel() instanceof ServerLevel) || !(event.getEntity() instanceof Sheep sheep)) return;
        if (sheep.goalSelector.getAvailableGoals().stream().noneMatch(g -> g.getGoal() instanceof FantasyGrazingGoal))
            sheep.goalSelector.addGoal(5,new FantasyGrazingGoal(sheep));
    }
    @Override public boolean canUse() {
        return sheep.level().getBlockState(sheep.blockPosition().below()).getBlock() instanceof FantasyGrassBlock
            && sheep.getRandom().nextInt(reducedTickDelay(sheep.isBaby() ? 50 : 1000)) == 0;
    }
    @Override public void start() {
        remaining = 40;
        if (sheep.level() instanceof ServerLevel level) level.broadcastEntityEvent(sheep,(byte)10);
        sheep.getNavigation().stop();
    }
    @Override public boolean requiresUpdateEveryTick() { return true; }
    @Override public boolean canContinueToUse() { return remaining > 0; }
    @Override public void stop() { remaining = 0; }
    @Override public void tick() {
        if (--remaining == 4) graze(sheep);
    }
    static boolean graze(Sheep sheep) {
        if (!(sheep.level() instanceof ServerLevel level)) return false;
        BlockPos pos = sheep.blockPosition().below();
        BlockState state = level.getBlockState(pos);
        if (!(state.getBlock() instanceof FantasyGrassBlock grass)) return false;
        if (EventHooks.canEntityGrief(level,sheep)) {
            level.levelEvent(2001,pos,Block.getId(state));
            level.setBlockAndUpdate(pos,grass.grazedState());
        }
        sheep.ate();
        return true;
    }
}
