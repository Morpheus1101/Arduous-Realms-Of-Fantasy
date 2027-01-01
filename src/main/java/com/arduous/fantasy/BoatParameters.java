package com.arduous.fantasy;

import java.util.function.Supplier;
import net.minecraft.world.entity.vehicle.Boat;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.neoforged.fml.common.asm.enumextension.EnumProxy;

/** Keep all suppliers lazy so vanilla bootstrap never reads mod registries early. */
public final class BoatParameters {
    private static EnumProxy<Boat.Type> type(String wood) {
        return new EnumProxy<>(Boat.Type.class,
                (Supplier<Block>) () -> ArduousFantasy.CATALOG.get(wood+"_planks").get(),
                "arduousfantasy:"+wood,
                (Supplier<Item>) () -> FantasyBoats.ITEMS.get(wood+"_boat").get(),
                (Supplier<Item>) () -> FantasyBoats.ITEMS.get(wood+"_chest_boat").get(),
                (Supplier<Item>) () -> Items.STICK, false);
    }
    public static final EnumProxy<Boat.Type> LUMINWOOD = type("luminwood");
    public static final EnumProxy<Boat.Type> SPIRITWOOD = type("spiritwood");
    public static final EnumProxy<Boat.Type> TITANWOOD = type("titanwood");
    public static final EnumProxy<Boat.Type> CRYSTALWOOD = type("crystalwood");
    public static final EnumProxy<Boat.Type> SHADOWTHORN = type("shadowthorn");
    public static final EnumProxy<Boat.Type> FROSTWOOD = type("frostwood");
    public static final EnumProxy<Boat.Type> EMBERWOOD = type("emberwood");
    public static final EnumProxy<Boat.Type> MOONWOOD = type("moonwood");
    public static final EnumProxy<Boat.Type> PRISMWOOD = type("prismwood");
    public static final EnumProxy<Boat.Type> DREAMWOOD = type("dreamwood");
    public static final EnumProxy<Boat.Type> ASTRALWOOD = type("astralwood");
    public static final EnumProxy<Boat.Type> MIREWOOD = type("mirewood");
    public static final EnumProxy<Boat.Type> OBSIDIANWOOD = type("obsidianwood");
    public static final EnumProxy<Boat.Type> EMERALDWOOD = type("emeraldwood");
    public static final EnumProxy<Boat.Type> SAPPHIREWOOD = type("sapphirewood");
    public static final EnumProxy<Boat.Type> WHISPERWOOD = type("whisperwood");
    public static final EnumProxy<Boat.Type> BLOODROOT = type("bloodroot");
    public static final EnumProxy<Boat.Type> GLASSWOOD = type("glasswood");
    public static final EnumProxy<Boat.Type> STORMWOOD = type("stormwood");
    public static final EnumProxy<Boat.Type> AZUREWOOD = type("azurewood");
    public static final EnumProxy<Boat.Type> OASISWOOD = type("oasiswood");
    public static final EnumProxy<Boat.Type> TWILIGHTWOOD = type("twilightwood");
    public static final EnumProxy<Boat.Type> SUNWOOD = type("sunwood");
    public static final EnumProxy<Boat.Type> IVORYWOOD = type("ivorywood");
    public static final EnumProxy<Boat.Type> ARCANEWOOD = type("arcanewood");
    public static final EnumProxy<Boat.Type> CLOUDWOOD = type("cloudwood");
    public static final EnumProxy<Boat.Type> OPALWOOD = type("opalwood");
    public static final EnumProxy<Boat.Type> VERDANTWOOD = type("verdantwood");
    public static final EnumProxy<Boat.Type> PHANTOMWOOD = type("phantomwood");
    public static final EnumProxy<Boat.Type> FUNGALWOOD = type("fungalwood");
}
