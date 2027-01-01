package com.arduous.fantasy;

import net.minecraft.client.model.BoatModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.renderer.entity.BoatRenderer;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

@EventBusSubscriber(modid = ArduousFantasy.ID, value = Dist.CLIENT, bus = EventBusSubscriber.Bus.MOD)
public final class FantasyBoatClient {
    private static ModelLayerLocation layer(String wood, boolean chest) {
        return new ModelLayerLocation(ResourceLocation.fromNamespaceAndPath(ArduousFantasy.ID,
                (chest ? "chest_boat/" : "boat/") + wood), "main");
    }

    @SubscribeEvent
    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        for (Catalog.Wood wood : Catalog.WOODS) {
            event.registerLayerDefinition(layer(wood.id(), false), BoatModel::createBoatModel);
            event.registerLayerDefinition(layer(wood.id(), true), BoatModel::createChestBoatModel);
        }
    }

    @SubscribeEvent
    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        for (Catalog.Wood wood : Catalog.WOODS) {
            event.registerEntityRenderer(FantasyBoats.TYPES.get(wood.id() + "_boat").get(),
                    context -> new BoatRenderer(context, layer(wood.id(), false)));
            event.registerEntityRenderer(FantasyBoats.TYPES.get(wood.id() + "_chest_boat").get(),
                    context -> new BoatRenderer(context, layer(wood.id(), true)));
        }
    }
}
