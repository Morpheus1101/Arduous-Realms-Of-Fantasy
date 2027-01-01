package com.arduous.fantasy;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Optional;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.level.biome.MobSpawnSettings;
import net.minecraft.world.item.component.BlockTransformers;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.SlabType;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.neoforged.neoforge.registries.datamaps.builtin.NeoForgeDataMaps;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.network.chat.Component;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.attribute.AmbientSounds;
import net.minecraft.world.attribute.EnvironmentAttributes;
import net.minecraft.world.level.levelgen.presets.WorldPreset;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.InsideBlockEffectApplier;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.SaplingBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.feature.TreeFeature;
import net.minecraft.core.registries.BuiltInRegistries;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.registries.RegisterEvent;
import net.neoforged.neoforge.event.AddPackFindersEvent;
import net.minecraft.server.packs.FilePackResources;
import net.minecraft.server.packs.PathPackResources;
import net.minecraft.server.packs.PackLocationInfo;
import net.minecraft.server.packs.PackSelectionConfig;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.repository.Pack;
import net.minecraft.server.packs.repository.PackSource;

/** Development-only regression tests against actual NeoForge/Minecraft registries and blocks. */
@EventBusSubscriber(modid = ArduousFantasy.ID)
public final class ArduousGameTests {
    @SubscribeEvent
    public static void registerFunctions(RegisterEvent event) {
        event.register(BuiltInRegistries.TEST_FUNCTION.key(), registry -> {
            registry.register(Identifier.fromNamespaceAndPath(ArduousFantasy.ID, "wood_recipes"), ArduousGameTests::woodRecipes);
            registry.register(Identifier.fromNamespaceAndPath(ArduousFantasy.ID, "item_models"), ArduousGameTests::itemModels);
            registry.register(Identifier.fromNamespaceAndPath(ArduousFantasy.ID, "tree_registry"), ArduousGameTests::treeRegistry);
            registry.register(Identifier.fromNamespaceAndPath(ArduousFantasy.ID, "world_presets"), ArduousGameTests::worldPresets);
            registry.register(Identifier.fromNamespaceAndPath(ArduousFantasy.ID, "single_sapling_growth"), ArduousGameTests::singleSaplingGrowth);
            registry.register(Identifier.fromNamespaceAndPath(ArduousFantasy.ID, "giant_sapling_growth"), ArduousGameTests::giantSaplingGrowth);
            registry.register(Identifier.fromNamespaceAndPath(ArduousFantasy.ID, "natural_leaf_decay"), ArduousGameTests::naturalLeafDecay);
            registry.register(Identifier.fromNamespaceAndPath(ArduousFantasy.ID, "reactive_plants"), ArduousGameTests::reactivePlants);
        });
    }

    /**
     * GameTestServer enables packs in repository-discovery order. Ordinary file
     * packs precede NeoForge's mod_data in that order, so install the test pack
     * via a test-only repository source added AFTER mod_data. The real standalone
     * datapack is read unchanged, and production pack registration is untouched.
     */
    @SubscribeEvent
    public static void testAmbiencePack(AddPackFindersEvent event) {
        String path = System.getProperty("arduousfantasy.testAmbiencePath");
        if (path == null || event.getPackType() != PackType.SERVER_DATA || event.isTrusted()) return;
        Path file = Path.of(path);
        Pack.ResourcesSupplier resources = Files.isDirectory(file)
                ? new PathPackResources.PathResourcesSupplier(file)
                : new FilePackResources.FileResourcesSupplier(file);
        Pack pack = Pack.readMetaAndCreate(
                new PackLocationInfo("arduousfantasy_test_ambience", Component.literal("Arduous optional ambience test"), PackSource.DEFAULT, Optional.empty()),
                resources, PackType.SERVER_DATA, new PackSelectionConfig(false, Pack.Position.TOP, false));
        if (pack == null) throw new IllegalStateException("Invalid ambience test pack: " + path);
        event.addRepositorySource(consumer -> consumer.accept(pack));
    }

    private static void check(GameTestHelper helper, boolean condition, String message) {
        helper.assertTrue(condition, Component.literal(message));
    }

    private static Block block(String path) {
        return ArduousFantasy.CATALOG.get(path).get();
    }

    private static Item item(String path) {
        return ArduousFantasy.ITEM_CATALOG.get(path).get();
    }

    private static void checkCraft(GameTestHelper helper, CraftingInput input, String output, int count) {
        ServerLevel level = helper.getLevel();
        var recipe = level.recipeAccess().getRecipeFor(RecipeType.CRAFTING, input, level);
        check(helper, recipe.isPresent(), "Missing recipe for " + output);
        ItemStack stack = recipe.orElseThrow().value().assemble(input);
        check(helper, stack.is(item(output)) && stack.getCount() == count,
                "Wrong output for " + output + ": " + stack);
    }

    public static void woodRecipes(GameTestHelper helper) {
        if (FurnitureConfigTests.run(helper)) { helper.succeed(); return; }
        PlankRecipeTests.run(helper);
        TerrainTests.run(helper);
        TerrainTests.farmland(helper);
        TerrainTests.mechanics(helper);
        for (Catalog.Wood wood : Catalog.WOODS) {
            String w = wood.id();
            // 26.3 replaces tag-driven furnace fuels and the axe-strip ability.
            for (String suffix : List.of("_log", "_wood", "_root", "_branch", "_planks", "_stairs",
                    "_slab", "_fence", "_fence_gate", "_door", "_trapdoor", "_button", "_pressure_plate", "_sapling"))
                check(helper, item(w+suffix).getDefaultInstance().has(DataComponents.COOKING_FUEL),
                        "Missing cooking fuel for " + w+suffix);
            for (String suffix : List.of("_log", "_wood")) {
                Block source = block(w+suffix);
                var transforms = source.builtInRegistryHolder().getData(NeoForgeDataMaps.TRANSFORMABLES);
                check(helper, transforms != null && transforms.transformers().containsKey(BlockTransformers.AXE),
                        "Missing axe transformer for " + w+suffix);
                BlockPos pos = new BlockPos(2, 2, 2);
                helper.setBlock(pos, source.defaultBlockState().setValue(RotatedPillarBlock.AXIS, Direction.Axis.X));
                var transform = transforms.transformers().get(BlockTransformers.AXE);
                var stripped = transform.blockStateProvider().value().getOptionalState(helper.getLevel(), RandomSource.create(17), helper.absolutePos(pos));
                check(helper, stripped != null && stripped.is(block("stripped_"+w+suffix)) &&
                        stripped.getValue(RotatedPillarBlock.AXIS)==Direction.Axis.X, "Incorrect strip transformation "+w+suffix);
                helper.setBlock(pos, Blocks.AIR);
            }
            // Native loot tables retain exact slab/door counts after the codec migration.
            var level=helper.getLevel();
            BlockPos pos=helper.absolutePos(new BlockPos(2,2,2));
            var slab=block(w+"_slab").defaultBlockState().setValue(BlockStateProperties.SLAB_TYPE, SlabType.DOUBLE);
            var slabDrops=Block.getDrops(slab,level,pos,null);
            check(helper, slabDrops.stream().mapToInt(ItemStack::getCount).sum()==2 &&
                    slabDrops.stream().allMatch(drop -> drop.is(item(w+"_slab"))),"Wrong double slab loot "+w);
            var door=block(w+"_door").defaultBlockState();
            var lower=Block.getDrops(door.setValue(BlockStateProperties.DOUBLE_BLOCK_HALF,DoubleBlockHalf.LOWER),level,pos,null);
            var upper=Block.getDrops(door.setValue(BlockStateProperties.DOUBLE_BLOCK_HALF,DoubleBlockHalf.UPPER),level,pos,null);
            check(helper, lower.size()==1 && lower.getFirst().is(item(w+"_door")) && upper.isEmpty(),"Wrong door loot "+w);
            var leafDrops=Block.getDrops(block(w+"_leaves").defaultBlockState(),level,pos,null,null,new ItemStack(Items.SHEARS));
            check(helper, leafDrops.size()==1 && leafDrops.getFirst().is(item(w+"_leaves")),"Wrong sheared leaf loot "+w);
            for (String log : List.of(w + "_log", w + "_wood", "stripped_" + w + "_log",
                    "stripped_" + w + "_wood", w + "_root", w + "_branch")) {
                checkCraft(helper, CraftingInput.of(1, 1, List.of(new ItemStack(item(log)))), w + "_planks", 4);
            }
            List<ItemStack> pair = List.of(new ItemStack(item(w + "_log")), new ItemStack(item(w + "_log")));
            checkCraft(helper, CraftingInput.of(2, 1, pair), w + "_branch", 2);
            checkCraft(helper, CraftingInput.of(1, 2, pair), w + "_root", 2);
        }
        helper.succeed();
    }

    public static void itemModels(GameTestHelper helper) {
        check(helper, ArduousFantasy.ITEM_CATALOG.size() == 1180 && FantasyFurniture.WALLS.size() == 60, "Unexpected item catalogue size");
        for (var entry : ArduousFantasy.ITEM_CATALOG.entrySet()) {
            String id = entry.getKey();
            var stack = entry.getValue().get().getDefaultInstance();
            var expected = Identifier.fromNamespaceAndPath(ArduousFantasy.ID, id);
            check(helper, expected.equals(stack.get(DataComponents.ITEM_MODEL)),
                    "Incorrect item model component for " + id);
            var name = stack.get(DataComponents.ITEM_NAME);
            check(helper, name != null && name.getContents() instanceof TranslatableContents translated
                            && translated.getKey().equals("block." + ArduousFantasy.ID + "." + id),
                    "Incorrect translated item name for " + id);
            // Exercise the new 1.21.8 standard tooltip path (the same path used by
            // inventory and recipe viewers), without requiring a client viewer.
            Set<String> tooltipKeys = new HashSet<>();
            for (var line : stack.getTooltipLines(Item.TooltipContext.EMPTY, null, TooltipFlag.NORMAL)) {
                if (line.getContents() instanceof TranslatableContents key) {
                    boolean first = tooltipKeys.add(key.getKey());
                    if (key.getKey().startsWith("tooltip.arduousfantasy.") || key.getKey().startsWith("biome.arduousfantasy.")) {
                        check(helper, first, "Duplicate Arduous tooltip for " + id + ": " + key.getKey());
                        int expectedColor = key.getKey().equals("tooltip.arduousfantasy.mega_sapling")
                                ? 0x55FF55 : key.getKey().startsWith("biome.arduousfantasy.")
                                ? 0xAAAAAA : 0x00AAAA;
                        var color = line.getStyle().getColor();
                        check(helper, color != null && color.getValue() == expectedColor,
                                "Incorrect Arduous tooltip colour for " + id + ": " + key.getKey());
                    }
                }
            }
            var source = RecipeViewerHints.forItem(id);
            check(helper, tooltipKeys.contains("tooltip.arduousfantasy.mega_sapling")
                            == (Catalog.megaSapling(id) != null),
                    "Incorrect giant sapling tooltip for " + id);
            check(helper, tooltipKeys.contains("tooltip.arduousfantasy.default_sources")
                            == (!source.biomes().isEmpty() && !source.leafDrop()),
                    "Incorrect default-source tooltip for " + id);
            check(helper, tooltipKeys.contains("tooltip.arduousfantasy.leaf_sources")
                            == (!source.biomes().isEmpty() && source.leafDrop()),
                    "Incorrect leaf-source tooltip for " + id);
            for (String biome : source.biomes()) {
                check(helper, tooltipKeys.contains("biome.arduousfantasy." + biome),
                        "Missing biome-source tooltip for " + id + ": " + biome);
            }
        }
        for (var line : Items.OAK_LOG.getDefaultInstance().getTooltipLines(Item.TooltipContext.EMPTY, null, TooltipFlag.NORMAL)) {
            if (line.getContents() instanceof TranslatableContents key) {
                check(helper, !key.getKey().startsWith("tooltip.arduousfantasy.") && !key.getKey().startsWith("biome.arduousfantasy."),
                        "Unrelated vanilla item got an Arduous tooltip");
            }
        }
        helper.succeed();
    }

    public static void treeRegistry(GameTestHelper helper) {
        var registry = helper.getLevel().registryAccess().lookupOrThrow(Registries.FEATURE);
        Set<String> names = new HashSet<>();
        for (Catalog.Wood wood : Catalog.WOODS) {
            Set<String> forms = new HashSet<>(List.of(wood.id() + "_tree", wood.saplingTree()));
            if (wood.megaTree() != null) forms.add(wood.megaTree());
            for (String name : forms) {
                names.add(name);
                var configured = registry.get(ResourceKey.create(Registries.FEATURE, Identifier.fromNamespaceAndPath(ArduousFantasy.ID, name)));
                check(helper, configured.isPresent(), "Missing configured tree " + name);
                check(helper, configured.orElseThrow().value() instanceof TreeFeature,
                        "Invalid tree configuration " + name);
                TreeFeature tree = (TreeFeature) configured.orElseThrow().value();
                check(helper, tree.trunkProvider().value().getState(helper.getLevel(), RandomSource.create(1), BlockPos.ZERO).is(block(wood.id() + "_log")),
                        "Wrong trunk species in " + name);
                check(helper, tree.foliageProvider().value().getState(helper.getLevel(), RandomSource.create(1), BlockPos.ZERO).is(block(wood.id() + "_leaves")),
                        "Wrong leaf species in " + name);
                check(helper, tree.decorators().size() == 1 && tree.decorators().getFirst() instanceof CanopySupportDecorator,
                        "Missing canopy support in " + name);
            }
        }
        check(helper, names.size() == 37, "Expected 37 distinct configured trees, found " + names.size());
        helper.succeed();
    }

    public static void worldPresets(GameTestHelper helper) {
        var access = helper.getLevel().registryAccess();
        var biomes = access.lookupOrThrow(Registries.BIOME);
        var presets = access.lookupOrThrow(Registries.WORLD_PRESET);
        Set<ResourceKey<Biome>> registered = new HashSet<>();
        int ambientOverrides = 0;
        int particleBiomes = 0;
        for (var biome : biomes.listElements().toList()) {
            if (!biome.key().identifier().getNamespace().equals(ArduousFantasy.ID)) continue;
            registered.add(biome.key());
            var attributes = biome.value().getAttributes();
            check(helper, attributes.contains(EnvironmentAttributes.NATURAL_MOB_SPAWNS),
                    "Missing native spawn settings for " + biome.key().identifier());
            var spawnSettings=attributes.applyModifier(EnvironmentAttributes.NATURAL_MOB_SPAWNS, MobSpawnSettings.EMPTY);
            check(helper, !spawnSettings.getMobsToSpawn(MobCategory.MONSTER).isEmpty(),
                    "Missing natural monsters for " + biome.key().identifier());
            check(helper, attributes.contains(EnvironmentAttributes.FOG_COLOR)
                            && attributes.contains(EnvironmentAttributes.SKY_COLOR)
                            && attributes.contains(EnvironmentAttributes.WATER_FOG_COLOR),
                    "Missing custom atmosphere for " + biome.key().identifier());
            if (attributes.contains(EnvironmentAttributes.AMBIENT_PARTICLES)) {
                check(helper, !attributes.applyModifier(EnvironmentAttributes.AMBIENT_PARTICLES, List.of()).isEmpty(),
                        "Missing configured ambient particles for " + biome.key().identifier());
                particleBiomes++;
            }
            var ambience = attributes.applyModifier(EnvironmentAttributes.AMBIENT_SOUNDS, AmbientSounds.EMPTY);
            check(helper, ambience.mood().isPresent(), "Missing ambient mood setting for " + biome.key().identifier());
            var sound = ambience.loop().orElseThrow().value().location();
            if (sound.getNamespace().equals("arduousambient")) {
                check(helper, sound.getPath().equals("biome." + biome.key().identifier().getPath()),
                        "Incorrect optional biome ambience: " + sound);
                ambientOverrides++;
            } else {
                check(helper, sound.getNamespace().equals(ArduousFantasy.ID) && sound.getPath().startsWith("ambient."),
                        "Incorrect base ambience: " + sound);
            }
        }
        check(helper, particleBiomes == 27, "Wrong number of ambient particle biomes: " + particleBiomes);
        check(helper, registered.size() == 40, "Wrong registered fantasy biome count: " + registered.size());
        int expectedOverrides = System.getProperty("arduousfantasy.testAmbiencePath") != null ? 40 : 0;
        check(helper, ambientOverrides == expectedOverrides, "Expected " + expectedOverrides + " ambience overrides, found " + ambientOverrides);
        for (String name : List.of("mixed", "fantasy", "alien")) {
            ResourceKey<WorldPreset> key = ResourceKey.create(Registries.WORLD_PRESET,
                    Identifier.fromNamespaceAndPath(ArduousFantasy.ID, name));
            var generator = presets.getOrThrow(key).value().createWorldDimensions().overworld();
            // Force the real game's feature-order cycle validation for each preset.
            generator.validate();
            Set<ResourceKey<Biome>> possible = new HashSet<>();
            for (var biome : generator.getBiomeSource().possibleBiomes()) {
                possible.add(biome.unwrapKey().orElseThrow());
            }
            if (name.equals("fantasy")) {
                check(helper, possible.equals(registered), "Fantasy preset must use all and only 40 Arduous biomes");
            } else if (name.equals("alien")) {
                check(helper, possible.size() == 19 && registered.containsAll(possible),
                        "Alien preset must use exactly 19 Arduous biomes");
            } else {
                check(helper, possible.containsAll(registered) && possible.size() > registered.size(),
                        "Mixed preset must include all Arduous biomes plus vanilla biomes");
            }
        }
        com.mojang.logging.LogUtils.getLogger().info("Arduous preset validation: 40 fantasy biomes, all 3 presets, {} optional ambience overrides", ambientOverrides);
        helper.succeed();
    }

    private static void grow(GameTestHelper helper, String wood, boolean giant) {
        BlockPos base = new BlockPos(11, 2, 11);
        SaplingBlock sapling = (SaplingBlock) block(wood + "_sapling");
        BlockState ready = sapling.defaultBlockState().setValue(SaplingBlock.STAGE, 1);
        int width = giant ? 2 : 1;
        for (int x = 0; x < width; x++) {
            for (int z = 0; z < width; z++) {
                BlockPos location = base.offset(x, 0, z);
                helper.setBlock(location.below(), Blocks.DIRT);
                helper.setBlock(location, ready);
            }
        }
        ServerLevel level = helper.getLevel();
        sapling.advanceTree(level, helper.absolutePos(base), ready, RandomSource.create(42));
        for (int x = 0; x < width; x++) {
            for (int z = 0; z < width; z++) {
                helper.assertBlockPresent(block(wood + "_log"), base.offset(x, 0, z));
            }
        }
        int leaves = 0;
        for (BlockPos p : BlockPos.betweenClosed(new BlockPos(1, 2, 1), new BlockPos(22, 29, 22))) {
            BlockState state = helper.getBlockState(p);
            if (!state.is(block(wood + "_leaves"))) continue;
            leaves++;
            check(helper, !state.getValue(LeavesBlock.PERSISTENT), "Generated persistent leaf at " + p);
            check(helper, state.getValue(LeavesBlock.DISTANCE) <= 6, "Unsupported generated leaf at " + p);
        }
        check(helper, leaves > 0, "No canopy generated for " + wood);
    }

    public static void singleSaplingGrowth(GameTestHelper helper) {
        grow(helper, "ivorywood", false);
        helper.succeed();
    }

    public static void giantSaplingGrowth(GameTestHelper helper) {
        grow(helper, "luminwood", true);
        helper.succeed();
    }

    public static void naturalLeafDecay(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        BlockPos log = new BlockPos(5, 2, 5);
        BlockPos leaf = log.east();
        BlockPos playerLeaf = new BlockPos(12, 2, 12);
        Block leaves = block("luminwood_leaves");
        helper.setBlock(log, block("luminwood_log"));
        helper.setBlock(leaf, leaves.defaultBlockState().setValue(LeavesBlock.DISTANCE, 1));
        helper.setBlock(playerLeaf, leaves.defaultBlockState().setValue(LeavesBlock.PERSISTENT, true));
        // Explicitly exercise Minecraft's normal scheduled/random-tick paths,
        // without relying on the random tick rate or wall-clock time.
        helper.getBlockState(leaf).randomTick(level, helper.absolutePos(leaf), RandomSource.create(2));
        helper.assertBlockPresent(leaves, leaf);
        helper.setBlock(log, Blocks.AIR);
        helper.getBlockState(leaf).tick(level, helper.absolutePos(leaf), RandomSource.create(2));
        helper.assertBlockProperty(leaf, LeavesBlock.DISTANCE, 7);
        helper.getBlockState(leaf).randomTick(level, helper.absolutePos(leaf), RandomSource.create(2));
        helper.assertBlockPresent(Blocks.AIR, leaf);
        helper.getBlockState(playerLeaf).randomTick(level, helper.absolutePos(playerLeaf), RandomSource.create(2));
        helper.assertBlockPresent(leaves, playerLeaf);
        helper.succeed();
    }

    /** Covers the entity-inside callback without waiting for random ticks. */
    public static void reactivePlants(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        BlockPos pos = new BlockPos(6, 2, 6);
        var entity = helper.spawn(EntityTypes.PIG, new BlockPos(8, 2, 6));
        helper.setBlock(pos.below(), Blocks.DIRT);
        for (String id : List.of("luminescent_wilds_spiral", "luminescent_wilds_sporepod")) {
            helper.setBlock(pos, block(id));
            helper.assertBlockProperty(pos, FantasyPlantBlock.ACTIVE, false);
            helper.getBlockState(pos).entityInside(level, helper.absolutePos(pos), entity,
                    InsideBlockEffectApplier.NOOP, true);
            helper.assertBlockProperty(pos, FantasyPlantBlock.ACTIVE, true);
            helper.getBlockState(pos).tick(level, helper.absolutePos(pos), RandomSource.create(42));
            helper.assertBlockProperty(pos, FantasyPlantBlock.ACTIVE, false);
        }
        entity.discard();
        helper.succeed();
    }
}
