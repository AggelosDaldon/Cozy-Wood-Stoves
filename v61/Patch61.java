import java.nio.file.*;import java.util.*;import java.util.zip.*;
import jdk.internal.org.objectweb.asm.*;import jdk.internal.org.objectweb.asm.tree.*;import jdk.internal.org.objectweb.asm.tree.analysis.*;
public class Patch61 implements Opcodes{
 static final String C="com/daldon/cozywoodstoves/stoves/ConnectedFireplaceBlock";
 static final String T="com/daldon/cozywoodstoves/v60/TallFireplace";
 static final String B="io/github/samispoggers/functional_stoves/core/ModBlocks";
 static ClassNode read(ZipFile z,String n)throws Exception{
  ClassNode c=new ClassNode();new ClassReader(z.getInputStream(z.getEntry(n+".class"))).accept(c,0);return c;
 }
 static void verify(byte[] bytes)throws Exception{
  ClassNode c=new ClassNode();new ClassReader(bytes).accept(c,0);
  for(MethodNode m:c.methods)if((m.access&(ACC_ABSTRACT|ACC_NATIVE))==0)new Analyzer<>(new BasicVerifier()).analyze(c.name,m);
  if(c.version>V17)throw new IllegalStateException(c.name+" is not Java 17 compatible");
 }
 static void write(Path dst,ClassNode c)throws Exception{
  ClassWriter w=new ClassWriter(0);c.accept(w);byte[] bytes=w.toByteArray();verify(bytes);
  Path f=dst.resolve(c.name+".class");Files.createDirectories(f.getParent());Files.write(f,bytes);
 }
 public static void main(String[] args)throws Exception{
  Path dst=Path.of(args[1]);
  try(ZipFile z=new ZipFile(args[0])){
   ClassNode c=read(z,C);if((c.access&ACC_FINAL)==0)throw new IllegalStateException("unexpected base");
   c.access&=~ACC_FINAL;write(dst,c);
   ClassNode b=read(z,B);
   int replacements=0;
   for(MethodNode m:b.methods)if(m.name.equals("cws$create$tall_fireplace")||m.name.equals("cws$create$tall_fireplace_glass")){
    for(AbstractInsnNode ins:m.instructions.toArray()){
     if(ins instanceof TypeInsnNode t&&t.getOpcode()==NEW&&t.desc.equals(C)){t.desc=T;replacements++;}
     else if(ins instanceof MethodInsnNode t&&t.getOpcode()==INVOKESPECIAL&&t.name.equals("<init>")&&t.owner.equals(C)){t.owner=T;replacements++;}
    }
   }
   if(replacements!=4)throw new IllegalStateException("Unexpected tall factories: "+replacements);
   write(dst,b);
  }
  try(var stream=Files.walk(Path.of("work/bin/com/daldon/cozywoodstoves/v60"))){
   for(Path p:stream.filter(p->p.toString().endsWith(".class")).toList()){
    byte[] bytes=Files.readAllBytes(p);verify(bytes);Path target=dst.resolve(Path.of("work/bin").relativize(p));Files.createDirectories(target.getParent());Files.write(target,bytes);
   }
  }
  System.out.println("Verified patched and compiled classes with ASM BasicVerifier.");
 }
}
