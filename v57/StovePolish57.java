import java.nio.file.*;
import java.util.zip.*;
import jdk.internal.org.objectweb.asm.*;
import jdk.internal.org.objectweb.asm.tree.*;
import jdk.internal.org.objectweb.asm.tree.analysis.*;
/** Fixed fenders retain fuel, ignition, extinguishing and charcoal interactions,
 * but never toggle a door. Glass versions delegate without any change. */
public class StovePolish57 implements Opcodes {
 static final String MC="net/minecraft/", B="io/github/samispoggers/functional_stoves/block/", AB=B+"AbstractStoveBlock", BE=B+"entity/AbstractStoveBlockEntity", REG="io/github/samispoggers/functional_stoves/core/ModBlocks", ROOT="com/daldon/cozywoodstoves/stoves/", RO="net/minecraftforge/registries/RegistryObject", STATE=MC+"world/level/block/state/BlockState", LEVEL=MC+"world/level/Level", POS=MC+"core/BlockPos", PLAYER=MC+"world/entity/player/Player", HAND=MC+"world/InteractionHand", HIT=MC+"world/phys/BlockHitResult", RESULT=MC+"world/InteractionResult", STACK=MC+"world/item/ItemStack", ITEM=MC+"world/item/Item", PROP=MC+"world/level/block/state/properties/Property", BOOL=MC+"world/level/block/state/properties/BooleanProperty";
 static String o(String x){return "L"+x+";";}
 static void mv(MethodVisitor m,int op,String owner,String name,String desc){m.visitMethodInsn(op,owner,name,desc,false);}
 static void field(MethodVisitor m,String owner,String name,String type){m.visitFieldInsn(GETSTATIC,owner,name,o(type));}
 static void load(MethodVisitor m,int i){m.visitVarInsn(ALOAD,i);}
 static void patch(ZipFile jar,Path dir,String clazz,String fieldName)throws Exception{
  ClassNode n=new ClassNode();new ClassReader(jar.getInputStream(jar.getEntry(clazz+".class"))).accept(n,0);
  String desc="("+o(STATE)+o(LEVEL)+o(POS)+o(PLAYER)+o(HAND)+o(HIT)+")"+o(RESULT);
  if(n.methods.stream().anyMatch(x->x.name.equals("m_6227_")&&x.desc.equals(desc)))throw new IllegalStateException("Already patched");
  ClassWriter tmp=new ClassWriter(ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);
  tmp.visit(V17,ACC_PUBLIC|ACC_SUPER,clazz,null,n.superName,null);
  MethodVisitor m=tmp.visitMethod(ACC_PUBLIC,"m_6227_",desc,null,null);m.visitCode();
  Label delegate=new Label(), accepted=new Label(), pass=new Label();
  load(m,0);field(m,REG,fieldName,RO);mv(m,INVOKEVIRTUAL,RO,"get","()Ljava/lang/Object;");m.visitJumpInsn(IF_ACMPNE,delegate);
  load(m,5);field(m,HAND,"MAIN_HAND",HAND);m.visitJumpInsn(IF_ACMPNE,pass);
  load(m,4);load(m,5);mv(m,INVOKEVIRTUAL,PLAYER,"m_21120_","("+o(HAND)+")"+o(STACK));m.visitVarInsn(ASTORE,7);
  load(m,7);mv(m,INVOKESTATIC,BE,"isFuelItem","("+o(STACK)+")Z");m.visitJumpInsn(IFNE,accepted);
  load(m,7);field(m,MC+"world/item/Items","f_42409_",ITEM);mv(m,INVOKEVIRTUAL,STACK,"m_150930_","("+o(ITEM)+")Z");m.visitJumpInsn(IFNE,accepted);
  load(m,7);mv(m,INVOKEVIRTUAL,STACK,"m_41720_","()"+o(ITEM));m.visitTypeInsn(INSTANCEOF,MC+"world/item/ShovelItem");m.visitJumpInsn(IFNE,accepted);
  load(m,7);field(m,MC+"tags/ItemTags","f_271138_",MC+"tags/TagKey");mv(m,INVOKEVIRTUAL,STACK,"m_204117_","("+o(MC+"tags/TagKey")+")Z");m.visitJumpInsn(IFNE,accepted);
  load(m,7);mv(m,INVOKEVIRTUAL,STACK,"m_41619_","()Z");m.visitJumpInsn(IFEQ,pass);
  load(m,0);load(m,2);load(m,3);load(m,1);mv(m,INVOKEVIRTUAL,AB,"getPrimaryBlockEntity","("+o(LEVEL)+o(POS)+o(STATE)+")"+o(BE));m.visitVarInsn(ASTORE,8);
  load(m,8);m.visitJumpInsn(IFNULL,pass);load(m,8);mv(m,INVOKEVIRTUAL,BE,"getPendingCharcoal","()I");m.visitJumpInsn(IFLE,pass);
  m.visitLabel(accepted);
  // Only virtual state used by parent interaction; never write OPEN to the world.
  load(m,1);field(m,AB,"OPEN",BOOL);m.visitInsn(ICONST_1);mv(m,INVOKESTATIC,"java/lang/Boolean","valueOf","(Z)Ljava/lang/Boolean;");mv(m,INVOKEVIRTUAL,STATE,"m_61124_","("+o(PROP)+"Ljava/lang/Comparable;)Ljava/lang/Object;");m.visitTypeInsn(CHECKCAST,STATE);m.visitVarInsn(ASTORE,1);
  m.visitLabel(delegate);for(int i=0;i<7;i++)load(m,i);mv(m,INVOKESPECIAL,n.superName,"m_6227_",desc);m.visitInsn(ARETURN);
  m.visitLabel(pass);field(m,RESULT,"PASS",RESULT);m.visitInsn(ARETURN);m.visitMaxs(0,0);m.visitEnd();tmp.visitEnd();
  ClassNode only=new ClassNode();new ClassReader(tmp.toByteArray()).accept(only,0);n.methods.add(only.methods.get(0));
  ClassWriter out=new ClassWriter(ClassWriter.COMPUTE_MAXS);n.accept(out);byte[] bytes=out.toByteArray();ClassNode check=new ClassNode();new ClassReader(bytes).accept(check,0);
  for(MethodNode mn:check.methods)if((mn.access&(ACC_ABSTRACT|ACC_NATIVE))==0)new Analyzer<>(new BasicVerifier()).analyze(check.name,mn);
  Path dest=dir.resolve(clazz+".class");Files.createDirectories(dest.getParent());Files.write(dest,bytes);System.out.println("Verified: "+clazz);
 }
 public static void main(String[] args)throws Exception{try(ZipFile z=new ZipFile(args[0])){patch(z,Path.of(args[1]),ROOT+"ConnectedFireplaceBlock","FIREPLACE");patch(z,Path.of(args[1]),ROOT+"WideFireplaceBlock","WIDE_FIREPLACE");}}
}
