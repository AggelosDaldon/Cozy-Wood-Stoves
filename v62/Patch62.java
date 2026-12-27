import java.nio.file.*;import java.util.*;import java.util.zip.*;
import jdk.internal.org.objectweb.asm.*;import jdk.internal.org.objectweb.asm.tree.*;import jdk.internal.org.objectweb.asm.tree.analysis.*;
public class Patch62 implements Opcodes{
 static final String P="io/github/samispoggers/functional_stoves/", B=P+"core/ModBlocks", I=P+"core/ModItems", E=P+"core/ModBlockEntities", ROOF=P+"block/RoofChimneyBlock", V="com/daldon/cozywoodstoves/v60/";
 static final String M="net/minecraft/", BLOCK=M+"world/level/block/Block", ITEM=M+"world/item/Item", TYPE=M+"world/level/block/entity/BlockEntityType", BE=M+"world/level/block/entity/BlockEntity", STATE=M+"world/level/block/state/BlockState", POS=M+"core/BlockPos", DIR=M+"core/Direction", LEVEL=M+"world/level/Level", RANDOM=M+"util/RandomSource", PROP=M+"world/level/block/state/properties/Property", ENUM=M+"world/level/block/state/properties/EnumProperty", CONNECTION=P+"block/properties/RoofChimneyConnection";
 static final String REG="net/minecraftforge/registries/RegistryObject", DEFER="net/minecraftforge/registries/DeferredRegister", FIELD="FIREPLACE_MANTEL", ID="fireplace_mantel", FACTORY="cws$create$fireplace_mantel";
 static String o(String x){return "L"+x+";";}
 static ClassNode read(ZipFile z,String n)throws Exception{ClassNode c=new ClassNode();new ClassReader(z.getInputStream(z.getEntry(n+".class"))).accept(c,0);return c;}
 static MethodNode method(ClassNode n,String name){return n.methods.stream().filter(m->m.name.equals(name)).findFirst().orElseThrow();}
 static void verify(byte[] bytes)throws Exception{
  ClassNode c=new ClassNode();new ClassReader(bytes).accept(c,0);for(MethodNode m:c.methods)if((m.access&(ACC_ABSTRACT|ACC_NATIVE))==0)new Analyzer<>(new BasicVerifier()).analyze(c.name,m);
  if(c.version>V17)throw new IllegalStateException(c.name+" is not Java 17 compatible");
  for(MethodNode m:c.methods)for(AbstractInsnNode ins:m.instructions.toArray())if(ins instanceof MethodInsnNode call&&call.owner.equals(M+"client/renderer/MultiBufferSource")&&call.name.equals("getBuffer"))throw new IllegalStateException("Unmapped getBuffer: "+c.name);
 }
 static void write(Path dst,ClassNode c)throws Exception{ClassWriter w=new ClassWriter(ClassWriter.COMPUTE_MAXS);c.accept(w);byte[] bytes=w.toByteArray();verify(bytes);Path f=dst.resolve(c.name+".class");Files.createDirectories(f.getParent());Files.write(f,bytes);}
 static MethodNode cloneFactory(ClassNode c,String old,String target){
  MethodNode from=method(c,old);
  MethodNode m=new MethodNode(from.access,FACTORY,from.desc,null,null);from.accept(m);
  m.name=FACTORY;
  for(AbstractInsnNode ins:m.instructions.toArray()){
   if(ins instanceof TypeInsnNode t&&t.getOpcode()==NEW&&(t.desc.equals(V+"Surround")||t.desc.equals(M+"world/item/BlockItem")))t.desc=target;
   if(ins instanceof MethodInsnNode t&&t.getOpcode()==INVOKESPECIAL&&t.name.equals("<init>")&&(t.owner.equals(V+"Surround")||t.owner.equals(M+"world/item/BlockItem")))t.owner=target;
   if(ins instanceof FieldInsnNode t&&t.owner.equals(B)&&t.name.equals("FIREPLACE_FRAME"))t.name=FIELD;
  }
  return m;
 }
 static void register(ClassNode c,String field,MethodNode factory){
  c.fields.add(new FieldNode(ACC_PUBLIC|ACC_STATIC|ACC_FINAL,FIELD,o(REG),null,null));
  c.methods.add(factory);
  MethodNode cl=method(c,"<clinit>");
  InvokeDynamicInsnNode template=null;AbstractInsnNode ret=null;
  for(AbstractInsnNode ins:cl.instructions.toArray()){
   if(ins instanceof InvokeDynamicInsnNode dyn&&dyn.desc.equals("()Ljava/util/function/Supplier;")&&template==null)template=dyn;
   if(ins.getOpcode()==RETURN)ret=ins;
  }
  if(template==null||ret==null)throw new IllegalStateException(c.name);
  Object[] args=template.bsmArgs.clone();args[1]=new Handle(H_INVOKESTATIC,c.name,FACTORY,factory.desc,false);
  args[2]=Type.getMethodType(factory.desc);
  InsnList ins=new InsnList();ins.add(new FieldInsnNode(GETSTATIC,c.name,field,o(DEFER)));ins.add(new LdcInsnNode(ID));
  ins.add(new InvokeDynamicInsnNode(template.name,template.desc,template.bsm,args));
  ins.add(new MethodInsnNode(INVOKEVIRTUAL,DEFER,"register","(Ljava/lang/String;Ljava/util/function/Supplier;)"+o(REG),false));
  ins.add(new FieldInsnNode(PUTSTATIC,c.name,FIELD,o(REG)));cl.instructions.insertBefore(ret,ins);
 }
 static MethodNode entityFactory(ClassNode c){
  MethodNode old=method(c,"lambda$static$0");InvokeDynamicInsnNode template=null;
  for(AbstractInsnNode n:old.instructions.toArray())if(n instanceof InvokeDynamicInsnNode d){template=d;break;}
  if(template==null)throw new IllegalStateException("No block entity supplier");
  Object[] args=template.bsmArgs.clone();
  args[1]=new Handle(H_NEWINVOKESPECIAL,V+"MantelEntity","<init>","("+o(POS)+o(STATE)+")V",false);
  args[2]=Type.getMethodType("("+o(POS)+o(STATE)+")"+o(V+"MantelEntity"));
  MethodNode m=new MethodNode(ACC_PRIVATE|ACC_STATIC|ACC_SYNTHETIC,FACTORY,"()"+o(TYPE),null,null);
  m.visitInvokeDynamicInsn(template.name,template.desc,template.bsm,args);
  m.visitInsn(ICONST_1);m.visitTypeInsn(ANEWARRAY,BLOCK);m.visitInsn(DUP);m.visitInsn(ICONST_0);
  m.visitFieldInsn(GETSTATIC,B,FIELD,o(REG));m.visitMethodInsn(INVOKEVIRTUAL,REG,"get","()Ljava/lang/Object;",false);m.visitTypeInsn(CHECKCAST,BLOCK);m.visitInsn(AASTORE);
  m.visitMethodInsn(INVOKESTATIC,TYPE+"$Builder","m_155273_","("+o(TYPE+"$BlockEntitySupplier")+"["+o(BLOCK)+")"+o(TYPE+"$Builder"),false);
  m.visitInsn(ACONST_NULL);
  m.visitMethodInsn(INVOKEVIRTUAL,TYPE+"$Builder","m_58966_","(Lcom/mojang/datafixers/types/Type;)"+o(TYPE),false);m.visitInsn(ARETURN);return m;
 }
 static void roof(ClassNode c){
  MethodNode m=method(c,"m_214162_");
  // Existing connection selection and traversal direction. Route the
  // visual-only animation through the new stage-sensitive emitter.
  m.instructions.clear();m.tryCatchBlocks.clear();m.localVariables=null;
  m.visitVarInsn(ALOAD,2);m.visitVarInsn(ALOAD,3);
  m.visitVarInsn(ALOAD,1);m.visitFieldInsn(GETSTATIC,ROOF,"CONNECTION",o(ENUM));
  m.visitMethodInsn(INVOKEVIRTUAL,STATE,"m_61143_","("+o(PROP)+")Ljava/lang/Comparable;",false);
  m.visitTypeInsn(CHECKCAST,CONNECTION);m.visitMethodInsn(INVOKESTATIC,ROOF,"toDirection","("+o(CONNECTION)+")"+o(DIR),false);
  m.visitVarInsn(ALOAD,4);
  m.visitMethodInsn(INVOKESTATIC,V+"Smoke","animate","("+o(LEVEL)+o(POS)+o(DIR)+o(RANDOM)+")V",false);m.visitInsn(RETURN);
 }
 public static void main(String[] args)throws Exception{
  Path dst=Path.of(args[1]);
  try(ZipFile z=new ZipFile(args[0])){
   ClassNode b=read(z,B);register(b,"BLOCKS",cloneFactory(b,"cws$create$fireplace_frame",V+"MantelBlock"));write(dst,b);
   ClassNode i=read(z,I);register(i,"ITEMS",cloneFactory(i,"cws$create$fireplace_frame",V+"MantelItem"));write(dst,i);
   ClassNode e=read(z,E);register(e,"BLOCK_ENTITIES",entityFactory(e));write(dst,e);
   ClassNode r=read(z,ROOF);roof(r);write(dst,r);
  }
  try(var stream=Files.walk(Path.of("work/bin/com/daldon/cozywoodstoves/v60"))){
   for(Path p:stream.filter(p->p.toString().endsWith(".class")).toList()){
    byte[] bytes=Files.readAllBytes(p);verify(bytes);Path target=dst.resolve(Path.of("work/bin").relativize(p));Files.createDirectories(target.getParent());Files.write(target,bytes);
   }
  }
  System.out.println("Verified patched and compiled classes with ASM BasicVerifier; no unmapped MultiBufferSource.getBuffer calls.");
 }
}
