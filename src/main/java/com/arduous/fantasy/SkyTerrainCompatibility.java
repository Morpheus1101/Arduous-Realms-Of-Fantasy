package com.arduous.fantasy;

import com.mojang.logging.LogUtils;
import java.lang.reflect.Constructor;
import java.lang.reflect.Method;
import java.util.Set;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.SlabType;
import net.neoforged.fml.ModList;
import net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent;

/** Optional Sky API v1 integrations. No linked classes or mandatory mod dependency. */
final class SkyTerrainCompatibility {
    private static final org.slf4j.Logger LOGGER = LogUtils.getLogger();
    private static BlockState state(String id) {
        return ArduousFantasy.CATALOG.get(id).get().defaultBlockState();
    }
    static void setup(FMLCommonSetupEvent event) {
        event.enqueueWork(() -> {
            if (ModList.get().isLoaded("skysgrassslabs")) registerGrass();
            if (ModList.get().isLoaded("skysterrainsmoother")) registerTerrain();
        });
    }
    private static void registerGrass() {
        try {
            Class<?> api = Class.forName("zone.moddev.mc.skysgrassslabs.api.GrassSlabsApi");
            if (api.getField("VERSION").getInt(null) != 1) throw new IllegalStateException("Unsupported Grass Slabs API");
            Method forms = api.getMethod("registerGrassForm", BlockState.class, BlockState.class);
            Method support = api.getMethod("registerGrassSupport", BlockState.class, BlockState.class);
            for (String biome : TerrainCatalog.BIOMES) {
                BlockState fullGrass = state(biome+"_grass_block"), fullDirt = state(biome+"_dirt");
                forms.invoke(null, fullDirt, fullGrass);
                support.invoke(null, fullGrass, fullDirt);
                for (SlabType type : SlabType.values()) {
                    for (boolean wet : new boolean[]{false,true}) {
                        if (wet && type == SlabType.DOUBLE) continue;
                        BlockState grass = state(biome+"_grass_slab").setValue(SlabBlock.TYPE,type).setValue(SlabBlock.WATERLOGGED,wet);
                        BlockState dirt = state(biome+"_dirt_slab").setValue(SlabBlock.TYPE,type).setValue(SlabBlock.WATERLOGGED,wet);
                        forms.invoke(null,dirt,grass);
                    }
                }
            }
            LOGGER.info("Arduous terrain: registered 35 biome grass families with Sky's Grass Slabs API v1");
        } catch (ReflectiveOperationException | LinkageError | RuntimeException ex) {
            LOGGER.warn("Arduous terrain: Sky's Grass Slabs API integration unavailable; native biome materials retained", ex);
        }
    }
    @SuppressWarnings({"rawtypes","unchecked"})
    private static void registerTerrain() {
        try {
            Class<?> api = Class.forName("zone.moddev.mc.skysterrainsmoother.api.TerrainSmoothingApi");
            if (api.getField("VERSION").getInt(null) != 1) throw new IllegalStateException("Unsupported Terrain Smoother API");
            Class<?> material = Class.forName("zone.moddev.mc.skysterrainsmoother.api.TerrainMaterial");
            Method register = api.getMethod("registerMaterial",material);
            Constructor<?> constructor;
            Class<?> groups;
            try {
                groups = Class.forName("zone.moddev.mc.skysterrainsmoother.api.MaterialGroup");
                constructor = material.getConstructor(ResourceLocation.class,Set.class,BlockState.class,BlockState[].class,BlockState[].class,boolean.class,BlockState.class,groups);
            } catch (ClassNotFoundException | NoSuchMethodException ex) {
                groups = null;
                constructor = material.getConstructor(ResourceLocation.class,Set.class,BlockState.class,BlockState[].class,BlockState[].class,boolean.class,BlockState.class);
            }
            int count = 0;
            for (String biome : TerrainCatalog.ALL_BIOMES) {
                String source = biome+"_stone";
                registerMapping(register, constructor, groups, source, biome+"_stone_slab", false, null, "STONE");
                count++;
            }
            for (String biome : TerrainCatalog.BIOMES) {
                registerMapping(register, constructor, groups, biome+"_dirt", biome+"_dirt_slab", false, null, "SOIL");
                registerMapping(register, constructor, groups, biome+"_grass_block", biome+"_grass_slab", true, state(biome+"_dirt"), "SOIL");
                count += 2;
            }
            LOGGER.info("Arduous terrain: registered {} exact palette-preserving materials with Sky's Terrain Smoother API v1", count);
        } catch (ReflectiveOperationException | LinkageError | RuntimeException ex) {
            LOGGER.warn("Arduous terrain: Sky's Terrain Smoother API integration unavailable; native biome materials retained", ex);
        }
    }
    @SuppressWarnings({"rawtypes","unchecked"})
    private static void registerMapping(Method register, Constructor<?> constructor, Class<?> groups, String source,
                                        String slab, boolean grass, BlockState support, String group) throws ReflectiveOperationException {
        Object[] common = {ResourceLocation.fromNamespaceAndPath(ArduousFantasy.ID,source),Set.of(state(source)),
                state(slab).setValue(SlabBlock.TYPE,SlabType.BOTTOM).setValue(SlabBlock.WATERLOGGED,false),null,null,grass,support};
        Object mapping;
        if (groups != null) {
            Object[] args = java.util.Arrays.copyOf(common,8);
            args[7] = Enum.valueOf((Class)groups,group);
            mapping = constructor.newInstance(args);
        } else mapping = constructor.newInstance(common);
        register.invoke(null,mapping);
    }
}
