package com.arduous.fantasy;
import net.minecraft.client.renderer.Sheets;
import net.minecraft.client.renderer.blockentity.*;
import net.minecraft.client.renderer.blockentity.state.ChestRenderState;
import net.minecraft.client.resources.model.Material;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.state.properties.ChestType;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

@EventBusSubscriber(modid = ArduousFantasy.ID, value = Dist.CLIENT)
public final class FantasyFurnitureClient {
    @SubscribeEvent public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerBlockEntityRenderer(FantasyFurniture.CHEST.get(), Renderer::new);
    }
    private static String suffix(ChestType type) {
        return type == ChestType.SINGLE ? "" : type == ChestType.LEFT ? "_left" : "_right";
    }
    static final class Renderer extends ChestRenderer<FantasyFurniture.FantasyChestEntity> {
        Renderer(BlockEntityRendererProvider.Context context) { super(context); }
        @Override protected Material getCustomMaterial(FantasyFurniture.FantasyChestEntity entity, ChestRenderState state) { return new Material(Sheets.CHEST_SHEET, ResourceLocation.fromNamespaceAndPath(ArduousFantasy.ID,"entity/chest/"+entity.wood()+suffix(state.type))); }
    }
}
