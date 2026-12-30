package com.arduous.fantasy;

import com.mojang.serialization.MapCodec;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.levelgen.feature.treedecorators.TreeDecorator;
import net.minecraft.world.level.levelgen.feature.treedecorators.TreeDecoratorType;

/** Runs once after the vanilla trunk and foliage placers, not on random ticks. */
final class CanopySupportDecorator extends TreeDecorator {
    static final MapCodec<CanopySupportDecorator> CODEC = BlockState.CODEC.fieldOf("log")
            .xmap(CanopySupportDecorator::new, decorator -> decorator.log);
    private final BlockState log;

    CanopySupportDecorator(BlockState log) {
        this.log = log;
    }

    @Override
    protected TreeDecoratorType<?> type() {
        return ArduousFantasy.CANOPY_SUPPORT.get();
    }

    private static CanopySupport.Cell cell(BlockPos pos) {
        return new CanopySupport.Cell(pos.getX(), pos.getY(), pos.getZ());
    }

    private static BlockPos pos(CanopySupport.Cell cell) {
        return new BlockPos(cell.x(), cell.y(), cell.z());
    }

    private static boolean naturalLeaf(BlockState state) {
        return state.is(BlockTags.LEAVES) && state.hasProperty(BlockStateProperties.DISTANCE)
                && state.hasProperty(BlockStateProperties.PERSISTENT)
                && !state.getValue(BlockStateProperties.PERSISTENT);
    }

    @Override
    public void place(TreeDecorator.Context context) {
        if (!(context.level() instanceof WorldGenLevel world) || !log.is(BlockTags.LOGS)) return;
        Set<CanopySupport.Cell> logs = new HashSet<>();
        Set<CanopySupport.Cell> leaves = new HashSet<>();
        for (BlockPos p : context.logs()) {
            // Trunk placers also record their dirt blocks, which are not logs.
            if (world.getBlockState(p).is(BlockTags.LOGS)) logs.add(cell(p));
        }
        for (BlockPos p : context.leaves()) {
            if (naturalLeaf(world.getBlockState(p))) leaves.add(cell(p));
        }
        var plan = CanopySupport.plan(logs, leaves, p -> {
            BlockPos q = pos(p);
            return q.getY() >= world.getMinBuildHeight() && q.getY() < world.getMaxBuildHeight()
                    && world.ensureCanWrite(q) && world.isEmptyBlock(q);
        });
        if (plan.branchParents().isEmpty()) return;

        for (Map.Entry<CanopySupport.Cell, CanopySupport.Cell> branch : plan.branchParents().entrySet()) {
            var p = branch.getKey();
            var parent = branch.getValue();
            BlockPos q = pos(p);
            if (!logs.contains(parent) || !world.ensureCanWrite(q)) continue;
            BlockState existing = world.getBlockState(q);
            // Only consume freshly generated foliage or empty space; never
            // replace a structure, solid block, player-placed persistent leaf,
            // or a canopy block belonging to a different placement.
            if (!existing.isAir() && !(leaves.contains(p) && naturalLeaf(existing))) continue;
            Direction.Axis axis = p.x() != parent.x() ? Direction.Axis.X
                    : p.z() != parent.z() ? Direction.Axis.Z : Direction.Axis.Y;
            BlockState support = log.hasProperty(BlockStateProperties.AXIS)
                    ? log.setValue(BlockStateProperties.AXIS, axis) : log;
            context.setBlock(q, support);
            if (world.getBlockState(q).is(BlockTags.LOGS)) {
                logs.add(p);
                leaves.remove(p);
            }
        }

        // Vanilla's TreeFeature seeds its initial distance pass from the
        // trunk-placer logs, not decorator logs. Set real, face-connected
        // distances immediately, before random ticks can decay fresh foliage.
        // Do not mark any leaves persistent; ordinary leaf decay still works
        // after chopping all supporting logs. Recompute from successful writes.
        Map<CanopySupport.Cell, Integer> distances = CanopySupport.distances(logs, leaves);
        for (var p : leaves) {
            BlockPos q = pos(p);
            BlockState state = world.getBlockState(q);
            if (!naturalLeaf(state) || !world.ensureCanWrite(q)) continue;
            int distance = distances.getOrDefault(p, CanopySupport.MAX_LEAF_DISTANCE + 1);
            if (state.getValue(BlockStateProperties.DISTANCE) != distance) {
                context.setBlock(q, state.setValue(BlockStateProperties.DISTANCE, distance));
            }
        }
    }
}
