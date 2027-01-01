package com.arduous.fantasy;

import java.util.*;
import java.util.function.Function;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.*;
import net.minecraft.world.level.storage.loot.providers.number.ints.ContextIntProviders;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.entity.*;
import net.minecraft.world.level.block.state.*;
import net.minecraft.world.level.block.state.properties.*;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.BlockEntityTypeAddBlocksEvent;
import net.neoforged.neoforge.registries.*;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;
import net.neoforged.neoforge.transfer.CombinedResourceHandler;
import net.neoforged.neoforge.transfer.ResourceHandler;
import net.neoforged.neoforge.transfer.item.ItemResource;
import net.neoforged.neoforge.transfer.item.VanillaContainerWrapper;


final class FantasyFurniture {
    static final Map<String, DeferredBlock<Block>> WALLS = new LinkedHashMap<>();
    static final Map<String, WoodType> WOODS = new LinkedHashMap<>();
    private static final List<DeferredBlock<Block>> CHESTS = new ArrayList<>();
    private static final List<DeferredBlock<Block>> SIGNS = new ArrayList<>(), HANGING = new ArrayList<>();
    private static final DeferredRegister<BlockEntityType<?>> TYPES =
        DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, ArduousFantasy.ID);
    static final DeferredHolder<BlockEntityType<?>, BlockEntityType<FantasyChestEntity>> CHEST =
        TYPES.register("fantasy_chest", () -> new BlockEntityType<>(FantasyChestEntity::new, chests()));
    private static Block[] chests() { return CHESTS.stream().map(DeferredBlock::get).toArray(Block[]::new); }
    static BlockEntityType<? extends ChestBlockEntity> chestType() { return CHEST.get(); }
    private static BlockBehaviour.Properties props(float strength, SoundType sound) {
        return BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(strength).sound(sound).ignitedByLava().noOcclusion();
    }
    private static DeferredBlock<Block> block(String id, Function<BlockBehaviour.Properties, Block> factory, BlockBehaviour.Properties props, boolean wall) {
        DeferredBlock<Block> b = ArduousFantasy.BLOCKS.registerBlock(id, factory, () -> props);
        (wall ? WALLS : ArduousFantasy.CATALOG).put(id,b);
        return b;
    }
    private static void item(String id, Function<Item.Properties, BlockItem> factory) {
        ArduousFantasy.ITEM_CATALOG.put(id, ArduousFantasy.ITEMS.registerItem(id, p -> factory.apply(p.useBlockDescriptionPrefix())));
    }
    static void register(IEventBus bus) {
        for (var w : Catalog.WOODS) {
            String n = w.id();
            WoodType type = WoodType.register(new WoodType(ArduousFantasy.ID+":"+n, BlockSetType.OAK));
            WOODS.put(n,type);
            var sign = block(n+"_sign", p -> new StandingSignBlock(type,p),props(1,SoundType.WOOD).noCollision(),false);
            var wall = block(n+"_wall_sign", p -> new WallSignBlock(type,p),props(1,SoundType.WOOD).noCollision(),true);
            var hanging = block(n+"_hanging_sign", p -> new CeilingHangingSignBlock(type,p),props(1,SoundType.WOOD).noCollision(),false);
            var wallHanging = block(n+"_wall_hanging_sign", p -> new WallHangingSignBlock(type,p),props(1,SoundType.WOOD).noCollision(),true);
            SIGNS.add(sign); SIGNS.add(wall); HANGING.add(hanging); HANGING.add(wallHanging);
            item(n+"_sign", p -> new StandingAndWallBlockItem(sign.get(), wall.get(), Direction.DOWN, p.stacksTo(16).signText().cookingFuel(ContextIntProviders.COOKING_TIME_WOOD_ITEMS_LARGE)));
            item(n+"_hanging_sign", p -> new HangingSignItem(hanging.get(), wallHanging.get(), p.stacksTo(16).signText().cookingFuel(ContextIntProviders.COOKING_TIME_HANGING_SIGNS)));
            var chest = block(n+"_chest", p -> new FantasyChestBlock(n,p), props(2.5f,SoundType.WOOD),false);
            CHESTS.add(chest);
            item(n+"_chest", p -> new BlockItem(chest.get(),p.component(net.minecraft.core.component.DataComponents.CONTAINER,net.minecraft.world.item.component.ItemContainerContents.EMPTY).cookingFuel(ContextIntProviders.COOKING_TIME_WOOD_BLOCKS)));
            var ladder = block(n+"_ladder", LadderBlock::new,props(.4f,SoundType.LADDER),false);
            item(n+"_ladder", p -> new BlockItem(ladder.get(),p.cookingFuel(ContextIntProviders.COOKING_TIME_WOOD_BLOCKS)));
        }
        TYPES.register(bus);
        bus.addListener(FantasyFurniture::extendSignTypes);
        bus.addListener(FantasyFurniture::registerCapabilities);
    }
    private static void registerCapabilities(RegisterCapabilitiesEvent event) {
        event.registerBlock(Capabilities.Item.BLOCK, (level,pos,state,entity,side) ->
            ((ChestBlock)state.getBlock()).combine(state,level,pos,true).apply(AUTOMATION),chests());
    }
    private static final DoubleBlockCombiner.Combiner<ChestBlockEntity, ResourceHandler<ItemResource>> AUTOMATION =
        new DoubleBlockCombiner.Combiner<>() {
            public ResourceHandler<ItemResource> acceptSingle(ChestBlockEntity chest) {
                return VanillaContainerWrapper.of(chest);
            }
            public ResourceHandler<ItemResource> acceptDouble(ChestBlockEntity first, ChestBlockEntity second) {
                return new CombinedResourceHandler<>(VanillaContainerWrapper.of(first),VanillaContainerWrapper.of(second));
            }
            public ResourceHandler<ItemResource> acceptNone() { return null; }
        };
    private static void extendSignTypes(BlockEntityTypeAddBlocksEvent event) {
        event.modify(BlockEntityTypes.SIGN, SIGNS.stream().map(DeferredBlock::get).toArray(Block[]::new));
        event.modify(BlockEntityTypes.HANGING_SIGN, HANGING.stream().map(DeferredBlock::get).toArray(Block[]::new));
    }

    static final class FantasyChestBlock extends ChestBlock {
        final String wood;
        FantasyChestBlock(String wood, BlockBehaviour.Properties p) { super(FantasyFurniture::chestType, SoundEvents.CHEST_OPEN, SoundEvents.CHEST_CLOSE, p); this.wood=wood; }
        @Override public BlockEntity newBlockEntity(BlockPos pos, BlockState state) { return new FantasyChestEntity(pos,state); }
    }
    static final class FantasyChestEntity extends ChestBlockEntity {
        FantasyChestEntity(BlockPos pos, BlockState state) { super(CHEST.get(),pos,state); }
        String wood() { return ((FantasyChestBlock)getBlockState().getBlock()).wood; }
    }
}
