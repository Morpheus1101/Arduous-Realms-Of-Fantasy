package com.arduous.fantasy;

import java.util.*;
import java.util.function.Function;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.Identifier;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.item.*;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.grower.TreeGrower;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.*;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.levelgen.feature.Feature;
import com.mojang.serialization.MapCodec;
import net.minecraft.util.random.WeightedList;
import net.minecraft.world.level.levelgen.feature.treedecorators.TreeDecoratorType;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.registries.*;
import net.neoforged.neoforge.common.NeoForge;
import net.minecraft.world.level.storage.loot.providers.number.ints.ContextIntProviders;

@Mod(ArduousFantasy.ID)
public final class ArduousFantasy {
    public static final String ID = "arduousfantasy";
    public static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(ID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(ID);
    public static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, ID);
    public static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, ID);
    public static final DeferredRegister<MapCodec<? extends Feature>> FEATURES = DeferredRegister.create(Registries.FEATURE_TYPE, ID);
    public static final DeferredRegister<TreeDecoratorType<?>> TREE_DECORATORS =
            DeferredRegister.create(Registries.TREE_DECORATOR_TYPE, ID);
    public static final DeferredHolder<TreeDecoratorType<?>, TreeDecoratorType<CanopySupportDecorator>> CANOPY_SUPPORT =
            TREE_DECORATORS.register("canopy_support", () -> new TreeDecoratorType<>(CanopySupportDecorator.CODEC));
    public static final Map<String, DeferredBlock<Block>> CATALOG = new LinkedHashMap<>();
    public static final Map<String, DeferredItem<BlockItem>> ITEM_CATALOG = new LinkedHashMap<>();

    public ArduousFantasy(IEventBus bus, net.neoforged.fml.ModContainer container) {
        WoodCraftingConfig.register(bus, container);
        FantasyFurniture.register(bus);
        for (Catalog.Wood w : Catalog.WOODS) wood(w);
        for (Catalog.Plant p : Catalog.PLANTS) plant(p);
        for (Catalog.Stone s : Catalog.STONES) stone(s);
        for (String biome : TerrainCatalog.BIOMES) terrain(biome);
        for (String biome : TerrainCatalog.ALL_BIOMES) terrainStoneSlab(biome);
        bus.addListener(SkyTerrainCompatibility::setup);
        for (String kind : List.of("forest","mountain","meadow","wetland","dry","cold","ocean","cave","coast")) {
            String name = "ambient."+kind;
            SOUNDS.register(name, () -> SoundEvent.createVariableRangeEvent(Identifier.fromNamespaceAndPath(ID,name)));
        }
        FEATURES.register("formation", () -> FormationFeature.CODEC);
        TABS.register("fantasy", () -> CreativeModeTab.builder()
                .title(Component.translatable("itemGroup.arduousfantasy"))
                .icon(() -> ITEM_CATALOG.get("luminwood_sapling").get().getDefaultInstance())
                .displayItems((params, out) -> {
                    ITEM_CATALOG.values().forEach(i -> out.accept(i.get()));
                    FantasyBoats.ITEMS.values().forEach(i -> out.accept(i.get()));
                })
                .build());
        FantasyBoats.register(bus);
        NeoForge.EVENT_BUS.addListener(FantasyGrazingGoal::onJoin);
        BLOCKS.register(bus);
        ITEMS.register(bus);
        FEATURES.register(bus);
        TREE_DECORATORS.register(bus);
        SOUNDS.register(bus);
        TABS.register(bus);
        NeoForge.EVENT_BUS.addListener(FantasyBlockItem::appendTooltip);
    }

    private static DeferredBlock<Block> block(String id, Function<BlockBehaviour.Properties, ? extends Block> factory,
                                               BlockBehaviour.Properties properties) {
        // NeoForge attaches each registry key to its properties before construction.
        DeferredBlock<Block> b = BLOCKS.registerBlock(id, factory, () -> properties);
        CATALOG.put(id, b);
        ITEM_CATALOG.put(id, ITEMS.registerItem(id, propertiesForItem -> FantasyBlockItem.create(id, b.get(), itemProperties(id, propertiesForItem.useBlockDescriptionPrefix()))));
        return b;
    }
    private static Item.Properties itemProperties(String id, Item.Properties p) {
        if (id.endsWith("_leaves") || id.endsWith("_sapling")) p.compostable(ContextIntProviders.COMPOSTABLE_LOW);
        if (id.endsWith("_tendril")) p.compostable(ContextIntProviders.COMPOSTABLE_LOW_MEDIUM);
        for (Catalog.Plant plant : Catalog.PLANTS) {
            if (id.equals(plant.id())) p.compostable(plant.kind().equals("aquatic")
                ? ContextIntProviders.COMPOSTABLE_LOW : ContextIntProviders.COMPOSTABLE_MEDIUM);
        }
        for (Catalog.Wood w : Catalog.WOODS) {
            String n=w.id();
            if (id.equals(n+"_sapling")) return p.cookingFuel(ContextIntProviders.COOKING_TIME_DRY_PLANTS);
            if (id.equals(n+"_slab")) return p.cookingFuel(ContextIntProviders.COOKING_TIME_WOOD_SLABS);
            if (id.equals(n+"_button")) return p.cookingFuel(ContextIntProviders.COOKING_TIME_WOOD_ITEMS_EXTRA_SMALL);
            if (id.equals(n+"_door")) return p.cookingFuel(ContextIntProviders.COOKING_TIME_WOOD_ITEMS_LARGE);
            if (id.equals("stripped_"+n+"_log") || id.equals("stripped_"+n+"_wood"))
                return p.cookingFuel(ContextIntProviders.COOKING_TIME_WOOD_BLOCKS);
            for (String suffix : List.of("_log","_wood","_root","_branch","_planks","_stairs","_fence","_fence_gate","_trapdoor","_pressure_plate","_mosaic","_carved"))
                if (id.equals(n+suffix)) return p.cookingFuel(ContextIntProviders.COOKING_TIME_WOOD_BLOCKS);
        }
        return p;
    }
    private static BlockBehaviour.Properties timber() {
        return BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(2.0f).sound(SoundType.WOOD).ignitedByLava();
    }
    private static BlockBehaviour.Properties detail() { return timber().noOcclusion(); }
    private static ResourceKey<Feature> treeFeature(String name) {
        return ResourceKey.create(Registries.FEATURE, Identifier.fromNamespaceAndPath(ID, name));
    }

    private static void wood(Catalog.Wood w) {
        String n = w.id();
        var log = block(n+"_log", RotatedPillarBlock::new, timber());
        var bark = block(n+"_wood", RotatedPillarBlock::new, timber());
        var stripped = block("stripped_"+n+"_log", RotatedPillarBlock::new, timber());
        var strippedBark = block("stripped_"+n+"_wood", RotatedPillarBlock::new, timber());
        var plank = block(n+"_planks", Block::new, timber());
        block(n+"_stairs", p -> new StairBlock(plank.get().defaultBlockState(), p), timber());
        block(n+"_slab", SlabBlock::new, timber());
        block(n+"_fence", FenceBlock::new, timber());
        block(n+"_fence_gate", p -> new FenceGateBlock(WoodType.OAK, p), timber());
        block(n+"_door", p -> new DoorBlock(BlockSetType.OAK, p), detail());
        block(n+"_trapdoor", p -> new TrapDoorBlock(BlockSetType.OAK, p), detail());
        block(n+"_button", p -> new ButtonBlock(BlockSetType.OAK, 30, p), detail().noCollision().strength(0.5f));
        block(n+"_pressure_plate", p -> new PressurePlateBlock(BlockSetType.OAK, p), detail().noCollision().strength(0.5f));
        block(n+"_leaves", p -> new TintedParticleLeavesBlock(0.0f, p), BlockBehaviour.Properties.of().mapColor(MapColor.PLANT)
                .strength(0.2f).sound(SoundType.GRASS).randomTicks().noOcclusion().ignitedByLava().lightLevel(s -> w.glow()));
        // The native grower checks four matching saplings (and restores them if
        // placement fails); the normal feature remains available for one sapling.
        block(n+"_sapling", p -> new SaplingBlock(new TreeGrower(ID+":"+n,
                WeightedList.of(treeFeature(w.saplingTree())),
                w.megaTree()==null ? WeightedList.of() : WeightedList.of(treeFeature(w.megaTree())),
                WeightedList.of(), treeFeature(w.saplingTree())), p), BlockBehaviour.Properties.of().mapColor(MapColor.PLANT).noCollision().randomTicks().instabreak().sound(SoundType.GRASS));
        block(n+"_root", RotatedPillarBlock::new, timber());
        block(n+"_branch", RotatedPillarBlock::new, timber());
        block(n+"_mosaic", Block::new, timber());
        block(n+"_carved", Block::new, timber());
        block(n+"_tendril", HangingTendrilBlock::new, BlockBehaviour.Properties.of().mapColor(MapColor.PLANT).noCollision().noOcclusion().instabreak().sound(SoundType.GRASS).lightLevel(st -> w.glow()));
    }
    private static void plant(Catalog.Plant p) {
        BlockBehaviour.Properties props = BlockBehaviour.Properties.of().mapColor(MapColor.PLANT)
                .noCollision().noOcclusion().instabreak().sound(SoundType.GRASS)
                .lightLevel(s -> s.hasProperty(FantasyPlantBlock.ACTIVE) && s.getValue(FantasyPlantBlock.ACTIVE) ? (p.kind().equals("flower") ? 0 : Math.max(p.glow(),8)) : p.glow());
        if(p.kind().equals("flower") && p.glow()>0) props.randomTicks();
        if(p.kind().equals("aquatic")) block(p.id(), AquaticPlantBlock::new, props);
        else block(p.id(), properties -> new FantasyPlantBlock(properties, p.kind()), props);
    }
    private static void terrainSlabs(String biome) {
        block(biome+"_dirt_slab", p -> new FantasySoilSlab(biome,false,p), BlockBehaviour.Properties.of().mapColor(MapColor.DIRT).strength(0.5f).sound(SoundType.GRAVEL).randomTicks());
        block(biome+"_grass_slab", p -> new FantasySoilSlab(biome,true,p), BlockBehaviour.Properties.of().mapColor(MapColor.PLANT).strength(0.6f).sound(SoundType.GRASS).randomTicks());
    }
    private static void terrainStoneSlab(String biome) {
        block(biome+"_stone_slab", SlabBlock::new, BlockBehaviour.Properties.of().mapColor(MapColor.STONE).requiresCorrectToolForDrops().strength(2.0f,6.0f).sound(SoundType.AMETHYST));
    }
    private static void terrain(String biome) {
        terrainSlabs(biome);
        block(biome+"_dirt", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.DIRT)
                .strength(0.5f).sound(SoundType.GRAVEL));
        block(biome+"_grass_block", p -> new FantasyGrassBlock(biome+"_dirt", p),
                BlockBehaviour.Properties.of().mapColor(MapColor.PLANT).strength(0.6f).sound(SoundType.GRASS).randomTicks());
        block(biome+"_farmland", p -> new FarmlandBlock(CATALOG.get(biome+"_dirt").get(), p),
                BlockBehaviour.Properties.of().mapColor(MapColor.DIRT).strength(0.6f).sound(SoundType.GRAVEL).randomTicks().isSuffocating((state, level, pos) -> true));
        block(biome+"_dirt_path", p -> new FantasyPathBlock(biome+"_dirt", p), BlockBehaviour.Properties.of().mapColor(MapColor.DIRT).strength(0.65f).sound(SoundType.GRAVEL).isSuffocating((state,level,pos)->true));
    }

    private static void stone(Catalog.Stone s) {
        block(s.id(), Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.STONE)
                .requiresCorrectToolForDrops().strength(2.0f, 6.0f).sound(SoundType.AMETHYST)
                .lightLevel(b -> s.glow()));
    }
}
