package com.arduous.fantasy;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.*;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

public final class HangingTendrilBlock extends Block {
    public HangingTendrilBlock(BlockBehaviour.Properties props){super(props);}
    @Override protected boolean canSurvive(BlockState state,LevelReader level,BlockPos p){
        BlockPos above=p.above();
        BlockState support=level.getBlockState(above);
        return support.is(BlockTags.LEAVES)||support.getBlock() instanceof HangingTendrilBlock||support.isFaceSturdy(level,above,Direction.DOWN);
    }
    @Override protected BlockState updateShape(BlockState state,LevelReader level,ScheduledTickAccess ticks,BlockPos pos,Direction dir,BlockPos nearPos,BlockState near,RandomSource random){
        if(dir==Direction.UP&&!canSurvive(state,level,pos))return Blocks.AIR.defaultBlockState();
        return super.updateShape(state,level,ticks,pos,dir,nearPos,near,random);
    }
    @Override protected VoxelShape getShape(BlockState state,BlockGetter level,BlockPos pos,CollisionContext ctx){return box(5,0,5,11,16,11);}
}
