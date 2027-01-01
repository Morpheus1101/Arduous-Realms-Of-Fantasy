package com.arduous.fantasy;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.FarmlandBlock;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import java.util.List;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;

/** Native registry, tag and covered-grass decay tests for all terrestrial biomes. */
final class TerrainTests {
    private static void check(GameTestHelper helper, boolean ok, String message) {
        helper.assertTrue(ok, net.minecraft.network.chat.Component.literal(message));
    }
    static void run(GameTestHelper helper) {
        var level = helper.getLevel();
        BlockPos pos = helper.absolutePos(new BlockPos(1, 2, 1));
        var previous = level.getBlockState(pos);
        var previousAbove = level.getBlockState(pos.above());
        try {
            for (String biome : TerrainCatalog.ALL_BIOMES) {
                Block slab = ArduousFantasy.CATALOG.get(biome + "_stone_slab").get();
                check(helper, slab instanceof net.minecraft.world.level.block.SlabBlock, "Missing stone slab " + biome);
                check(helper, slab.defaultBlockState().is(BlockTags.MINEABLE_WITH_PICKAXE), "Missing stone slab mining tag " + biome);
            }
            for (String biome : TerrainCatalog.BIOMES) {
                Block grassSlab = ArduousFantasy.CATALOG.get(biome + "_grass_slab").get();
                Block dirtSlab = ArduousFantasy.CATALOG.get(biome + "_dirt_slab").get();
                check(helper, grassSlab instanceof FantasySoilSlab && dirtSlab instanceof FantasySoilSlab, "Missing matching slabs " + biome);
                level.setBlockAndUpdate(pos, grassSlab.defaultBlockState().setValue(net.minecraft.world.level.block.SlabBlock.TYPE, net.minecraft.world.level.block.state.properties.SlabType.TOP));
                level.setBlockAndUpdate(pos.above(), Blocks.STONE.defaultBlockState());
                ((FantasySoilSlab) grassSlab).randomTick(level.getBlockState(pos), level, pos, RandomSource.create(42));
                check(helper, level.getBlockState(pos).is(dirtSlab) && level.getBlockState(pos).getValue(net.minecraft.world.level.block.SlabBlock.TYPE) == net.minecraft.world.level.block.state.properties.SlabType.TOP, "Grass slab decay lost orientation " + biome);

                Block grass = ArduousFantasy.CATALOG.get(biome + "_grass_block").get();
                Block dirt = ArduousFantasy.CATALOG.get(biome + "_dirt").get();
                Block stone = ArduousFantasy.CATALOG.get(biome + "_stone").get();
                check(helper, grass instanceof FantasyGrassBlock && grass != dirt, "Wrong grass block " + biome);
                check(helper, grass.defaultBlockState().is(BlockTags.DIRT) && dirt.defaultBlockState().is(BlockTags.DIRT), "Missing dirt block tags " + biome);
                check(helper, grass.asItem().getDefaultInstance().is(ItemTags.DIRT) && dirt.asItem().getDefaultInstance().is(ItemTags.DIRT), "Missing dirt item tags " + biome);
                check(helper, grass.defaultBlockState().is(BlockTags.MINEABLE_WITH_SHOVEL) && dirt.defaultBlockState().is(BlockTags.MINEABLE_WITH_SHOVEL), "Missing shovel tags " + biome);
                check(helper, stone.defaultBlockState().is(BlockTags.STONE_ORE_REPLACEABLES), "Missing ore host tag " + biome);
                level.setBlockAndUpdate(pos, grass.defaultBlockState());
                level.setBlockAndUpdate(pos.above(), Blocks.STONE.defaultBlockState());
                ((FantasyGrassBlock) grass).randomTick(grass.defaultBlockState(), level, pos, RandomSource.create(42));
                check(helper, level.getBlockState(pos).is(dirt), "Covered grass did not become matching dirt " + biome);
            }
        } finally {
            level.setBlockAndUpdate(pos, previous);
            level.setBlockAndUpdate(pos.above(), previousAbove);
        }
    }
    private static void use(Player player, Item item, BlockPos pos, Direction face) {
        ItemStack stack = new ItemStack(item);
        player.setItemInHand(InteractionHand.MAIN_HAND, stack);
        var hit = new BlockHitResult(Vec3.atCenterOf(pos), face, pos, false);
        stack.getItem().useOn(new UseOnContext(player, InteractionHand.MAIN_HAND, hit));
    }

    /** Actual item use on every full terrain family and native crop/hydration/reversion behaviour. */
    static void farmland(GameTestHelper helper) {
        var level = helper.getLevel();
        var player = helper.makeMockPlayer(GameType.CREATIVE);
        BlockPos pos = helper.absolutePos(new BlockPos(12, 3, 12));
        BlockPos water = pos.offset(4, 0, 0);
        BlockPos above = pos.above();
        var before = level.getBlockState(pos);
        var beforeAbove = level.getBlockState(above);
        var beforeWater = level.getBlockState(water);
        List<Item> hoes = List.of(Items.WOODEN_HOE, Items.STONE_HOE, Items.IRON_HOE, Items.GOLDEN_HOE, Items.DIAMOND_HOE, Items.NETHERITE_HOE, Items.COPPER_HOE);
        List<Item> seeds = List.of(Items.WHEAT_SEEDS, Items.CARROT, Items.POTATO, Items.BEETROOT_SEEDS, Items.MELON_SEEDS,
                Items.PUMPKIN_SEEDS, Items.TORCHFLOWER_SEEDS, Items.PITCHER_POD);
        List<Block> crops = List.of(Blocks.WHEAT, Blocks.CARROTS, Blocks.POTATOES, Blocks.BEETROOTS, Blocks.MELON_STEM,
                Blocks.PUMPKIN_STEM, Blocks.TORCHFLOWER_CROP, Blocks.PITCHER_CROP);
        try {
            level.setBlockAndUpdate(water, Blocks.AIR.defaultBlockState());
            for (String biome : TerrainCatalog.BIOMES) {
                Block dirt = ArduousFantasy.CATALOG.get(biome+"_dirt").get();
                Block grass = ArduousFantasy.CATALOG.get(biome+"_grass_block").get();
                Block farmland = ArduousFantasy.CATALOG.get(biome+"_farmland").get();
                check(helper, farmland instanceof FarmlandBlock, "Non-native farmland " + biome);
                check(helper, farmland.defaultBlockState().is(BlockTags.MINEABLE_WITH_SHOVEL), "Missing shovel tag " + biome);
                for (Block source : List.of(dirt, grass)) {
                    for (Item hoe : hoes) {
                        level.setBlockAndUpdate(above, Blocks.AIR.defaultBlockState());
                        level.setBlockAndUpdate(pos, source.defaultBlockState());
                        use(player, hoe, pos, Direction.UP);
                        check(helper, level.getBlockState(pos).is(farmland), "Tilling failed " + biome + " " + source + " " + hoe);
                        check(helper, level.getBlockState(pos).getValue(FarmlandBlock.MOISTURE) == 0, "Incorrect fresh moisture " + biome);
                    }
                }
                // Solid cover or bottom-face use must not allow tilling.
                level.setBlockAndUpdate(pos, dirt.defaultBlockState());
                level.setBlockAndUpdate(above, Blocks.STONE.defaultBlockState());
                use(player, Items.IRON_HOE, pos, Direction.UP);
                check(helper, level.getBlockState(pos).is(dirt), "Tilled covered dirt " + biome);
                level.setBlockAndUpdate(above, Blocks.AIR.defaultBlockState());
                use(player, Items.IRON_HOE, pos, Direction.DOWN);
                check(helper, level.getBlockState(pos).is(dirt), "Tilled bottom face " + biome);
                use(player, Items.STICK, pos, Direction.UP);
                check(helper, level.getBlockState(pos).is(dirt), "Non-hoe tilled dirt " + biome);
                // Exact vanilla hydration radius and all native seed items.
                use(player, Items.IRON_HOE, pos, Direction.UP);
                level.setBlockAndUpdate(water, Blocks.WATER.defaultBlockState());
                level.getBlockState(pos).randomTick(level, pos, RandomSource.create(42));
                BlockState moist = level.getBlockState(pos);
                check(helper, moist.is(farmland) && moist.getValue(FarmlandBlock.MOISTURE) == 7
                        && moist.isFertile(level, pos), "Hydration failed " + biome);
                check(helper, moist.is(BlockTags.SUPPORTS_CROPS) && moist.is(BlockTags.GROWS_CROPS), "Missing native crop tags " + biome);
                for (int i = 0; i < seeds.size(); i++) {
                    level.setBlockAndUpdate(above, Blocks.AIR.defaultBlockState());
                    use(player, seeds.get(i), pos, Direction.UP);
                    BlockState planted = level.getBlockState(above);
                    check(helper, planted.is(crops.get(i)) && planted.canSurvive(level, above), "Planting failed " + biome + " " + seeds.get(i));
                }
                level.setBlockAndUpdate(above, Blocks.WHEAT.defaultBlockState());
                RandomSource rng = RandomSource.create(42);
                for (int i = 0; i < 128 && level.getBlockState(above).getValue(CropBlock.AGE) == 0; i++)
                    level.getBlockState(above).randomTick(level, above, rng);
                check(helper, level.getBlockState(above).getValue(CropBlock.AGE) > 0, "Wheat failed to grow " + biome);
                // Dry crops maintain farmland; removing the crop lets it revert to matching dirt.
                level.setBlockAndUpdate(water, Blocks.AIR.defaultBlockState());
                level.setBlockAndUpdate(pos, moist.setValue(FarmlandBlock.MOISTURE, 1));
                level.getBlockState(pos).randomTick(level, pos, rng);
                check(helper, level.getBlockState(pos).is(farmland) && level.getBlockState(pos).getValue(FarmlandBlock.MOISTURE) == 0, "Drying failed " + biome);
                level.getBlockState(pos).randomTick(level, pos, rng);
                check(helper, level.getBlockState(pos).is(farmland), "Dry crop lost farmland " + biome);
                level.setBlockAndUpdate(above, Blocks.AIR.defaultBlockState());
                level.getBlockState(pos).randomTick(level, pos, rng);
                check(helper, level.getBlockState(pos).is(dirt), "Dry farmland lost matching dirt " + biome);
                level.setBlockAndUpdate(pos, farmland.defaultBlockState());
                level.setBlockAndUpdate(above, Blocks.STONE.defaultBlockState());
                level.getBlockState(pos).tick(level, pos, rng);
                check(helper, level.getBlockState(pos).is(dirt), "Covered farmland lost matching dirt " + biome);
                level.setBlockAndUpdate(above, Blocks.AIR.defaultBlockState());
                level.setBlockAndUpdate(pos, farmland.defaultBlockState());
                farmland.fallOn(level, level.getBlockState(pos), pos, player, 2.0F);
                check(helper, level.getBlockState(pos).is(dirt), "Trampled farmland lost matching dirt " + biome);
            }
            System.out.println("[Arduous farmland audit] 35 biome families; " + (70*hoes.size()) + " native hoe transformations; 280 native seed placements; wet/dry, growth, covered and trampling checks passed.");
        } finally {
            level.setBlockAndUpdate(above, beforeAbove);
            level.setBlockAndUpdate(pos, before);
            level.setBlockAndUpdate(water, beforeWater);
        }
    }


    static void mechanics(GameTestHelper helper) {
        var level = helper.getLevel();
        var player = helper.makeMockPlayer(GameType.CREATIVE);
        BlockPos pos = helper.absolutePos(new BlockPos(12,3,12));
        BlockPos above = pos.above();
        var old = level.getBlockState(pos);
        var oldAbove = level.getBlockState(above);
        var sheep = helper.spawn(net.minecraft.world.entity.EntityTypes.SHEEP,new BlockPos(12,4,12));
        List<Item> shovels = List.of(Items.WOODEN_SHOVEL, Items.STONE_SHOVEL, Items.IRON_SHOVEL, Items.GOLDEN_SHOVEL, Items.DIAMOND_SHOVEL, Items.NETHERITE_SHOVEL, Items.COPPER_SHOVEL);
        try {
            check(helper, sheep.goalSelector.getAvailableGoals().stream().anyMatch(g -> g.getGoal() instanceof FantasyGrazingGoal), "Missing native sheep grazing goal");
            for (String biome : TerrainCatalog.BIOMES) {
                Block dirt = ArduousFantasy.CATALOG.get(biome+"_dirt").get();
                Block grass = ArduousFantasy.CATALOG.get(biome+"_grass_block").get();
                Block path = ArduousFantasy.CATALOG.get(biome+"_dirt_path").get();
                Block farm = ArduousFantasy.CATALOG.get(biome+"_farmland").get();
                for (Block source : List.of(dirt,grass)) {
                    for (Item shovel : shovels) {
                        level.setBlockAndUpdate(above,Blocks.AIR.defaultBlockState());
                        level.setBlockAndUpdate(pos,source.defaultBlockState());
                        use(player,shovel,pos,Direction.UP);
                        check(helper,level.getBlockState(pos).is(path),"Shovel path failed "+biome+" "+source+" "+shovel);
                    }
                    level.setBlockAndUpdate(pos,source.defaultBlockState());
                    use(player,Items.IRON_SHOVEL,pos,Direction.DOWN);
                    check(helper,level.getBlockState(pos).is(source),"Shovelled bottom face "+biome);
                    level.setBlockAndUpdate(above,Blocks.STONE.defaultBlockState());
                    use(player,Items.IRON_SHOVEL,pos,Direction.UP);
                    check(helper,level.getBlockState(pos).is(source),"Shovelled covered soil "+biome);
                    level.setBlockAndUpdate(above,Blocks.AIR.defaultBlockState());
                    check(helper,Blocks.DANDELION.defaultBlockState().canSurvive(level,above),"Vanilla flower support failed "+biome);
                    check(helper,Blocks.OAK_SAPLING.defaultBlockState().canSurvive(level,above),"Vanilla sapling support failed "+biome);
                }
                level.setBlockAndUpdate(pos,path.defaultBlockState());
                use(player,Items.IRON_HOE,pos,Direction.UP);
                check(helper,level.getBlockState(pos).is(farm),"Path tilling failed "+biome);
                level.setBlockAndUpdate(pos,path.defaultBlockState());
                level.setBlockAndUpdate(above,Blocks.STONE.defaultBlockState());
                level.getBlockState(pos).tick(level,pos,RandomSource.create(42));
                check(helper,level.getBlockState(pos).is(dirt),"Covered path lost matching dirt "+biome);
                level.setBlockAndUpdate(above,Blocks.AIR.defaultBlockState());
                level.setBlockAndUpdate(pos,grass.defaultBlockState());
                check(helper,level.getBlockState(pos).is(BlockTags.ANIMALS_SPAWNABLE_ON) && level.getBlockState(pos).is(BlockTags.VALID_SPAWN) && level.getBlockState(pos).is(BlockTags.SNIFFER_DIGGABLE_BLOCK),"Native animal tags missing "+biome);
                check(helper,dirt.defaultBlockState().is(BlockTags.CONVERTABLE_TO_MUD),"Native mud conversion tag missing "+biome);
                use(player,Items.BONE_MEAL,pos,Direction.UP);
                var plant = level.getBlockState(above);
                check(helper,List.of("_bloom","_frond","_sporepod","_spiral").stream().anyMatch(suffix -> plant.is(ArduousFantasy.CATALOG.get(biome+suffix).get())) && plant.canSurvive(level,above),"Bone meal failed "+biome);
                level.setBlockAndUpdate(above,Blocks.AIR.defaultBlockState());
                sheep.setSheared(true);
                check(helper,FantasyGrazingGoal.graze(sheep) && !sheep.isSheared() && level.getBlockState(pos).is(dirt),"Sheep grazing failed "+biome);
            }
            int fireCount=0, compostCount=0, fuelCount=0;
            for (Catalog.Wood wood:Catalog.WOODS) {
                String n=wood.id();
                for (String suffix:List.of("_log","_wood","_root","_branch","_planks","_stairs","_slab","_fence","_fence_gate","_door","_trapdoor","_button","_pressure_plate","_sapling","_mosaic","_carved","_sign","_hanging_sign","_chest","_ladder")) {
                    var stack=new ItemStack(ArduousFantasy.CATALOG.get(n+suffix).get().asItem());
                    check(helper,stack.getBurnTime(net.minecraft.world.item.crafting.RecipeType.SMELTING, helper.getLevel().fuelValues())>0,"Native wood fuel missing "+n+suffix);
                    fuelCount++;
                }
                for (String id:new String[]{n+"_log",n+"_wood","stripped_"+n+"_log","stripped_"+n+"_wood",n+"_root",n+"_branch"}) { fire(helper,id,5,5,pos); fireCount++; }
                for (String suffix:new String[]{"planks","stairs","slab","fence","fence_gate","door","trapdoor","button","pressure_plate","mosaic","carved"}) {fire(helper,n+"_"+suffix,5,20,pos);fireCount++;}
                fire(helper,n+"_leaves",30,60,pos); fire(helper,n+"_tendril",15,100,pos);fireCount+=2;
                compost(helper,n+"_leaves",.30F);compost(helper,n+"_sapling",.30F);compost(helper,n+"_tendril",.50F);compostCount+=3;
            }
            for (Catalog.Plant plant:Catalog.PLANTS) {
                boolean aquatic=plant.kind().equals("aquatic");
                if (!aquatic) {fire(helper,plant.id(),60,100,pos);fireCount++;}
                compost(helper,plant.id(),aquatic?.30F:.65F);compostCount++;
            }
            System.out.println("[Arduous mechanics audit] 35 families; "+(70*shovels.size())+" native shovel transformations; 35 each path tilling, covered path, bone meal, sheep grazing and animal-tag checks; "+fireCount+" fire and "+compostCount+" compost and "+fuelCount+" wood fuel checks passed.");
        } finally {
            sheep.discard();
            level.setBlockAndUpdate(above,oldAbove);
            level.setBlockAndUpdate(pos,old);
        }
    }
    private static void fire(GameTestHelper helper,String id,int spread,int burn,BlockPos pos) {
        var state=ArduousFantasy.CATALOG.get(id).get().defaultBlockState();
        check(helper,state.getFireSpreadSpeed(helper.getLevel(),pos,Direction.UP)==spread && state.getFlammability(helper.getLevel(),pos,Direction.UP)==burn,"Native fire odds incorrect "+id+" "+state.getFireSpreadSpeed(helper.getLevel(),pos,Direction.UP)+"/"+state.getFlammability(helper.getLevel(),pos,Direction.UP));
    }
    private static void compost(GameTestHelper helper,String id,float chance) {
        var stack=new ItemStack(ArduousFantasy.CATALOG.get(id).get().asItem());
        check(helper,Math.abs(net.minecraft.world.level.block.ComposterBlock.getValue(stack)-chance)<.001F,"Native compost value incorrect "+id);
    }

}
