package com.arduous.fantasy;
import java.util.*;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.core.BlockPos;

final class FurnitureConfigTests {
    static void verify(GameTestHelper h, boolean condition, String message) { h.assertTrue(condition, message); }
    static boolean run(GameTestHelper helper) {
        Set<String> ids = new HashSet<>();
        for(var holder: helper.getLevel().getServer().getRecipeManager().getRecipes()) {
            var id = holder.id().location();
            if(id.getNamespace().equals(ArduousFantasy.ID)) ids.add(id.getPath());
        }
        int active=0, disabled=0;
        for(var wood: Catalog.WOODS) {
            String n = wood.id();
            for(String suffix: List.of("wood","root","branch","tendril","fence","fence_gate","door","trapdoor","button","pressure_plate","mosaic","carved","sign","hanging_sign","chest","ladder")) {
                String id=n+"_"+suffix;
                String recipe= suffix.equals("chest") || suffix.equals("sign") ? "0_furniture_"+suffix+"_"+n : id;
                boolean expected=WoodCraftingConfig.enabled(suffix,ArduousFantasy.ID+":"+id);
                verify(helper,ids.contains(recipe)==expected,"Config recipe state "+recipe);
                verify(helper,ArduousFantasy.ITEM_CATALOG.get(id).get().asItem()!=Items.AIR,"Item removed "+id);
                if(expected) active++; else disabled++;
            }
            for(String excluded:List.of("boat","chest_boat","slab","stairs","planks")) {
                verify(helper,ids.contains(n+"_"+excluded),"Excluded recipe removed "+n+"_"+excluded);
            }
            // Disabled recipes must not invalidate old storage or signs.
            var chest=(FantasyFurniture.FantasyChestBlock)ArduousFantasy.CATALOG.get(n+"_chest").get();
            var inventory=(FantasyFurniture.FantasyChestEntity)chest.newBlockEntity(BlockPos.ZERO,chest.defaultBlockState());
            inventory.setItem(0,new ItemStack(Items.DIAMOND,4));
            verify(helper,inventory.getContainerSize()==27 && inventory.getItem(0).getCount()==4,"Existing chest no longer works");
            for(String suffix:List.of("wall_sign","wall_hanging_sign")) verify(helper,FantasyFurniture.WALLS.get(n+"_"+suffix).get()!=net.minecraft.world.level.block.Blocks.AIR,"Wall block removed");
        }
        var level=helper.getLevel();
        var pos=helper.absolutePos(new BlockPos(2,2,2));
        var chest=(FantasyFurniture.FantasyChestBlock)ArduousFantasy.CATALOG.get("luminwood_chest").get();
        var base=chest.defaultBlockState().setValue(net.minecraft.world.level.block.ChestBlock.FACING,net.minecraft.core.Direction.NORTH);
        level.setBlockAndUpdate(pos,base);
        var handler=level.getCapability(net.neoforged.neoforge.capabilities.Capabilities.ItemHandler.BLOCK,pos,net.minecraft.core.Direction.DOWN);
        verify(helper,handler!=null && handler.getSlots()==27,"Single chest automation unavailable");
        var second=pos.east();
        level.setBlockAndUpdate(second,base.setValue(net.minecraft.world.level.block.ChestBlock.TYPE,net.minecraft.world.level.block.state.properties.ChestType.RIGHT));
        level.setBlockAndUpdate(pos,base.setValue(net.minecraft.world.level.block.ChestBlock.TYPE,net.minecraft.world.level.block.state.properties.ChestType.LEFT));
        var combined=level.getCapability(net.neoforged.neoforge.capabilities.Capabilities.ItemHandler.BLOCK,pos,net.minecraft.core.Direction.DOWN);
        verify(helper,combined!=null && combined.getSlots()==54,"Double chest automation unavailable");
        level.setBlockAndUpdate(pos,net.minecraft.world.level.block.Blocks.AIR.defaultBlockState());
        level.setBlockAndUpdate(second,net.minecraft.world.level.block.Blocks.AIR.defaultBlockState());
        System.out.println("[Arduous wood configuration audit] "+active+" enabled recipes; "+disabled+" disabled recipes; 150 excluded recipes retained; all 30 chest inventories valid; 27/54-slot automation passed.");
        return disabled>0;
    }
}
