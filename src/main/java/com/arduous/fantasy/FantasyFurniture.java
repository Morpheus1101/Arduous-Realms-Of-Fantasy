package com.arduous.fantasy;

import java.util.*;
import java.util.function.Function;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.*;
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
import net.neoforged.neoforge.items.wrapper.InvWrapper;


final class FantasyFurniture {
    static final Map<String, DeferredBlock<Block>> WALLS = new LinkedHashMap<>();
    static final Map<String, WoodType> WOODS = new LinkedHashMap<>();
    private static final List<DeferredBlock<Block>> CHESTS = new ArrayList<>();
    private static final List<DeferredBlock<Block>> SIGNS = new ArrayList<>(), HANGING = new ArrayList<>();
    private static final DeferredRegister<BlockEntityType<?>> TYPES =
        DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, ArduousFantasy.ID);
    static final DeferredHolder<BlockEntityType<?>, BlockEntityType<FantasyChestEntity>> CHEST =
        TYPES.register("fantasy_chest", () -> BlockEntityType.Builder.of(FantasyChestEntity::new, chests()).build(null));
    private static Block[] chests() { return CHESTS.stream().map(DeferredBlock::get).toArray(Block[]::new); }
    static BlockEntityType<? extends ChestBlockEntity> chestType() { return CHEST.get(); }
    private static BlockBehaviour.Properties props(float strength, SoundType sound) {
        return BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(strength).sound(sound).ignitedByLava().noOcclusion();
    }
    private static DeferredBlock<Block> block(String id, Function<BlockBehaviour.Properties, Block> factory, BlockBehaviour.Properties props, boolean wall) {
        DeferredBlock<Block> b = ArduousFantasy.BLOCKS.register(id, () -> factory.apply(props));
        (wall ? WALLS : ArduousFantasy.CATALOG).put(id,b);
        return b;
    }
    private static void item(String id, Function<Item.Properties, BlockItem> factory) {
        ArduousFantasy.ITEM_CATALOG.put(id, ArduousFantasy.ITEMS.register(id, () -> factory.apply(new Item.Properties())));
    }
    static void register(IEventBus bus) {
        for (var w : Catalog.WOODS) {
            String n = w.id();
            WoodType type = WoodType.register(new WoodType(ArduousFantasy.ID+":"+n, BlockSetType.OAK));
            WOODS.put(n,type);
            var sign = block(n+"_sign", p -> new StandingSignBlock(type,p),props(1,SoundType.WOOD).noCollission(),false);
            var wall = block(n+"_wall_sign", p -> new WallSignBlock(type,p),props(1,SoundType.WOOD).noCollission(),true);
            var hanging = block(n+"_hanging_sign", p -> new CeilingHangingSignBlock(type,p),props(1,SoundType.WOOD).noCollission(),false);
            var wallHanging = block(n+"_wall_hanging_sign", p -> new WallHangingSignBlock(type,p),props(1,SoundType.WOOD).noCollission(),true);
            SIGNS.add(sign); SIGNS.add(wall); HANGING.add(hanging); HANGING.add(wallHanging);
            item(n+"_sign", p -> new SignItem(p.stacksTo(16), sign.get(), wall.get()));
            item(n+"_hanging_sign", p -> new HangingSignItem(hanging.get(), wallHanging.get(), p.stacksTo(16)));
            var chest = block(n+"_chest", p -> new FantasyChestBlock(n,p), props(2.5f,SoundType.WOOD),false);
            CHESTS.add(chest);
            item(n+"_chest", p -> new BlockItem(chest.get(),p.component(net.minecraft.core.component.DataComponents.CONTAINER,net.minecraft.world.item.component.ItemContainerContents.EMPTY)));
            var ladder = block(n+"_ladder", LadderBlock::new,props(.4f,SoundType.LADDER),false);
            item(n+"_ladder", p -> new BlockItem(ladder.get(),p));
        }
        TYPES.register(bus);
        bus.addListener(FantasyFurniture::extendSignTypes);
        bus.addListener(FantasyFurniture::registerCapabilities);
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(FantasyFurniture::prioritizeChests);
    }
    private static void registerCapabilities(RegisterCapabilitiesEvent event) {
        event.registerBlock(Capabilities.ItemHandler.BLOCK, (level,pos,state,entity,side) -> {
            var container=ChestBlock.getContainer((ChestBlock)state.getBlock(),state,level,pos,true);
            return container==null ? null : new InvWrapper(container);
        },chests());
    }
    private static void extendSignTypes(BlockEntityTypeAddBlocksEvent event) {
        event.modify(BlockEntityType.SIGN, SIGNS.stream().map(DeferredBlock::get).toArray(Block[]::new));
        event.modify(BlockEntityType.HANGING_SIGN, HANGING.stream().map(DeferredBlock::get).toArray(Block[]::new));
    }
    private static void prioritizeChests(net.neoforged.neoforge.event.AddReloadListenerEvent event) {
        event.addListener((net.minecraft.server.packs.resources.ResourceManagerReloadListener) manager -> {
            var recipes = event.getServerResources().getRecipeManager();
            var ordered = new ArrayList<>(recipes.getRecipes());
            ordered.sort(Comparator.comparingInt(holder -> holder.id().getNamespace().equals(ArduousFantasy.ID)
                && holder.id().getPath().startsWith("0_furniture_") ? 0 : 1));
            recipes.replaceRecipes(ordered);
        });
    }

    static final class FantasyChestBlock extends ChestBlock {
        final String wood;
        FantasyChestBlock(String wood, BlockBehaviour.Properties p) { super(p, FantasyFurniture::chestType); this.wood=wood; }
        @Override public BlockEntity newBlockEntity(BlockPos pos, BlockState state) { return new FantasyChestEntity(pos,state); }
    }
    static final class FantasyChestEntity extends ChestBlockEntity {
        FantasyChestEntity(BlockPos pos, BlockState state) { super(CHEST.get(),pos,state); }
        String wood() { return ((FantasyChestBlock)getBlockState().getBlock()).wood; }
    }
}
