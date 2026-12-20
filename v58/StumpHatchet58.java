import java.nio.file.*;
import java.util.zip.*;
import jdk.internal.org.objectweb.asm.*;
import jdk.internal.org.objectweb.asm.tree.*;
import jdk.internal.org.objectweb.asm.tree.analysis.*;
/** Server-authoritative placement for the existing custom hatchet. Keeps old BE ID for saved worlds. */
public class StumpHatchet58 implements Opcodes {
 static final String MC="net/minecraft/", ROOT="com/daldon/cozywoodstoves/", C=ROOT+"stump/ChoppingStumpBlock", AXE=ROOT+"stump/StumpAxeEntity", FIRE=ROOT+"wood/FirewoodContent", STATE=MC+"world/level/block/state/BlockState", LEVEL=MC+"world/level/Level", POS=MC+"core/BlockPos", PLAYER=MC+"world/entity/player/Player", HAND=MC+"world/InteractionHand", HIT=MC+"world/phys/BlockHitResult", RESULT=MC+"world/InteractionResult", STACK=MC+"world/item/ItemStack", ITEM=MC+"world/item/Item", PROP=MC+"world/level/block/state/properties/Property", INT=MC+"world/level/block/state/properties/IntegerProperty", BE=MC+"world/level/block/entity/BlockEntity", BLOCK=MC+"world/level/block/Block", SHAPE=MC+"world/phys/shapes/VoxelShape", SHAPES=MC+"world/phys/shapes/Shapes";
 static String o(String x){return "L"+x+";";}
 static void mv(MethodVisitor m,int op,String owner,String name,String desc){m.visitMethodInsn(op,owner,name,desc,false);}
 static void field(MethodVisitor m,String owner,String name,String type){m.visitFieldInsn(GETSTATIC,owner,name,o(type));}
 static void load(MethodVisitor m,int i){m.visitVarInsn(ALOAD,i);}
 static void setCount(MethodVisitor m,int count){load(m,1);field(m,C,"COUNT",INT);m.visitLdcInsn(count);mv(m,INVOKESTATIC,"java/lang/Integer","valueOf","(I)Ljava/lang/Integer;");mv(m,INVOKEVIRTUAL,STATE,"m_61124_","("+o(PROP)+"Ljava/lang/Comparable;)Ljava/lang/Object;");m.visitTypeInsn(CHECKCAST,STATE);}
 static void sideSuccess(MethodVisitor m){load(m,2);m.visitFieldInsn(GETFIELD,LEVEL,"f_46443_","Z");mv(m,INVOKESTATIC,RESULT,"m_19078_","(Z)"+o(RESULT));m.visitInsn(ARETURN);}
 static void count(MethodVisitor m){load(m,1);field(m,C,"COUNT",INT);mv(m,INVOKEVIRTUAL,STATE,"m_61143_","("+o(PROP)+")Ljava/lang/Comparable;");m.visitTypeInsn(CHECKCAST,"java/lang/Integer");mv(m,INVOKEVIRTUAL,"java/lang/Integer","intValue","()I");}
 static ClassNode read(ZipFile jar,String clazz)throws Exception{ClassNode n=new ClassNode();new ClassReader(jar.getInputStream(jar.getEntry(clazz+".class"))).accept(n,0);return n;}
 static void write(ClassNode n,Path dir)throws Exception{ClassWriter w=new ClassWriter(ClassWriter.COMPUTE_MAXS);n.accept(w);byte[] bytes=w.toByteArray();ClassNode check=new ClassNode();new ClassReader(bytes).accept(check,0);for(MethodNode m:check.methods)if((m.access&(ACC_ABSTRACT|ACC_NATIVE))==0)new Analyzer<>(new BasicVerifier()).analyze(check.name,m);Path dest=dir.resolve(n.name+".class");Files.createDirectories(dest.getParent());Files.write(dest,bytes);System.out.println("Verified "+n.name);}
 static MethodNode generated(ClassWriter cw){cw.visitEnd();ClassNode out=new ClassNode();new ClassReader(cw.toByteArray()).accept(out,0);return out.methods.get(0);}
 static ClassWriter shell(ClassNode n){ClassWriter w=new ClassWriter(ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);w.visit(V17,ACC_PUBLIC|ACC_SUPER,n.name,null,n.superName,null);return w;}
 static void patchStump(ZipFile z,Path dir)throws Exception{
  ClassNode n=read(z,C);
  String desc="("+o(STATE)+o(LEVEL)+o(POS)+o(PLAYER)+o(HAND)+o(HIT)+")"+o(RESULT);
  MethodNode ordinary=n.methods.stream().filter(m->m.name.equals("m_6227_")&&m.desc.equals(desc)).findFirst().orElseThrow();
  AbstractInsnNode[] arr=ordinary.instructions.toArray();
  // Exact v57 fingerprint: first 61 nodes are the obsolete disabled placement and pickup path.
  if(!(arr[5] instanceof MethodInsnNode old)&&!(arr[61] instanceof LabelNode))throw new IllegalStateException("Unexpected legacy code");
  if(!((MethodInsnNode)arr[5]).name.equals("cwsTryPlaceAxe")||!(arr[61] instanceof LabelNode))throw new IllegalStateException("Unexpected legacy code");
  for(int i=0;i<61;i++)ordinary.instructions.remove(arr[i]);
  if(arr[62] instanceof FrameNode)ordinary.instructions.remove(arr[62]);
  ordinary.name="cws$ordinaryUse";ordinary.access=ACC_PRIVATE|ACC_SYNTHETIC;
  ordinary.localVariables=null;
  n.methods.removeIf(m->m.name.equals("cwsTryPlaceAxe"));
  ClassWriter cw=shell(n);MethodVisitor m=cw.visitMethod(ACC_PUBLIC,"m_6227_",desc,null,null);m.visitCode();
  Label plain=new Label(),pickup=new Label(),store=new Label(),pass=new Label(),pickSound=new Label(),placeSound=new Label();
  load(m,5);field(m,HAND,"MAIN_HAND",HAND);m.visitJumpInsn(IF_ACMPNE,plain);
  count(m);m.visitVarInsn(ISTORE,7);
  load(m,4);load(m,5);mv(m,INVOKEVIRTUAL,PLAYER,"m_21120_","("+o(HAND)+")"+o(STACK));m.visitVarInsn(ASTORE,8);
  m.visitVarInsn(ILOAD,7);m.visitInsn(ICONST_5);m.visitJumpInsn(IF_ICMPEQ,pickup);
  m.visitVarInsn(ILOAD,7);m.visitJumpInsn(IFNE,plain);
  load(m,8);field(m,FIRE,"HATCHET_ITEM",ITEM);mv(m,INVOKEVIRTUAL,STACK,"m_150930_","("+o(ITEM)+")Z");m.visitJumpInsn(IFEQ,plain);
  // Only the actual hatchet is accepted (normal axe log-splitting is unchanged).
  load(m,2);m.visitFieldInsn(GETFIELD,LEVEL,"f_46443_","Z");m.visitJumpInsn(IFNE,placeSound);
  load(m,2);load(m,3);mv(m,INVOKEVIRTUAL,LEVEL,"m_7702_","("+o(POS)+")"+o(BE));m.visitTypeInsn(INSTANCEOF,AXE);m.visitJumpInsn(IFEQ,pass);
  load(m,2);load(m,3);setCount(m,5);m.visitInsn(ICONST_3);mv(m,INVOKEVIRTUAL,LEVEL,"m_7731_","("+o(POS)+o(STATE)+"I)Z");m.visitJumpInsn(IFEQ,pass);
  load(m,2);load(m,3);load(m,8);mv(m,INVOKESTATIC,AXE,"store","("+o(LEVEL)+o(POS)+o(STACK)+")V");
  load(m,8);m.visitInsn(ICONST_1);mv(m,INVOKEVIRTUAL,STACK,"m_41774_","(I)V");
  load(m,2);load(m,3);mv(m,INVOKESTATIC,C,"playWoodHit","("+o(LEVEL)+o(POS)+")V");
  m.visitLabel(placeSound);sideSuccess(m);
  m.visitLabel(pickup);
  load(m,8);mv(m,INVOKEVIRTUAL,STACK,"m_41619_","()Z");m.visitJumpInsn(IFEQ,pass);
  load(m,2);m.visitFieldInsn(GETFIELD,LEVEL,"f_46443_","Z");m.visitJumpInsn(IFNE,pickSound);
  load(m,2);load(m,3);setCount(m,0);m.visitInsn(ICONST_3);mv(m,INVOKEVIRTUAL,LEVEL,"m_7731_","("+o(POS)+o(STATE)+"I)Z");m.visitJumpInsn(IFEQ,pass);
  load(m,2);load(m,3);mv(m,INVOKESTATIC,AXE,"take","("+o(LEVEL)+o(POS)+")"+o(STACK));m.visitVarInsn(ASTORE,9);
  load(m,9);mv(m,INVOKEVIRTUAL,STACK,"m_41619_","()Z");Label noGive=new Label();m.visitJumpInsn(IFNE,noGive);
  load(m,4);load(m,9);mv(m,INVOKESTATIC,C,"give","("+o(PLAYER)+o(STACK)+")V");
  m.visitLabel(noGive);load(m,2);load(m,3);mv(m,INVOKESTATIC,C,"playWoodHit","("+o(LEVEL)+o(POS)+")V");
  m.visitLabel(pickSound);sideSuccess(m);
  m.visitLabel(plain);for(int i=0;i<7;i++)load(m,i);mv(m,INVOKESPECIAL,C,"cws$ordinaryUse",desc);m.visitInsn(ARETURN);
  m.visitLabel(pass);field(m,RESULT,"PASS",RESULT);m.visitInsn(ARETURN);m.visitMaxs(0,0);m.visitEnd();n.methods.add(generated(cw));
  // Preserve ordinary stump shapes and create a narrow outline around the embedded axe.
  MethodNode shape=n.methods.stream().filter(q->q.name.equals("m_5940_")).findFirst().orElseThrow();shape.name="cws$ordinaryShape";shape.access=ACC_PRIVATE|ACC_SYNTHETIC;
  cw=shell(n);m=cw.visitMethod(ACC_PUBLIC,"m_5940_",shape.desc,null,null);m.visitCode();Label normal=new Label();
  count(m);m.visitInsn(ICONST_5);m.visitJumpInsn(IF_ICMPNE,normal);
  emitBox(m,0,0,0,16,11,16);m.visitInsn(ICONST_3);m.visitTypeInsn(ANEWARRAY,SHAPE);
  double[][] boxes={{4.6,11,7.15,9.3,14.4,8.85},{6.25,14.4,7.5,8.5,17.2,8.5},{4.8,17.2,7.5,7.4,21.0,8.5}};
  for(int i=0;i<boxes.length;i++){m.visitInsn(DUP);m.visitLdcInsn(i);emitBox(m,boxes[i]);m.visitInsn(AASTORE);}
  mv(m,INVOKESTATIC,SHAPES,"m_83124_","("+o(SHAPE)+"["+o(SHAPE)+")"+o(SHAPE));m.visitInsn(ARETURN);
  m.visitLabel(normal);for(int i=0;i<5;i++)load(m,i);mv(m,INVOKESPECIAL,C,"cws$ordinaryShape",shape.desc);m.visitInsn(ARETURN);m.visitMaxs(0,0);m.visitEnd();n.methods.add(generated(cw));write(n,dir);
 }
 static void emitBox(MethodVisitor m,double... a){for(double v:a)m.visitLdcInsn(v);mv(m,INVOKESTATIC,BLOCK,"m_49796_","(DDDDDD)"+o(SHAPE));}
 static void patchData(ZipFile z,Path dir)throws Exception{
  ClassNode n=read(z,AXE);
  MethodNode take=n.methods.stream().filter(m->m.name.equals("take")).findFirst().orElseThrow();
  // Remove legacy fallback which conjured a new hatchet when NBT was missing.
  AbstractInsnNode[] a=take.instructions.toArray();int i=0;for(;i<a.length;i++)if(a[i] instanceof TypeInsnNode t&&t.getOpcode()==NEW&&t.desc.equals(STACK))break;
  if(i==a.length)throw new IllegalStateException("Missing legacy fallback");
  for(int j=i;j<a.length;j++)take.instructions.remove(a[j]);
  take.instructions.add(new FieldInsnNode(GETSTATIC,STACK,"f_41583_",o(STACK)));take.instructions.add(new InsnNode(ARETURN));
  take.localVariables=null;write(n,dir);
 }
 public static void main(String[] args)throws Exception{try(ZipFile z=new ZipFile(args[0])){patchStump(z,Path.of(args[1]));patchData(z,Path.of(args[1]));}}
}
