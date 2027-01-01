package com.arduous.fantasy;

import java.util.*;
import com.mojang.serialization.*;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.neoforge.common.ModConfigSpec;
import net.neoforged.neoforge.common.conditions.ICondition;
import net.neoforged.neoforge.registries.*;

public final class WoodCraftingConfig {
    private static final ModConfigSpec SPEC;
    private static final ModConfigSpec.BooleanValue MASTER;
    private static final Map<String, ModConfigSpec.BooleanValue> CATEGORIES = new LinkedHashMap<>();
    private static final ModConfigSpec.ConfigValue<List<? extends String>> DISABLED;
    static {
        var builder = new ModConfigSpec.Builder();
        builder.push("woodCrafting");
        MASTER = builder.comment("Enable configurable wood product recipes. Boats, chest boats, slabs, stairs and planks are never disabled. Existing blocks and Creative items remain available. Restart the server/game after changing.").define("enabled", true);
        for (String category : List.of("wood", "root", "branch", "tendril", "fence", "fence_gate", "door", "trapdoor", "button", "pressure_plate", "mosaic", "carved", "sign", "hanging_sign", "chest", "ladder"))
            CATEGORIES.put(category, builder.define(category, true));
        DISABLED = builder.comment("Optional exact item IDs to disable, e.g. arduousfantasy:luminwood_door. Excluded categories are unaffected.").defineListAllowEmpty("disabledVariants", List.<String>of(), () -> "arduousfantasy:luminwood_door", o -> o instanceof String);
        builder.pop();
        SPEC = builder.build();
    }

    private static final DeferredRegister<MapCodec<? extends ICondition>> CONDITIONS =
        DeferredRegister.create(NeoForgeRegistries.Keys.CONDITION_CODECS, ArduousFantasy.ID);
    static void register(IEventBus bus, ModContainer container) {
        CONDITIONS.register("wood_piece_enabled", () -> PieceCondition.CODEC);
        CONDITIONS.register(bus);
        container.registerConfig(ModConfig.Type.COMMON, SPEC, "arduousfantasy-woodcrafting.toml");
    }
    static boolean enabled(String category, String item) {
        var option = CATEGORIES.get(category);
        return option == null || (MASTER.get() && option.get() && !DISABLED.get().contains(item));
    }
    public record PieceCondition(String category, String item) implements ICondition {
        public static final MapCodec<PieceCondition> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.STRING.fieldOf("category").forGetter(PieceCondition::category),
            Codec.STRING.fieldOf("item").forGetter(PieceCondition::item)
        ).apply(i, PieceCondition::new));
        @Override public boolean test(IContext context) { return enabled(category, item); }
        @Override public MapCodec<? extends ICondition> codec() { return CODEC; }
    }
}
