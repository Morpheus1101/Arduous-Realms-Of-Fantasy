package com.arduous.fantasy;

import java.util.LinkedHashMap;
import java.util.Map;
import net.minecraft.core.dispenser.BoatDispenseItemBehavior;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.vehicle.boat.Boat;
import net.minecraft.world.entity.vehicle.boat.ChestBoat;
import net.minecraft.world.entity.vehicle.boat.AbstractBoat;
import net.minecraft.world.item.BoatItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.DispenserBlock;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

final class FantasyBoats {
    static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(Registries.ENTITY_TYPE, ArduousFantasy.ID);
    static final Map<String, DeferredHolder<EntityType<?>, EntityType<? extends AbstractBoat>>> TYPES = new LinkedHashMap<>();
    static final Map<String, DeferredItem<BoatItem>> ITEMS = new LinkedHashMap<>();

    static void register(IEventBus bus) {
        for (Catalog.Wood wood : Catalog.WOODS) {
            String id = wood.id() + "_boat";
            String chestId = wood.id() + "_chest_boat";
            var boat = ENTITIES.<EntityType<? extends AbstractBoat>>register(id, () ->
                EntityType.Builder.<Boat>of((type, level) -> new Boat(type, level, () -> ITEMS.get(id).get()), MobCategory.MISC)
                    .noLootTable().sized(1.375F, 0.5625F).eyeHeight(0.5625F).clientTrackingRange(10)
                    .build(ResourceKey.create(Registries.ENTITY_TYPE, Identifier.fromNamespaceAndPath(ArduousFantasy.ID, id))));
            var chest = ENTITIES.<EntityType<? extends AbstractBoat>>register(chestId, () ->
                EntityType.Builder.<ChestBoat>of((type, level) -> new ChestBoat(type, level, () -> ITEMS.get(chestId).get()), MobCategory.MISC)
                    .noLootTable().sized(1.375F, 0.5625F).eyeHeight(0.5625F).clientTrackingRange(10)
                    .build(ResourceKey.create(Registries.ENTITY_TYPE, Identifier.fromNamespaceAndPath(ArduousFantasy.ID, chestId))));
            TYPES.put(id, boat);
            TYPES.put(chestId, chest);
            ITEMS.put(id, ArduousFantasy.ITEMS.register(id, () -> new BoatItem(boat.get(), properties(id))));
            ITEMS.put(chestId, ArduousFantasy.ITEMS.register(chestId, () -> new BoatItem(chest.get(), properties(chestId))));
        }
        ENTITIES.register(bus);
        bus.addListener(FantasyBoats::setup);
    }

    private static Item.Properties properties(String id) {
        return new Item.Properties().cookingFuel(net.minecraft.world.level.storage.loot.providers.number.ints.ContextIntProviders.COOKING_TIME_BOATS).stacksTo(1).setId(ResourceKey.create(Registries.ITEM, Identifier.fromNamespaceAndPath(ArduousFantasy.ID, id)));
    }

    private static void setup(FMLCommonSetupEvent event) {
        event.enqueueWork(() -> TYPES.forEach((id, type) -> DispenserBlock.registerBehavior(ITEMS.get(id).get(),
                new BoatDispenseItemBehavior(type.get()))));
    }
}
