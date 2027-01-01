package com.arduous.fantasy;

import java.util.*;
import java.util.function.Function;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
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
import net.minecraft.world.level.levelgen.feature.ConfiguredFeature;
import net.minecraft.world.level.levelgen.feature.treedecorators.TreeDecoratorType;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.registries.*;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.ItemAbilities;
import net.neoforged.neoforge.event.level.BlockEvent;

@Mod(ArduousFantasy.ID)
public final class ArduousFantasy {
    public static final String ID = "arduousfantasy";
    public static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(ID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(ID);
    public static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, ID);
    public static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, ID);
    public static final DeferredRegister<Feature<?>> FEATURES = DeferredRegister.create(Registries.FEATURE, ID);
    public static final DeferredRegister<TreeDecoratorType<?>> TREE_DECORATORS =
            DeferredRegister.create(Registries.TREE_DECORATOR_TYPE, ID);
    public static final DeferredHolder<TreeDecoratorType<?>, TreeDecoratorType<CanopySupportDecorator>> CANOPY_SUPPORT =
            TREE_DECORATORS.register("canopy_support", () -> new TreeDecoratorType<>(CanopySupportDecorator.CODEC));
    public static final Map<String, DeferredBlock<Block>> CATALOG = new LinkedHashMap<>();
    public static final Map<String, DeferredItem<BlockItem>> ITEM_CATALOG = new LinkedHashMap<>();
    private static final Map<DeferredBlock<Block>, DeferredBlock<Block>> STRIP = new LinkedHashMap<>();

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
            SOUNDS.register(name, () -> SoundEvent.createVariableRangeEvent(ResourceLocation.fromNamespaceAndPath(ID,name)));
        }
        FEATURES.register("formation", () -> new FormationFeature(FormationFeature.Config.CODEC));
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
        bus.addListener(NativeFireCompatibility::setup);
        BLOCKS.register(bus);
        ITEMS.register(bus);
        FEATURES.register(bus);
        TREE_DECORATORS.register(bus);
        SOUNDS.register(bus);
        TABS.register(bus);
        NeoForge.EVENT_BUS.addListener(ArduousFantasy::strip);
        NeoForge.EVENT_BUS.addListener(FantasyBlockItem::appendTooltip);
    }

    private static DeferredBlock<Block> block(String id, Function<BlockBehaviour.Properties, ? extends Block> factory,
                                               BlockBehaviour.Properties properties) {
        // NeoForge attaches each registry key to its properties before construction.
        DeferredBlock<Block> b = BLOCKS.registerBlock(id, factory, () -> properties);
        CATALOG.put(id, b);
        ITEM_CATALOG.put(id, ITEMS.registerItem(id, propertiesForItem -> FantasyBlockItem.create(id, b.get(), propertiesForItem.useBlockDescriptionPrefix())));
        return b;
    }
    private static BlockBehaviour.Properties timber() {
        return BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(2.0f).sound(SoundType.WOOD).ignitedByLava();
    }
    private static BlockBehaviour.Properties detail() { return timber().noOcclusion(); }
    private static ResourceKey<ConfiguredFeature<?, ?>> treeFeature(String name) {
        return ResourceKey.create(Registries.CONFIGURED_FEATURE, ResourceLocation.fromNamespaceAndPath(ID, name));
    }

    private static void wood(Catalog.Wood w) {
        String n = w.id();
        var log = block(n+"_log", RotatedPillarBlock::new, timber());
        var bark = block(n+"_wood", RotatedPillarBlock::new, timber());
        var stripped = block("stripped_"+n+"_log", RotatedPillarBlock::new, timber());
        var strippedBark = block("stripped_"+n+"_wood", RotatedPillarBlock::new, timber());
        STRIP.put(log, stripped); STRIP.put(bark, strippedBark);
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
                Optional.ofNullable(w.megaTree()).map(ArduousFantasy::treeFeature),
                Optional.of(treeFeature(w.saplingTree())),
                Optional.empty()), p), BlockBehaviour.Properties.of().mapColor(MapColor.PLANT).noCollision().randomTicks().instabreak().sound(SoundType.GRASS));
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
        block(biome+"_dirt", p -> new FantasyDirtBlock(biome+"_dirt", p), BlockBehaviour.Properties.of().mapColor(MapColor.DIRT)
                .strength(0.5f).sound(SoundType.GRAVEL));
        block(biome+"_grass_block", p -> new FantasyGrassBlock(biome+"_dirt", p),
                BlockBehaviour.Properties.of().mapColor(MapColor.PLANT).strength(0.6f).sound(SoundType.GRASS).randomTicks());
        block(biome+"_farmland", p -> new FantasyFarmlandBlock(biome+"_dirt", p),
                BlockBehaviour.Properties.of().mapColor(MapColor.DIRT).strength(0.6f).sound(SoundType.GRAVEL).randomTicks().isSuffocating((state, level, pos) -> true).isViewBlocking((state, level, pos) -> true));
        block(biome+"_dirt_path", p -> new FantasyPathBlock(biome+"_dirt", p), BlockBehaviour.Properties.of().mapColor(MapColor.DIRT).strength(0.65f).sound(SoundType.GRAVEL).isSuffocating((state,level,pos)->true));
    }

    private static void stone(Catalog.Stone s) {
        block(s.id(), Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.STONE)
                .requiresCorrectToolForDrops().strength(2.0f, 6.0f).sound(SoundType.AMETHYST)
                .lightLevel(b -> s.glow()));
    }
    private static void strip(BlockEvent.BlockToolModificationEvent e) {
        if(e.getItemAbility()!=ItemAbilities.AXE_STRIP) return;
        for(var entry : STRIP.entrySet()) if(e.getState().is(entry.getKey().get())) {
            BlockState next = entry.getValue().get().defaultBlockState();
            e.setFinalState(next.setValue(RotatedPillarBlock.AXIS, e.getState().getValue(RotatedPillarBlock.AXIS)));
            return;
        }
    }
}
