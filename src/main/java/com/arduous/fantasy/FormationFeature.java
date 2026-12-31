package com.arduous.fantasy;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.levelgen.feature.*;
import net.minecraft.world.level.chunk.ChunkGenerator;

public final class FormationFeature implements Feature {
    public record Config(String shape,BlockState body,BlockState accent,int size) {
        public static final MapCodec<Config> CODEC=RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.STRING.fieldOf("shape").forGetter(Config::shape),
            BlockState.CODEC.fieldOf("body").forGetter(Config::body),
            BlockState.CODEC.fieldOf("accent").forGetter(Config::accent),
            Codec.intRange(1,110).fieldOf("size").forGetter(Config::size)
        ).apply(i,Config::new));
    }
    public static final MapCodec<FormationFeature> CODEC=Config.CODEC.xmap(FormationFeature::new, f -> f.config);
    private final Config config;
    public FormationFeature(Config config){this.config=config;}
    @Override public MapCodec<FormationFeature> codec(){return CODEC;}
    @Override public boolean place(WorldGenLevel world, ChunkGenerator generator, RandomSource random, BlockPos p) {
        Config c=config;
        if(c.shape.equals("cave")) {
            for(int i=0;i<16 && p.getY()>world.getMinY()+2;i++,p=p.below()) {
                if(world.isEmptyBlock(p)&&world.getBlockState(p.below()).isFaceSturdy(world,p.below(),Direction.UP)) {
                    return spire(world,p,c,Math.min(c.size,5),random);
                }
            }
            return false;
        }
        if(c.shape.equals("reef")) return reef(world,p,c,random);
        if(c.shape.equals("island")) return island(world,p.above(28+random.nextInt(19)),c,random);
        if(!world.isEmptyBlock(p) || !world.getBlockState(p.below()).isFaceSturdy(world,p.below(),Direction.UP)) return false;
        return switch(c.shape) {
            case "titan" -> titan(world,p,c,random);
            case "arch" -> arch(world,p,c,random);
            case "fungus" -> fungus(world,p,c,random);
            case "spire" -> spire(world,p,c,c.size,random);
            default -> false;
        };
    }
    private boolean put(WorldGenLevel w,BlockPos origin,int dx,int dy,int dz,BlockState state) {
        // Never writes further than eight blocks from origin; only writes into empty space.
        if(Math.abs(dx)>8||Math.abs(dz)>8) return false;
        BlockPos p=origin.offset(dx,dy,dz);
        if(p.getY()<w.getMinY()||p.getY()>w.getMaxY()||!w.ensureCanWrite(p)||!w.isEmptyBlock(p))return false;
        w.setBlock(p,state,2); return true;
    }
    private boolean reef(WorldGenLevel w,BlockPos p,Config c,RandomSource rnd) {
        boolean any=false;
        for(int i=0;i<7;i++){
            int dx=rnd.nextInt(9)-4,dz=rnd.nextInt(9)-4,h=2+rnd.nextInt(c.size);
            for(int y=0;y<h;y++){
                BlockPos q=p.offset(dx,y,dz);
                if(q.getY()>w.getMaxY()||!w.ensureCanWrite(q)||!w.getBlockState(q).is(Blocks.WATER))break;
                if(y==0 && !w.getBlockState(q.below()).isFaceSturdy(w,q.below(),Direction.UP))break;
                w.setBlock(q,y==h-1?c.accent:c.body,2); any=true;
            }
        }
        return any;
    }
    private boolean spire(WorldGenLevel w,BlockPos p,Config c,int h,RandomSource rnd) {
        boolean success=false;
        int height=Math.min(32,h+ rnd.nextInt(4));
        for(int y=0;y<height;y++){
            int radius=Math.max(0,Math.min(3,(height-y)/5));
            for(int x=-radius;x<=radius;x++)for(int z=-radius;z<=radius;z++)
                if(x*x+z*z<=radius*radius+1) success|=put(w,p,x,y,z,y%4==0?c.accent:c.body);
        }
        return success;
    }
    private boolean titan(WorldGenLevel w,BlockPos p,Config c,RandomSource rnd) {
        int h=Math.min(c.size+rnd.nextInt(12),w.getMaxY()+1-p.getY()-9);
        if(h<25)return false;
        // Hollow broad trunk: roots spread above the surface, layered compact canopy modules.
        for(int y=0;y<h;y++){
            int r=y<h/4?3:y<h*3/4?2:1;
            for(int x=-r;x<=r;x++)for(int z=-r;z<=r;z++)
                if(Math.abs(x)==r||Math.abs(z)==r)put(w,p,x,y,z,c.body);
        }
        for(int d=0;d<4;d++)for(int a=1;a<=7;a++)for(int y=0;y<Math.max(1,5-a/2);y++)
            put(w,p,d==0?a:d==1?-a:0,y,d==2?a:d==3?-a:0,c.body);
        for(int level=h/2;level<=h;level+=Math.max(9,h/5)){
            for(int dir=0;dir<4;dir++)for(int k=1;k<=6;k++)
                put(w,p,dir==0?k:dir==1?-k:0,level+k/3,dir==2?k:dir==3?-k:0,c.body);
            for(int y=-2;y<=2;y++)for(int x=-7;x<=7;x++)for(int z=-7;z<=7;z++)
                if(x*x+z*z+5*y*y<47)put(w,p,x,level+y+2,z,c.accent);
        }
        String leafId=BuiltInRegistries.BLOCK.getKey(c.accent.getBlock()).getPath();
        var tendril=ArduousFantasy.CATALOG.get(leafId.replace("_leaves","_tendril"));
        if(tendril!=null) {
            int spacing=Math.max(9,h/5);
            for(int level=h/2;level<=h;level+=spacing) for(int i=0;i<9;i++){
                int dx=rnd.nextInt(13)-6,dz=rnd.nextInt(13)-6;
                if(dx*dx+dz*dz<10 || dx*dx+dz*dz>43)continue;
                for(int y=level+2;y>=level-2;y--) {
                    BlockPos test=p.offset(dx,y,dz);
                    if(w.isEmptyBlock(test)&&w.getBlockState(test.above()).is(c.accent.getBlock())){
                        int length=2+rnd.nextInt(6);
                        for(int k=0;k<length;k++)if(!put(w,p,dx,y-k,dz,tendril.get().defaultBlockState()))break;
                        break;
                    }
                }
            }
        }
        return true;
    }
    private boolean island(WorldGenLevel w,BlockPos p,Config c,RandomSource rnd){
        if(p.getY()+5>w.getMaxY()||!w.isEmptyBlock(p))return false;
        int r=Math.min(7,c.size);
        boolean success=false;
        for(int y=-r-3;y<=0;y++){
            double radius=r*(1.0+y/(double)(r+4));
            for(int x=-r;x<=r;x++)for(int z=-r;z<=r;z++)
                if(x*x+z*z<=radius*radius+(rnd.nextFloat()-.5))success|=put(w,p,x,y,z,y==0?c.accent:c.body);
        }
        for(int x=-r+1;x<r;x+=3)for(int z=-r+1;z<r;z+=3)
            if(x*x+z*z<r*r && rnd.nextBoolean())put(w,p,x,1,z,Blocks.SHORT_GRASS.defaultBlockState());
        return success;
    }
    private boolean arch(WorldGenLevel w,BlockPos p,Config c,RandomSource rnd) {
        int r=Math.min(6,Math.max(3,c.size));
        boolean success=false;
        for(int x=-r;x<=r;x++) {
            int y=(int)Math.round(Math.sqrt(Math.max(0,r*r-x*x)))+2;
            for(int k=-1;k<=1;k++)for(int z=-1;z<=1;z++)success|=put(w,p,x,y+k,z,c.body);
            if(Math.abs(x)==r)for(int k=0;k<3;k++)success|=put(w,p,x,k,0,c.accent);
        }
        return success;
    }
    private boolean fungus(WorldGenLevel w,BlockPos p,Config c,RandomSource rnd) {
        int h=Math.min(22,c.size+ rnd.nextInt(4));
        for(int y=0;y<h;y++)put(w,p,0,y,0,c.body);
        for(int y=0;y<=2;y++)for(int x=-5;x<=5;x++)for(int z=-5;z<=5;z++)
            if(x*x+z*z<=(5-y)*(5-y))put(w,p,x,h+y,z,c.accent);
        return true;
    }
}
