package com.arduous.fantasy;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.InsideBlockEffectApplier;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.VegetationBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

public class FantasyPlantBlock extends VegetationBlock {
    public static final BooleanProperty ACTIVE = BooleanProperty.create("active");
    private final String kind;
    public FantasyPlantBlock(BlockBehaviour.Properties props, String kind) {
        super(props);
        this.kind=kind;
        registerDefaultState(stateDefinition.any().setValue(ACTIVE, false));
    }
    public static final MapCodec<FantasyPlantBlock> CODEC = simpleCodec(p -> new FantasyPlantBlock(p,"flower"));
    @Override public MapCodec<FantasyPlantBlock> codec(){ return CODEC; }
    @Override protected void createBlockStateDefinition(StateDefinition.Builder<net.minecraft.world.level.block.Block,BlockState> builder){builder.add(ACTIVE);}
    @Override protected boolean mayPlaceOn(BlockState state, BlockGetter level, BlockPos pos) {
        return state.isFaceSturdy(level,pos,net.minecraft.core.Direction.UP);
    }
    @Override protected VoxelShape getShape(BlockState state,BlockGetter level,BlockPos pos,CollisionContext ctx){
        return state.getValue(ACTIVE)?box(4,0,4,12,6,12):box(2,0,2,14,14,14);
    }
    @Override protected void entityInside(BlockState state, Level level, BlockPos pos, Entity entity, InsideBlockEffectApplier applier, boolean intersects) {
        if(!(level instanceof ServerLevel server) || !(entity instanceof LivingEntity)) return;
        if((kind.equals("reactive") || kind.equals("spore")) && !state.getValue(ACTIVE)) {
            level.setBlock(pos,state.setValue(ACTIVE,true),3);
            level.scheduleTick(pos,this,40);
            server.sendParticles(ParticleTypes.GLOW,pos.getX()+.5,pos.getY()+.5,pos.getZ()+.5,5,.25,.35,.25,.01);
        }
    }
    @Override protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if(state.getValue(ACTIVE)) level.setBlock(pos,state.setValue(ACTIVE,false),3);
    }
    @Override protected void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if(kind.equals("flower") && state.getValue(ACTIVE)!=level.isBrightOutside()) level.setBlock(pos,state.setValue(ACTIVE,level.isBrightOutside()),3);
    }
    @Override public void animateTick(BlockState state,Level level,BlockPos pos,RandomSource random){
        if((kind.equals("spore")||kind.equals("reactive")) && random.nextInt(22)==0) {
            level.addParticle(ParticleTypes.GLOW,pos.getX()+random.nextDouble(),pos.getY()+.55,pos.getZ()+random.nextDouble(),0,.015,0);
        }
    }
}
