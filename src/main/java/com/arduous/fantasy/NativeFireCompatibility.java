package com.arduous.fantasy;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.FireBlock;
import net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent;

final class NativeFireCompatibility {
    private NativeFireCompatibility() {}
    static void setup(FMLCommonSetupEvent event) {
        event.enqueueWork(() -> {
            for (Catalog.Wood wood : Catalog.WOODS) {
                String n=wood.id();
                for (String id : new String[]{n+"_log", n+"_wood", "stripped_"+n+"_log", "stripped_"+n+"_wood", n+"_root", n+"_branch"}) register(id,5,5);
                for (String suffix : new String[]{"planks","stairs","slab","fence","fence_gate","door","trapdoor","button","pressure_plate","mosaic","carved"}) register(n+"_"+suffix,5,20);
                register(n+"_leaves",30,60);
                register(n+"_tendril",15,100);
            }
            for (Catalog.Plant plant : Catalog.PLANTS) if (!plant.kind().equals("aquatic")) register(plant.id(),60,100);
        });
    }
    private static void register(String id,int ignite,int burn) {
        Block block=ArduousFantasy.CATALOG.get(id).get();
        FireBlock fire=(FireBlock)Blocks.FIRE;
        // These two native versions expose fire queries but not the registration method.
        // Their NeoForge successors use the same fire odds registry as a data map.
        try {
            var method = net.neoforged.fml.util.ObfuscationReflectionHelper.findMethod(FireBlock.class, "setFlammable", Block.class, int.class, int.class);
            method.invoke(fire, block, ignite, burn);
        } catch (ReflectiveOperationException ex) {
            throw new IllegalStateException("Cannot register native flammability for " + id, ex);
        }
    }
}
