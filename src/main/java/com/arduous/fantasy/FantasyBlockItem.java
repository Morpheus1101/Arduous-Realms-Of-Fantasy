package com.arduous.fantasy;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.block.Block;

/**
 * Standard item tooltip shared by Minecraft and recipe viewers. No client-only
 * classes, recipe-viewer dependencies, per-hover registry scans or fake recipes.
 */
final class FantasyBlockItem extends BlockItem {
    private final List<Component> sourceTooltip;

    static BlockItem create(String id, Block block, Item.Properties properties) {
        var source = RecipeViewerHints.forItem(id);
        var giant = Catalog.megaSapling(id);
        if (source.biomes().isEmpty() && giant == null) {
            return new BlockItem(block, properties);
        }
        return new FantasyBlockItem(block, properties, source, giant);
    }

    private FantasyBlockItem(Block block, Item.Properties properties, RecipeViewerHints.Source source,
                             Catalog.Wood giant) {
        super(block, properties);
        var lines = new ArrayList<Component>(source.biomes().size() + 2);
        if (giant != null) {
            lines.add(Component.translatable("tooltip.arduousfantasy.mega_sapling",
                    giant.megaMinHeight(), giant.megaMaxHeight()).withStyle(ChatFormatting.GREEN));
        }
        if (!source.biomes().isEmpty()) {
            lines.add(Component.translatable(source.leafDrop()
                    ? "tooltip.arduousfantasy.leaf_sources"
                    : "tooltip.arduousfantasy.default_sources").withStyle(ChatFormatting.DARK_AQUA));
            for (String biome : source.biomes()) {
                lines.add(Component.translatable("biome.arduousfantasy." + biome).withStyle(ChatFormatting.GRAY));
            }
        }
        sourceTooltip = List.copyOf(lines);
    }

    @Override
    public void appendHoverText(ItemStack stack, Item.TooltipContext context,
                                List<Component> tooltip, TooltipFlag flag) {
        super.appendHoverText(stack, context, tooltip, flag);
        tooltip.addAll(sourceTooltip);
    }
}
