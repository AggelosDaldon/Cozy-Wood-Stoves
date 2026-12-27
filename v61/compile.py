# Compile-only SRG signatures. No Minecraft stubs go into the output mod.
from pathlib import Path
import subprocess
spec={}
def pkg(name,body):
 for line in body.strip().splitlines():
  key,_,content=line.partition(' ')
  typ='interface' if key.startswith('@') else 'class'
  key=key.lstrip('@')
  spec[key]=(name,typ,content)
pkg('net.minecraft.core','''
Direction public static Direction NORTH,SOUTH,EAST,WEST,UP,DOWN; public native Direction m_122424_(); public static native Direction[] values(); public native int ordinal();
BlockPos public BlockPos(int x,int y,int z){} public native int m_123341_();public native int m_123342_();public native int m_123343_(); public native BlockPos m_121945_(Direction d);
''')
pkg('net.minecraft.world.level.block.state.properties','''
Property
DirectionProperty extends Property {}
BooleanProperty extends Property {}
''')
pkg('net.minecraft.world.level.block.state','''
BlockState public native Block m_60734_();public native Comparable m_61143_(Property p);public native Object m_61124_(Property p,Comparable c);public native boolean m_60795_();public native boolean m_60815_();public native boolean m_60838_(BlockGetter g,BlockPos p);
BlockBehaviour public static class Properties {}
StateDefinition public static class Builder {public native Builder m_61104_(Property...p);}
''')
pkg('net.minecraft.world.level.block','''
@EntityBlock
Block public Block(){} public Block(BlockBehaviour.Properties p){} public native BlockState m_49966_();public static native VoxelShape m_49796_(double a,double b,double c,double d,double e,double f);
Blocks public static Block f_50016_;
''')
pkg('net.minecraft.world.phys.shapes','''
VoxelShape
CollisionContext
Shapes public static native VoxelShape m_83110_(VoxelShape a,VoxelShape b);
''')
pkg('net.minecraft.world.level','''
@BlockGetter BlockState m_8055_(BlockPos p);
@LevelAccessor extends BlockGetter {}
@BlockAndTintGetter extends BlockGetter {}
Level implements BlockAndTintGetter {public boolean f_46443_;public native BlockState m_8055_(BlockPos p);public native BlockEntity m_7702_(BlockPos p);public native long m_46467_();public native ResourceKey m_46472_();public native boolean m_46805_(BlockPos p);}
''')
pkg('net.minecraft.world.level.block.entity','''
BlockEntity public native CompoundTag getPersistentData();public native void m_6596_();public native BlockState m_58900_();public native BlockPos m_58899_();public native Level m_58904_();
BlockEntityType
''')
pkg('net.minecraft.core.particles','''
@ParticleOptions
SimpleParticleType implements ParticleOptions {}
ParticleTypes public static SimpleParticleType f_123777_;
''')
pkg('net.minecraft.server.level','ServerLevel extends Level {public native int m_8767_(ParticleOptions p,double x,double y,double z,int n,double a,double b,double c,double d);}')
pkg('net.minecraft.world.item.context','BlockPlaceContext public native Level m_43725_();public native BlockPos m_8083_();public native Direction m_43719_();')
pkg('net.minecraft.world.item','''
Item
BlockItem extends Item {public native Block m_40614_();}
ItemStack public native Item m_41720_();public native CompoundTag m_41784_();
''')
pkg('net.minecraft.world','InteractionResult public static InteractionResult SUCCESS;')
pkg('net.minecraft.nbt','CompoundTag public native void m_128359_(String k,String s);public native String m_128461_(String k);public native boolean m_128441_(String k);public native void m_128473_(String k);public native void m_128405_(String k,int i);public native int m_128451_(String k);')
pkg('net.minecraft.network.chat','@Component static MutableComponent m_237113_(String s){return null;}\nMutableComponent implements Component {}')
pkg("net.minecraft.world.entity.player","Abilities public boolean f_35938_;")
pkg('net.minecraft.world.entity.player','Player public native boolean m_6144_();public native void m_5661_(Component c,boolean b);public native Abilities m_150110_();')
pkg('net.minecraft.resources','ResourceLocation public ResourceLocation(String n){}\nResourceKey public native ResourceLocation m_135782_();')
pkg('net.minecraftforge.registries','''
RegistryObject public native Object get();
@IForgeRegistry ResourceLocation getKey(Object o);Object getValue(ResourceLocation r);
ForgeRegistries public static IForgeRegistry BLOCKS;
''')
pkg('net.minecraftforge.event.entity.player','PlayerInteractEvent public static class RightClickBlock {public native Player getEntity();public native BlockPos getPos();public native Level getLevel();public native ItemStack getItemStack();public native void setCanceled(boolean b);public native void setCancellationResult(InteractionResult r);public native Direction getFace();}')
pkg('io.github.samispoggers.functional_stoves.block','''
AbstractStoveBlock extends Block {public static DirectionProperty FACING;public static BooleanProperty LIT;public native AbstractStoveBlockEntity getPrimaryBlockEntity(Level l,BlockPos p,BlockState s);}
RoofChimneyBlock extends Block {}
''')
pkg('io.github.samispoggers.functional_stoves.block.entity','AbstractStoveBlockEntity extends BlockEntity {public native boolean isLit();public native void syncToClient();}\nLargeStoveBlockEntity extends AbstractStoveBlockEntity {public native boolean isLeftLit();public native boolean isRightLit();}')
pkg('io.github.samispoggers.functional_stoves.core','ModBlocks public static RegistryObject TALL_FIREPLACE,TALL_FIREPLACE_GLASS,FIREPLACE;\nModItems public static RegistryObject PIPING_TOOL;\nModBlockEntities public static RegistryObject SMALL_STOVE;')
pkg('net.minecraftforge.client.event','EntityRenderersEvent public static class RegisterRenderers {public native void registerBlockEntityRenderer(BlockEntityType t,BlockEntityRendererProvider p);}')
pkg('net.minecraft.client.renderer.blockentity','@BlockEntityRenderer void m_6922_(BlockEntity b,float t,PoseStack p,MultiBufferSource s,int l,int o);\n@BlockEntityRendererProvider class Context {} BlockEntityRenderer m_173570_(Context c);')
pkg('net.minecraft.client.renderer','@MultiBufferSource VertexConsumer getBuffer(RenderType t);\nRenderType\nSheets public static native RenderType m_110790_();')
pkg('net.minecraft.client.renderer.block','BlockRenderDispatcher public native void m_110912_(BlockState s,PoseStack p,MultiBufferSource b,int l,int o);public native BakedModel m_110910_(BlockState s);')
pkg('net.minecraft.client','Minecraft public static native Minecraft m_91087_();public native BlockRenderDispatcher m_91289_();public native BlockColors m_91298_();')
pkg('com.mojang.blaze3d.vertex','''PoseStack public native void m_85836_();public native void m_85849_();public native void m_85837_(double a,double b,double c);public native void m_85841_(float a,float b,float c);public static class Pose {} public native Pose m_85850_();
@VertexConsumer void m_85987_(PoseStack.Pose p,BakedQuad q,float r,float g,float b,int l,int o);''')
pkg('net.minecraft.client.renderer.block.model','BakedQuad public BakedQuad(int[] a,int c,Direction d,TextureAtlasSprite s,boolean b){} public native int[] m_111303_();public native boolean m_111304_(); public native int m_111305_();public native Direction m_111306_();public native boolean m_111307_();public native TextureAtlasSprite m_173410_();')
pkg('net.minecraft.client.renderer.texture','TextureAtlasSprite public native float m_118367_(double u);public native float m_118393_(double v);')
pkg('net.minecraft.client.resources.model','@BakedModel java.util.List<BakedQuad> m_213637_(BlockState s,Direction d,RandomSource r);TextureAtlasSprite m_6160_();')
pkg('net.minecraft.util','@RandomSource static RandomSource m_216335_(long seed){return null;}')
pkg('net.minecraft.client.color.block','BlockColors public native int m_92577_(BlockState s,BlockAndTintGetter g,BlockPos p,int c);')
pkg('com.daldon.cozywoodstoves.stoves','ConnectedFireplaceBlock extends AbstractStoveBlock {public ConnectedFireplaceBlock(BlockBehaviour.Properties p){}public static BooleanProperty JOIN_LEFT,JOIN_RIGHT;public native BlockState m_5573_(BlockPlaceContext c);}')
imports=''.join('import '+n+'.*;\n' for n in sorted(set(t[0] for t in spec.values())))
paths=[]
for k,(n,t,c) in spec.items():
 if k=='Direction':
  t='enum';c='NORTH,SOUTH,EAST,WEST,UP,DOWN; public native Direction m_122424_();'
 if not c.startswith(('extends ','implements ')):c='{'+c+'}'
 p=Path('work/api')/(k+'.java');p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text('package '+n+';\n'+imports+'public '+t+' '+k+' '+c)
 paths.append(str(p))
for k in ('Hearth','Surround','FacingRenderer','TallFireplace'):
 p=Path('work')/(k+'.java')
 p.write_text('package com.daldon.cozywoodstoves.v60;\n'+imports+Path(k+'.java.in').read_text())
 paths.append(str(p))
subprocess.run(['java','-m','jdk.compiler/com.sun.tools.javac.Main','-source','17','-target','17','-d','work/bin',*paths],check=True)
