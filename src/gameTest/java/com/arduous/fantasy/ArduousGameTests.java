package com.arduous.fantasy;

import java.util.HashSet;
import java.util.List;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.SaplingBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.feature.configurations.TreeConfiguration;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

/** Development-only regression tests against actual NeoForge/Minecraft registries and blocks. */
@GameTestHolder(ArduousFantasy.ID)
@PrefixGameTestTemplate(false)
public final class ArduousGameTests {
    private static Block block(String path) {
        return ArduousFantasy.CATALOG.get(path).get();
    }

    private static Item item(String path) {
        return ArduousFantasy.ITEM_CATALOG.get(path).get();
    }

    private static void checkCraft(GameTestHelper helper, CraftingInput input, String output, int count) {
        ServerLevel level = helper.getLevel();
        var recipe = level.getRecipeManager().getRecipeFor(RecipeType.CRAFTING, input, level);
        helper.assertTrue(recipe.isPresent(), "Missing recipe for " + output);
        ItemStack stack = recipe.orElseThrow().value().assemble(input, level.registryAccess());
        helper.assertTrue(stack.is(item(output)) && stack.getCount() == count,
                "Wrong output for " + output + ": " + stack);
    }

    @GameTest(template = "test_arena", timeoutTicks = 400)
    public static void woodRecipes(GameTestHelper helper) {
        if (FurnitureConfigTests.run(helper)) { helper.succeed(); return; }
        PlankRecipeTests.run(helper);
        TerrainTests.run(helper);
        TerrainTests.farmland(helper);
        TerrainTests.mechanics(helper);
        for (Catalog.Wood wood : Catalog.WOODS) {
            String w = wood.id();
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

    @GameTest(template = "test_arena")
    public static void treeRegistry(GameTestHelper helper) {
        var registry = helper.getLevel().registryAccess().registryOrThrow(Registries.CONFIGURED_FEATURE);
        Set<String> names = new HashSet<>();
        for (Catalog.Wood wood : Catalog.WOODS) {
            Set<String> forms = new HashSet<>(List.of(wood.id() + "_tree", wood.saplingTree()));
            if (wood.megaTree() != null) forms.add(wood.megaTree());
            for (String name : forms) {
                names.add(name);
                var configured = registry.getOptional(ResourceLocation.fromNamespaceAndPath(ArduousFantasy.ID, name));
                helper.assertTrue(configured.isPresent(), "Missing configured tree " + name);
                helper.assertTrue(configured.orElseThrow().config() instanceof TreeConfiguration,
                        "Invalid tree configuration " + name);
                TreeConfiguration tree = (TreeConfiguration) configured.orElseThrow().config();
                helper.assertTrue(tree.trunkProvider.getState(RandomSource.create(1), BlockPos.ZERO).is(block(wood.id() + "_log")),
                        "Wrong trunk species in " + name);
                helper.assertTrue(tree.foliageProvider.getState(RandomSource.create(1), BlockPos.ZERO).is(block(wood.id() + "_leaves")),
                        "Wrong leaf species in " + name);
                helper.assertTrue(tree.decorators.size() == 1 && tree.decorators.getFirst() instanceof CanopySupportDecorator,
                        "Missing canopy support in " + name);
            }
        }
        helper.assertTrue(names.size() == 37, "Expected 37 distinct configured trees, found " + names.size());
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
            helper.assertTrue(!state.getValue(LeavesBlock.PERSISTENT), "Generated persistent leaf at " + p);
            helper.assertTrue(state.getValue(LeavesBlock.DISTANCE) <= 6, "Unsupported generated leaf at " + p);
        }
        helper.assertTrue(leaves > 0, "No canopy generated for " + wood);
    }

    @GameTest(template = "test_arena", timeoutTicks = 120)
    public static void singleSaplingGrowth(GameTestHelper helper) {
        grow(helper, "ivorywood", false);
        helper.succeed();
    }

    @GameTest(template = "test_arena", timeoutTicks = 120)
    public static void giantSaplingGrowth(GameTestHelper helper) {
        grow(helper, "luminwood", true);
        helper.succeed();
    }

    @GameTest(template = "test_arena")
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
}
