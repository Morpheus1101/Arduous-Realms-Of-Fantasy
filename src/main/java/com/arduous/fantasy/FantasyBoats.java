package com.arduous.fantasy;

import java.util.LinkedHashMap;
import java.util.Map;
import net.minecraft.core.dispenser.BoatDispenseItemBehavior;
import net.minecraft.world.entity.vehicle.Boat;
import net.minecraft.world.item.BoatItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.DispenserBlock;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent;
import net.neoforged.neoforge.registries.DeferredItem;

final class FantasyBoats {
    static final Map<String, DeferredItem<BoatItem>> ITEMS = new LinkedHashMap<>();
    static Boat.Type type(String wood) {
        return Boat.Type.valueOf("ARDUOUSFANTASY_" + wood.toUpperCase(java.util.Locale.ROOT));
    }
    static void register(IEventBus bus) {
        for (Catalog.Wood wood : Catalog.WOODS) {
            String id = wood.id();
            ITEMS.put(id+"_boat", ArduousFantasy.ITEMS.register(id+"_boat", () -> new BoatItem(false, type(id), new Item.Properties().stacksTo(1))));
            ITEMS.put(id+"_chest_boat", ArduousFantasy.ITEMS.register(id+"_chest_boat", () -> new BoatItem(true, type(id), new Item.Properties().stacksTo(1))));
        }
        bus.addListener(FantasyBoats::setup);
    }
    private static void setup(FMLCommonSetupEvent event) {
        event.enqueueWork(() -> {
            for (Catalog.Wood wood : Catalog.WOODS) {
                String id = wood.id();
                DispenserBlock.registerBehavior(ITEMS.get(id+"_boat").get(), new BoatDispenseItemBehavior(type(id), false));
                DispenserBlock.registerBehavior(ITEMS.get(id+"_chest_boat").get(), new BoatDispenseItemBehavior(type(id), true));
            }
        });
    }
}
