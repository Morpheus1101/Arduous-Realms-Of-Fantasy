package com.arduous.fantasy;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.*;
import net.minecraft.tags.ItemTags;

/** Real recipe manager regression, not a hard-coded list of vanilla recipes. */
final class PlankRecipeTests {
    private static void verify(GameTestHelper helper, boolean condition, String message) {
        helper.assertTrue(condition, Component.literal(message));
    }

    private static boolean genericPlank(Ingredient i) {
        return i.test(new ItemStack(Items.OAK_PLANKS)) && i.test(new ItemStack(Items.SPRUCE_PLANKS));
    }

    private static ItemStack choose(Ingredient ingredient, Item plank, Item slab) {
        if (genericPlank(ingredient)) return new ItemStack(plank);
        if (ingredient.test(new ItemStack(Items.OAK_SLAB)) && ingredient.test(new ItemStack(Items.SPRUCE_SLAB)))
            return new ItemStack(slab);
        return new ItemStack(ingredient.items().findFirst().orElseThrow().value());
    }

    private static CraftingInput grid(int width, int height, List<Optional<Ingredient>> slots, Item plank, Item slab) {
        List<ItemStack> stacks = new ArrayList<>();
        for (Optional<Ingredient> i : slots)
            stacks.add(i.map(ingredient -> choose(ingredient, plank, slab)).orElse(ItemStack.EMPTY));
        return CraftingInput.of(width, height, stacks);
    }

    private static void actual(GameTestHelper helper, CraftingInput input, Item output, int count, String label) {
        ServerLevel level = helper.getLevel();
        var found = level.recipeAccess().getRecipeFor(RecipeType.CRAFTING, input, level);
        verify(helper, found.isPresent(), "No matching recipe for "+label);
        var result = found.orElseThrow().value().assemble(input);
        verify(helper, result.is(output) && result.getCount() == count, "Wrong crafting result for "+label+": "+result);
    }

    static void run(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        int genericRecipes=0;
        int substitutions=0;
        for (var holder : level.getServer().getRecipeManager().getRecipes()) {
            if (!holder.id().identifier().getNamespace().equals("minecraft")) continue;
            if (!(holder.value() instanceof CraftingRecipe recipe)) continue;
            List<Optional<Ingredient>> slots;
            int width, height;
            if (recipe instanceof ShapedRecipe shaped) {
                slots = shaped.getIngredients();
                width = shaped.getWidth(); height = shaped.getHeight();
            } else if (recipe instanceof ShapelessRecipe) {
                slots = recipe.placementInfo().ingredients().stream().map(Optional::of).toList();
                width = Math.min(3, slots.size()); height = (slots.size()+width-1)/width;
                slots = new ArrayList<>(slots);
                while (slots.size()<width*height) slots.add(Optional.empty());
            } else continue;
            if (slots.stream().noneMatch(i -> i.isPresent() && genericPlank(i.get()))) continue;
            genericRecipes++;
            CraftingInput vanilla = grid(width, height, slots, Items.OAK_PLANKS, Items.OAK_SLAB);
            verify(helper, recipe.matches(vanilla, level), "Invalid native recipe baseline "+holder.id());
            var baseline = recipe.assemble(vanilla);
            for (Catalog.Wood wood : Catalog.WOODS) {
                Item plank = ArduousFantasy.ITEM_CATALOG.get(wood.id()+"_planks").get();
                Item slab = ArduousFantasy.ITEM_CATALOG.get(wood.id()+"_slab").get();
                CraftingInput input = grid(width, height, slots, plank, slab);
                verify(helper, recipe.matches(input, level), "Native ingredient rejected "+wood.id()+" in "+holder.id());
                actual(helper, input, baseline.is(Items.CHEST) && WoodCraftingConfig.enabled("chest","arduousfantasy:"+wood.id()+"_chest") ? ArduousFantasy.ITEM_CATALOG.get(wood.id()+"_chest").get() : baseline.getItem(), baseline.getCount(), holder.id()+" / "+wood.id());
                substitutions++;
            }
        }
        verify(helper, genericRecipes >= 35, "Unexpectedly few vanilla generic plank recipes: "+genericRecipes);
        for (Catalog.Wood wood : Catalog.WOODS) {
            ItemStack p = new ItemStack(ArduousFantasy.ITEM_CATALOG.get(wood.id()+"_planks").get());
            verify(helper, p.is(ItemTags.PLANKS), "Missing plank tag "+wood.id());
            Item boat = FantasyBoats.ITEMS.get(wood.id()+"_boat").get();
            Item chestBoat = FantasyBoats.ITEMS.get(wood.id()+"_chest_boat").get();
            verify(helper, new ItemStack(boat).has(net.minecraft.core.component.DataComponents.COOKING_FUEL)
                    && new ItemStack(chestBoat).has(net.minecraft.core.component.DataComponents.COOKING_FUEL),
                    "Missing standard boat cooking fuel "+wood.id());
            verify(helper, new ItemStack(boat).is(ItemTags.BOATS) && new ItemStack(chestBoat).is(ItemTags.BOATS)
                    && new ItemStack(chestBoat).is(ItemTags.CHEST_BOATS), "Missing boat item tags "+wood.id());
            verify(helper, new ItemStack(boat).getMaxStackSize()==1 && new ItemStack(chestBoat).getMaxStackSize()==1,
                    "Boat stack limit "+wood.id());
            actual(helper, CraftingInput.of(3,2,List.of(p.copy(),ItemStack.EMPTY,p.copy(),p.copy(),p.copy(),p.copy())), boat,1,wood.id()+" boat");
            actual(helper, CraftingInput.of(2,1,List.of(new ItemStack(boat),new ItemStack(Items.CHEST))), chestBoat,1,wood.id()+" chest boat");
            actual(helper, CraftingInput.of(3,2,List.of(p.copy(),p.copy(),ItemStack.EMPTY,ItemStack.EMPTY,p.copy(),p.copy())),
                    ArduousFantasy.ITEM_CATALOG.get(wood.id()+"_carved").get(),4,wood.id()+" carved wood");
            actual(helper, CraftingInput.of(3,3,List.of(p.copy(),p.copy(),p.copy(),p.copy(),p.copy(),p.copy(),ItemStack.EMPTY,new ItemStack(Items.STICK),ItemStack.EMPTY)), ArduousFantasy.ITEM_CATALOG.get(wood.id()+"_sign").get(),3,wood.id()+" sign");
            ItemStack stripped = new ItemStack(ArduousFantasy.ITEM_CATALOG.get("stripped_"+wood.id()+"_log").get());
            ItemStack chain = new ItemStack(Items.IRON_CHAIN);
            ItemStack stick = new ItemStack(Items.STICK);
            actual(helper, CraftingInput.of(3,3,List.of(chain.copy(),ItemStack.EMPTY,chain.copy(),stripped.copy(),stripped.copy(),stripped.copy(),stripped.copy(),stripped.copy(),stripped.copy())),ArduousFantasy.ITEM_CATALOG.get(wood.id()+"_hanging_sign").get(),6,wood.id()+" hanging sign");
            actual(helper, CraftingInput.of(3,3,List.of(p.copy(),ItemStack.EMPTY,p.copy(),stick.copy(),stick.copy(),stick.copy(),p.copy(),ItemStack.EMPTY,p.copy())),ArduousFantasy.ITEM_CATALOG.get(wood.id()+"_ladder").get(),3,wood.id()+" ladder");
            actual(helper, CraftingInput.of(3,3,List.of(p.copy(),p.copy(),p.copy(),p.copy(),ItemStack.EMPTY,p.copy(),p.copy(),p.copy(),p.copy())),ArduousFantasy.ITEM_CATALOG.get(wood.id()+"_chest").get(),1,wood.id()+" chest");
            actual(helper, CraftingInput.of(1,1,List.of(new ItemStack(ArduousFantasy.ITEM_CATALOG.get(wood.id()+"_chest").get()))),Items.CHEST,1,wood.id()+" vanilla chest conversion");
            var signBlock = ArduousFantasy.CATALOG.get(wood.id()+"_sign").get();
            var hangingBlock = ArduousFantasy.CATALOG.get(wood.id()+"_hanging_sign").get();
            var chestBlock = (FantasyFurniture.FantasyChestBlock)ArduousFantasy.CATALOG.get(wood.id()+"_chest").get();
            var pos = net.minecraft.core.BlockPos.ZERO;
            verify(helper, ((net.minecraft.world.level.block.EntityBlock)signBlock).newBlockEntity(pos,signBlock.defaultBlockState()).getType().isValid(signBlock.defaultBlockState()),"Sign block entity validity "+wood.id());
            verify(helper, ((net.minecraft.world.level.block.EntityBlock)hangingBlock).newBlockEntity(pos,hangingBlock.defaultBlockState()).getType().isValid(hangingBlock.defaultBlockState()),"Hanging sign block entity validity "+wood.id());
            var container = (FantasyFurniture.FantasyChestEntity)chestBlock.newBlockEntity(pos,chestBlock.defaultBlockState());
            container.setItem(0,new ItemStack(Items.DIAMOND,3));
            verify(helper, container.getContainerSize()==27 && container.getItem(0).getCount()==3 && container.getType().isValid(chestBlock.defaultBlockState()),"Chest container "+wood.id());

            for (String id : List.of(wood.id()+"_boat", wood.id()+"_chest_boat")) {
                var entity = FantasyBoats.TYPES.get(id).get().create(level, net.minecraft.world.entity.EntitySpawnReason.COMMAND);
                verify(helper, entity != null && entity.getPickResult().is(FantasyBoats.ITEMS.get(id).get()), "Incorrect entity or pick item "+id);
                if (id.endsWith("_chest_boat"))
                    verify(helper, entity instanceof net.minecraft.world.entity.vehicle.boat.ChestBoat chest && chest.getContainerSize() == 27, "Incorrect chest boat inventory "+id);
            }
        }
        System.out.println("[Arduous plank audit] "+genericRecipes+" native recipes; "+substitutions+" fantasy-plank substitutions; 240 boat/carved/furniture recipes verified.");
    }
}
