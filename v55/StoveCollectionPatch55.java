import java.nio.file.*;
import java.util.*;
import java.util.zip.*;
import jdk.internal.org.objectweb.asm.*;
import jdk.internal.org.objectweb.asm.tree.*;
import jdk.internal.org.objectweb.asm.tree.analysis.*;

/** Adds original decorative stove models to the existing v52 registry using its small-stove behavior.
 * Requires the user's exact v52 45-minute jar; does not embed or copy its classes into this source. */
public class StoveCollectionPatch55 implements Opcodes {
    static final String P="io/github/samispoggers/functional_stoves/", CORE=P+"core/", B=P+"block/", MB=CORE+"ModBlocks", MI=CORE+"ModItems", BE=CORE+"ModBlockEntities";
    static final String MC="net/minecraft/", BLOCK=MC+"world/level/block/Block", PROPS=MC+"world/level/block/state/BlockBehaviour$Properties", STATE=MC+"world/level/block/state/BlockState", PROP=MC+"world/level/block/state/properties/Property", DIR=MC+"core/Direction", SHAPE=MC+"world/phys/shapes/VoxelShape", SHAPES=MC+"world/phys/shapes/Shapes", ITEM=MC+"world/item/Item", RO="net/minecraftforge/registries/RegistryObject", DR="net/minecraftforge/registries/DeferredRegister";
    static final String NEW_CLASS="com/daldon/cozywoodstoves/stoves/DecorativeStoveBlock";
    static final String WIDE="com/daldon/cozywoodstoves/stoves/WideFireplaceBlock";
    static final String CONNECT="com/daldon/cozywoodstoves/stoves/ConnectedFireplaceBlock";
    static final String[] IDS={"cabin_stove","tall_iron_stove","cooking_stove","potbelly_stove","small_stove_glass","fireplace","fireplace_glass","wide_fireplace","wide_fireplace_glass","large_stove_glass"};
    static final int DECOR=5, SMALL=7;
    static String obj(String s){return "L"+s+";";} static String field(int i){return IDS[i].toUpperCase(Locale.ROOT);}
    static MethodInsnNode call(int op,String owner,String name,String desc){return new MethodInsnNode(op,owner,name,desc,false);}
    static MethodNode method(ClassNode n,String name){return n.methods.stream().filter(m->m.name.equals(name)).findFirst().orElseThrow();}
    static AbstractInsnNode prevReal(AbstractInsnNode n){do{n=n.getPrevious();}while(n!=null&&n.getOpcode()<0);return n;}
    static AbstractInsnNode nextReal(AbstractInsnNode n){do{n=n.getNext();}while(n!=null&&n.getOpcode()<0);return n;}
    static void push(MethodVisitor mv,int i){mv.visitLdcInsn(i);}
    static void push(InsnList il,int i){il.add(new LdcInsnNode(i));}
    static ClassNode read(ZipFile jar,String name)throws Exception{ClassNode n=new ClassNode();new ClassReader(jar.getInputStream(jar.getEntry(name+".class"))).accept(n,0);return n;}
    static byte[] write(ClassNode n)throws Exception{ClassWriter w=new ClassWriter(ClassWriter.COMPUTE_MAXS);n.accept(w);byte[] bytes=w.toByteArray();verify(bytes);return bytes;}
    static void verify(byte[] bytes)throws Exception {ClassNode n=new ClassNode();new ClassReader(bytes).accept(n,0);for(MethodNode m:n.methods)if((m.access&(ACC_ABSTRACT|ACC_NATIVE))==0){new Analyzer<>(new BasicVerifier()).analyze(n.name,m);}}
    // Replace the exact successful-fuel actionbar call with stack-balanced pops. Other warnings untouched.
    static void suppressFuel(ClassNode n){int count=0;for(MethodNode m:n.methods){boolean found=false;for(AbstractInsnNode x:m.instructions.toArray()){
        if(x instanceof LdcInsnNode l && "message.cozywoodstoves.fuel_added".equals(l.cst))found=true;
        if(found && x instanceof MethodInsnNode a && a.name.equals("m_5661_") && a.desc.equals("(Lnet/minecraft/network/chat/Component;Z)V")){
            InsnList pop=new InsnList();pop.add(new InsnNode(POP2));pop.add(new InsnNode(POP));m.instructions.insertBefore(x,pop);m.instructions.remove(x);found=false;count++;
        }
    }}if(count!=1)throw new IllegalStateException("Expected exactly one success notification in "+n.name+", got "+count);}
    static void extendRegistry(ClassNode n,boolean blocks){
        String reg=blocks?"BLOCKS":"ITEMS",type=blocks?BLOCK:ITEM,desc="()"+obj(type);MethodNode init=method(n,"<clinit>");
        AbstractInsnNode ret=Arrays.stream(init.instructions.toArray()).filter(x->x.getOpcode()==RETURN).findFirst().orElseThrow();
        InvokeDynamicInsnNode template=(InvokeDynamicInsnNode)Arrays.stream(init.instructions.toArray()).filter(x->x instanceof InvokeDynamicInsnNode).findFirst().orElseThrow();
        for(int i=0;i<IDS.length;i++){
            String factory="cozy$create$"+IDS[i];n.fields.add(new FieldNode(ACC_PUBLIC|ACC_STATIC|ACC_FINAL,field(i),obj(RO),null,null));
            MethodNode maker=new MethodNode(ACC_PRIVATE|ACC_STATIC|ACC_SYNTHETIC,factory,desc,null,null);
            if(blocks){String clazz=i<DECOR?NEW_CLASS:i<SMALL?CONNECT:i<9?WIDE:B+"LargeStoveBlock";maker.visitTypeInsn(NEW,clazz);maker.visitInsn(DUP);maker.visitMethodInsn(INVOKESTATIC,MB,"stoveProperties","()"+obj(PROPS),false);if(i<DECOR)push(maker,i);maker.visitMethodInsn(INVOKESPECIAL,clazz,"<init>","("+obj(PROPS)+(i<DECOR?"I":"")+")V",false);}
            else {maker.visitTypeInsn(NEW,MC+"world/item/BlockItem");maker.visitInsn(DUP);maker.visitFieldInsn(GETSTATIC,MB,field(i),obj(RO));maker.visitMethodInsn(INVOKEVIRTUAL,RO,"get","()Ljava/lang/Object;",false);maker.visitTypeInsn(CHECKCAST,BLOCK);maker.visitTypeInsn(NEW,ITEM+"$Properties");maker.visitInsn(DUP);maker.visitMethodInsn(INVOKESPECIAL,ITEM+"$Properties","<init>","()V",false);maker.visitMethodInsn(INVOKESPECIAL,MC+"world/item/BlockItem","<init>","("+obj(BLOCK)+obj(ITEM+"$Properties")+")V",false);}
            maker.visitInsn(ARETURN);n.methods.add(maker);
            Object[] args=template.bsmArgs.clone();args[1]=new Handle(H_INVOKESTATIC,n.name,factory,desc,false);InsnList add=new InsnList();add.add(new FieldInsnNode(GETSTATIC,n.name,reg,obj(DR)));add.add(new LdcInsnNode(IDS[i]));add.add(new InvokeDynamicInsnNode(template.name,template.desc,template.bsm,args));add.add(call(INVOKEVIRTUAL,DR,"register","(Ljava/lang/String;Ljava/util/function/Supplier;)"+obj(RO)));add.add(new FieldInsnNode(PUTSTATIC,n.name,field(i),obj(RO)));init.instructions.insertBefore(ret,add);
        }
    }
    static void extendEntityType(ClassNode n,int start,int end){MethodNode m=method(n,start==0?"lambda$static$0":"lambda$static$1");TypeInsnNode array=null;MethodInsnNode builder=null;for(AbstractInsnNode x:m.instructions.toArray()){
        if(x instanceof TypeInsnNode t && t.getOpcode()==ANEWARRAY && t.desc.equals(BLOCK))array=t;
        if(x instanceof MethodInsnNode t && t.owner.endsWith("BlockEntityType$Builder")&&t.name.equals("m_155273_"))builder=t;
    }if(array==null||builder==null||prevReal(array).getOpcode()!=ICONST_1)throw new IllegalStateException("Unexpected BE registration pattern");m.instructions.set(prevReal(array),new LdcInsnNode(1+end-start));InsnList l=new InsnList();for(int i=start;i<end;i++){l.add(new InsnNode(DUP));push(l,i-start+1);l.add(new FieldInsnNode(GETSTATIC,MB,field(i),obj(RO)));l.add(call(INVOKEVIRTUAL,RO,"get","()Ljava/lang/Object;"));l.add(new TypeInsnNode(CHECKCAST,BLOCK));l.add(new InsnNode(AASTORE));}m.instructions.insertBefore(builder,l);}
    static void extendClientCutout(ClassNode n) {
        MethodNode m=method(n,"lambda$onClientSetup$0");AbstractInsnNode ret=Arrays.stream(m.instructions.toArray()).filter(x->x.getOpcode()==RETURN).findFirst().orElseThrow();InsnList l=new InsnList();
        for(int i=0;i<IDS.length;i++) {if(i!=5&&i!=7)continue;l.add(new FieldInsnNode(GETSTATIC,MB,field(i),obj(RO)));l.add(call(INVOKEVIRTUAL,RO,"get","()Ljava/lang/Object;"));l.add(new TypeInsnNode(CHECKCAST,BLOCK));l.add(call(INVOKESTATIC,MC+"client/renderer/RenderType","m_110463_","()"+obj(MC+"client/renderer/RenderType")));l.add(call(INVOKESTATIC,MC+"client/renderer/ItemBlockRenderTypes","setRenderLayer","("+obj(BLOCK)+obj(MC+"client/renderer/RenderType")+")V"));}m.instructions.insertBefore(ret,l);
    }
    static byte[] generateSubclass(Path shapes)throws Exception {
        List<double[]>[][] boxes=new List[DECOR][2];for(int i=0;i<DECOR;i++)for(int j=0;j<2;j++)boxes[i][j]=new ArrayList<>();
        for(String line:Files.readAllLines(shapes)){if(line.isBlank())continue;String[] s=line.split(" ");double[] b=new double[6];for(int k=0;k<6;k++)b[k]=Double.parseDouble(s[k+2]);boxes[Integer.parseInt(s[0])][Integer.parseInt(s[1])].add(b);}
        String superName=B+"SmallStoveBlock",array="[[["+obj(SHAPE);ClassWriter w=new ClassWriter(ClassWriter.COMPUTE_MAXS|ClassWriter.COMPUTE_FRAMES);w.visit(V17,ACC_PUBLIC|ACC_FINAL|ACC_SUPER,NEW_CLASS,null,superName,null);w.visitField(ACC_PRIVATE|ACC_FINAL,"style","I",null,null).visitEnd();w.visitField(ACC_PRIVATE|ACC_STATIC|ACC_FINAL,"SHAPES",array,null,null).visitEnd();
        MethodVisitor mv=w.visitMethod(ACC_PUBLIC,"<init>","("+obj(PROPS)+"I)V",null,null);mv.visitCode();mv.visitVarInsn(ALOAD,0);mv.visitVarInsn(ALOAD,1);mv.visitMethodInsn(INVOKESPECIAL,superName,"<init>","("+obj(PROPS)+")V",false);mv.visitVarInsn(ALOAD,0);mv.visitVarInsn(ILOAD,2);mv.visitFieldInsn(PUTFIELD,NEW_CLASS,"style","I");mv.visitInsn(RETURN);mv.visitMaxs(0,0);mv.visitEnd();
        mv=w.visitMethod(ACC_PUBLIC,"m_5940_","("+obj(STATE)+obj(MC+"world/level/BlockGetter")+obj(MC+"core/BlockPos")+obj(MC+"world/phys/shapes/CollisionContext")+")"+obj(SHAPE),null,null);mv.visitCode();
        mv.visitFieldInsn(GETSTATIC,NEW_CLASS,"SHAPES",array);mv.visitVarInsn(ALOAD,0);mv.visitFieldInsn(GETFIELD,NEW_CLASS,"style","I");mv.visitInsn(AALOAD);
        mv.visitVarInsn(ALOAD,1);mv.visitFieldInsn(GETSTATIC,B+"AbstractStoveBlock","OPEN",obj(MC+"world/level/block/state/properties/BooleanProperty"));mv.visitMethodInsn(INVOKEVIRTUAL,STATE,"m_61143_","("+obj(PROP)+")Ljava/lang/Comparable;",false);mv.visitTypeInsn(CHECKCAST,"java/lang/Boolean");mv.visitMethodInsn(INVOKEVIRTUAL,"java/lang/Boolean","booleanValue","()Z",false);mv.visitInsn(AALOAD);
        mv.visitVarInsn(ALOAD,1);mv.visitFieldInsn(GETSTATIC,B+"AbstractStoveBlock","FACING",obj(MC+"world/level/block/state/properties/DirectionProperty"));mv.visitMethodInsn(INVOKEVIRTUAL,STATE,"m_61143_","("+obj(PROP)+")Ljava/lang/Comparable;",false);mv.visitTypeInsn(CHECKCAST,DIR);mv.visitMethodInsn(INVOKEVIRTUAL,DIR,"ordinal","()I",false);mv.visitInsn(AALOAD);mv.visitInsn(ARETURN);mv.visitMaxs(0,0);mv.visitEnd();
        mv=w.visitMethod(ACC_STATIC,"<clinit>","()V",null,null);mv.visitCode();push(mv,DECOR);push(mv,2);push(mv,6);mv.visitMultiANewArrayInsn(array,3);mv.visitFieldInsn(PUTSTATIC,NEW_CLASS,"SHAPES",array);
        // Direction enum order: DOWN, UP, NORTH, SOUTH, WEST, EAST. Vertical indices are safe north fallbacks.
        int[] turns={0,0,0,2,3,1};for(int i=0;i<DECOR;i++)for(int j=0;j<2;j++)for(int d=0;d<6;d++){
            List<double[]> list=boxes[i][j];if(list.isEmpty())throw new IllegalArgumentException("Empty shape");mv.visitFieldInsn(GETSTATIC,NEW_CLASS,"SHAPES",array);push(mv,i);mv.visitInsn(AALOAD);push(mv,j);mv.visitInsn(AALOAD);push(mv,d);
            emitBox(mv,list.get(0),turns[d]);push(mv,list.size()-1);mv.visitTypeInsn(ANEWARRAY,SHAPE);for(int k=1;k<list.size();k++){mv.visitInsn(DUP);push(mv,k-1);emitBox(mv,list.get(k),turns[d]);mv.visitInsn(AASTORE);}mv.visitMethodInsn(INVOKESTATIC,SHAPES,"m_83124_","("+obj(SHAPE)+"["+obj(SHAPE)+")"+obj(SHAPE),false);mv.visitInsn(AASTORE);
        }mv.visitInsn(RETURN);mv.visitMaxs(0,0);mv.visitEnd();w.visitEnd();byte[] b=w.toByteArray();verify(b);return b;
    }
    static void emitBox(MethodVisitor mv,double[] v,int n){double x0=v[0],y0=v[1],z0=v[2],x1=v[3],y1=v[4],z1=v[5];for(int i=0;i<n;i++){double a=16-z1,b=16-z0;z0=x0;z1=x1;x0=a;x1=b;}for(double f:new double[]{x0,y0,z0,x1,y1,z1})mv.visitLdcInsn(f);mv.visitMethodInsn(INVOKESTATIC,BLOCK,"m_49796_","(DDDDDD)"+obj(SHAPE),false);}
    static byte[] generateWide()throws Exception{
        String superName=B+"LargeStoveBlock";
        ClassWriter w=new ClassWriter(ClassWriter.COMPUTE_MAXS|ClassWriter.COMPUTE_FRAMES);
        w.visit(V17,ACC_PUBLIC|ACC_FINAL|ACC_SUPER,WIDE,null,superName,null);
        MethodVisitor m=w.visitMethod(ACC_PUBLIC,"<init>","("+obj(PROPS)+")V",null,null);m.visitCode();
        m.visitVarInsn(ALOAD,0);m.visitVarInsn(ALOAD,1);m.visitMethodInsn(INVOKESPECIAL,superName,"<init>","("+obj(PROPS)+")V",false);m.visitInsn(RETURN);m.visitMaxs(0,0);m.visitEnd();
        // Both the legacy single fireplace and the new connected models share the one-hour policy.
        m=w.visitMethod(ACC_PUBLIC|ACC_STATIC,"isFireplace","("+obj(STATE)+")Z",null,null);m.visitCode();
        m.visitVarInsn(ALOAD,0);m.visitMethodInsn(INVOKEVIRTUAL,STATE,"m_60734_","()"+obj(BLOCK),false);
        m.visitTypeInsn(INSTANCEOF,WIDE);Label modular=new Label();m.visitJumpInsn(IFEQ,modular);m.visitInsn(ICONST_1);m.visitInsn(IRETURN);m.visitLabel(modular);
        m.visitVarInsn(ALOAD,0);m.visitMethodInsn(INVOKEVIRTUAL,STATE,"m_60734_","()"+obj(BLOCK),false);m.visitTypeInsn(INSTANCEOF,CONNECT);
        m.visitInsn(IRETURN);m.visitMaxs(0,0);m.visitEnd();
        // Use the ordinary block's animated campfire sound, not the additional custom stove loop.
        String abe=B+"entity/AbstractStoveBlockEntity";
        m=w.visitMethod(ACC_PUBLIC|ACC_STATIC,"usesCustomStoveAudio","("+obj(abe)+")Z",null,null);m.visitCode();
        m.visitVarInsn(ALOAD,0);m.visitMethodInsn(INVOKEVIRTUAL,abe,"m_58900_","()"+obj(STATE),false);m.visitMethodInsn(INVOKESTATIC,WIDE,"isFireplace","("+obj(STATE)+")Z",false);
        Label normal=new Label();m.visitJumpInsn(IFEQ,normal);m.visitInsn(ICONST_0);m.visitInsn(IRETURN);m.visitLabel(normal);
        m.visitVarInsn(ALOAD,0);m.visitMethodInsn(INVOKESTATIC,"com/daldon/cozywoodstoves/audio/AudioLitCompat","isLit","("+obj(abe)+")Z",false);m.visitInsn(IRETURN);m.visitMaxs(0,0);m.visitEnd();
        w.visitEnd();byte[] b=w.toByteArray();verify(b);return b;
    }
    static byte[] generateConnected()throws Exception{
        String superName=B+"SmallStoveBlock", bool=MC+"world/level/block/state/properties/BooleanProperty", dirProp=MC+"world/level/block/state/properties/DirectionProperty", builder=MC+"world/level/block/state/StateDefinition$Builder", pos=MC+"core/BlockPos", level=MC+"world/level/LevelAccessor", context=MC+"world/item/context/BlockPlaceContext", blockGetter=MC+"world/level/BlockGetter";
        String ss="("+obj(PROP)+")Ljava/lang/Comparable;", set="("+obj(PROP)+"Ljava/lang/Comparable;)Ljava/lang/Object;", refreshDesc="("+obj(STATE)+obj(level)+obj(pos)+")"+obj(STATE);
        ClassWriter w=new ClassWriter(ClassWriter.COMPUTE_MAXS|ClassWriter.COMPUTE_FRAMES);
        w.visit(V17,ACC_PUBLIC|ACC_FINAL|ACC_SUPER,CONNECT,null,superName,null);
        for(String prop:List.of("JOIN_LEFT","JOIN_RIGHT"))w.visitField(ACC_PUBLIC|ACC_STATIC|ACC_FINAL,prop,obj(bool),null,null).visitEnd();
        w.visitField(ACC_PRIVATE|ACC_STATIC|ACC_FINAL,"FULL",obj(SHAPE),null,null).visitEnd();
        MethodVisitor m=w.visitMethod(ACC_STATIC,"<clinit>","()V",null,null);m.visitCode();
        for(String side:List.of("LEFT","RIGHT")){
            m.visitLdcInsn("join_"+side.toLowerCase(Locale.ROOT));m.visitMethodInsn(INVOKESTATIC,bool,"m_61465_","(Ljava/lang/String;)"+obj(bool),false);m.visitFieldInsn(PUTSTATIC,CONNECT,"JOIN_"+side,obj(bool));
        }
        emitBox(m,new double[]{0,0,0,16,16,16},0);m.visitFieldInsn(PUTSTATIC,CONNECT,"FULL",obj(SHAPE));m.visitInsn(RETURN);m.visitMaxs(0,0);m.visitEnd();
        m=w.visitMethod(ACC_PUBLIC,"<init>","("+obj(PROPS)+")V",null,null);m.visitCode();m.visitVarInsn(ALOAD,0);m.visitVarInsn(ALOAD,1);m.visitMethodInsn(INVOKESPECIAL,superName,"<init>","("+obj(PROPS)+")V",false);
        m.visitVarInsn(ALOAD,0);m.visitVarInsn(ALOAD,0);m.visitMethodInsn(INVOKEVIRTUAL,CONNECT,"m_49966_","()"+obj(STATE),false);
        for(String side:List.of("LEFT","RIGHT")){
            m.visitFieldInsn(GETSTATIC,CONNECT,"JOIN_"+side,obj(bool));m.visitInsn(ICONST_0);m.visitMethodInsn(INVOKESTATIC,"java/lang/Boolean","valueOf","(Z)Ljava/lang/Boolean;",false);m.visitMethodInsn(INVOKEVIRTUAL,STATE,"m_61124_",set,false);m.visitTypeInsn(CHECKCAST,STATE);
        }
        m.visitMethodInsn(INVOKEVIRTUAL,CONNECT,"m_49959_","("+obj(STATE)+")V",false);m.visitInsn(RETURN);m.visitMaxs(0,0);m.visitEnd();
        m=w.visitMethod(ACC_PROTECTED,"m_7926_","("+obj(builder)+")V",null,null);m.visitCode();m.visitVarInsn(ALOAD,0);m.visitVarInsn(ALOAD,1);m.visitMethodInsn(INVOKESPECIAL,superName,"m_7926_","("+obj(builder)+")V",false);
        m.visitVarInsn(ALOAD,1);m.visitInsn(ICONST_2);m.visitTypeInsn(ANEWARRAY,PROP);
        for(int i=0;i<2;i++){m.visitInsn(DUP);push(m,i);m.visitFieldInsn(GETSTATIC,CONNECT,i==0?"JOIN_LEFT":"JOIN_RIGHT",obj(bool));m.visitInsn(AASTORE);}
        m.visitMethodInsn(INVOKEVIRTUAL,builder,"m_61104_","(["+obj(PROP)+")"+obj(builder),false);m.visitInsn(POP);m.visitInsn(RETURN);m.visitMaxs(0,0);m.visitEnd();
        m=w.visitMethod(ACC_PUBLIC,"m_5940_","("+obj(STATE)+obj(blockGetter)+obj(pos)+obj(MC+"world/phys/shapes/CollisionContext")+")"+obj(SHAPE),null,null);m.visitCode();m.visitFieldInsn(GETSTATIC,CONNECT,"FULL",obj(SHAPE));m.visitInsn(ARETURN);m.visitMaxs(0,0);m.visitEnd();
        // Compare precise block identity and facing, not just class: glass connects to glass only.
        m=w.visitMethod(ACC_PRIVATE|ACC_STATIC,"matches","("+obj(STATE)+obj(STATE)+")Z",null,null);m.visitCode();
        m.visitVarInsn(ALOAD,0);m.visitMethodInsn(INVOKEVIRTUAL,STATE,"m_60734_","()"+obj(BLOCK),false);m.visitVarInsn(ALOAD,1);m.visitMethodInsn(INVOKEVIRTUAL,STATE,"m_60734_","()"+obj(BLOCK),false);Label no=new Label();m.visitJumpInsn(IF_ACMPNE,no);
        for(int i=0;i<2;i++){m.visitVarInsn(ALOAD,i);m.visitFieldInsn(GETSTATIC,B+"AbstractStoveBlock","FACING",obj(dirProp));m.visitMethodInsn(INVOKEVIRTUAL,STATE,"m_61143_",ss,false);}
        m.visitJumpInsn(IF_ACMPNE,no);m.visitInsn(ICONST_1);m.visitInsn(IRETURN);m.visitLabel(no);m.visitInsn(ICONST_0);m.visitInsn(IRETURN);m.visitMaxs(0,0);m.visitEnd();
        // Recompute both joins from the real world whenever placed or a neighbor changes.
        m=w.visitMethod(ACC_PRIVATE|ACC_STATIC,"refresh",refreshDesc,null,null);m.visitCode();m.visitVarInsn(ALOAD,0);m.visitFieldInsn(GETSTATIC,B+"AbstractStoveBlock","FACING",obj(dirProp));m.visitMethodInsn(INVOKEVIRTUAL,STATE,"m_61143_",ss,false);m.visitTypeInsn(CHECKCAST,DIR);m.visitVarInsn(ASTORE,3);
        for(int i=0;i<2;i++){
            m.visitVarInsn(ALOAD,0);m.visitFieldInsn(GETSTATIC,CONNECT,i==0?"JOIN_LEFT":"JOIN_RIGHT",obj(bool));
            m.visitVarInsn(ALOAD,0);m.visitVarInsn(ALOAD,1);m.visitVarInsn(ALOAD,2);m.visitVarInsn(ALOAD,3);
            // Counterclockwise = the local negative-X side for a north-facing model.
            m.visitMethodInsn(INVOKEVIRTUAL,DIR,i==0?"m_122428_":"m_122427_","()"+obj(DIR),false);
            m.visitMethodInsn(INVOKEVIRTUAL,pos,"m_121945_","("+obj(DIR)+")"+obj(pos),false);
            m.visitMethodInsn(INVOKEINTERFACE,level,"m_8055_","("+obj(pos)+")"+obj(STATE),true);
            m.visitMethodInsn(INVOKESTATIC,CONNECT,"matches","("+obj(STATE)+obj(STATE)+")Z",false);
            m.visitMethodInsn(INVOKESTATIC,"java/lang/Boolean","valueOf","(Z)Ljava/lang/Boolean;",false);
            m.visitMethodInsn(INVOKEVIRTUAL,STATE,"m_61124_",set,false);m.visitTypeInsn(CHECKCAST,STATE);m.visitVarInsn(ASTORE,0);
        }
        m.visitVarInsn(ALOAD,0);m.visitInsn(ARETURN);m.visitMaxs(0,0);m.visitEnd();
        m=w.visitMethod(ACC_PUBLIC,"m_5573_","("+obj(context)+")"+obj(STATE),null,null);m.visitCode();m.visitVarInsn(ALOAD,0);m.visitVarInsn(ALOAD,1);m.visitMethodInsn(INVOKESPECIAL,superName,"m_5573_","("+obj(context)+")"+obj(STATE),false);
        m.visitVarInsn(ALOAD,1);m.visitMethodInsn(INVOKEVIRTUAL,context,"m_43725_","()"+obj(MC+"world/level/Level"),false);m.visitVarInsn(ALOAD,1);m.visitMethodInsn(INVOKEVIRTUAL,context,"m_8083_","()"+obj(pos),false);
        m.visitMethodInsn(INVOKESTATIC,CONNECT,"refresh",refreshDesc,false);m.visitInsn(ARETURN);m.visitMaxs(0,0);m.visitEnd();
        m=w.visitMethod(ACC_PUBLIC,"m_7417_","("+obj(STATE)+obj(DIR)+obj(STATE)+obj(level)+obj(pos)+obj(pos)+")"+obj(STATE),null,null);m.visitCode();
        m.visitVarInsn(ALOAD,1);m.visitVarInsn(ALOAD,4);m.visitVarInsn(ALOAD,5);m.visitMethodInsn(INVOKESTATIC,CONNECT,"refresh",refreshDesc,false);m.visitInsn(ARETURN);m.visitMaxs(0,0);m.visitEnd();
        w.visitEnd();byte[] b=w.toByteArray();verify(b);return b;
    }
    static void hideLegacy(ClassNode n){
        MethodNode m=method(n,"lambda$static$1");AbstractInsnNode first=m.instructions.toArray()[0];InsnList l=new InsnList();LabelNode skip=new LabelNode(),normal=new LabelNode();
        for(int i:List.of(7,8)){l.add(new VarInsnNode(ALOAD,1));l.add(new FieldInsnNode(GETSTATIC,MI,field(i),obj(RO)));l.add(new JumpInsnNode(IF_ACMPEQ,skip));}
        l.add(new JumpInsnNode(GOTO,normal));l.add(skip);l.add(new FrameNode(F_SAME,0,null,0,null));l.add(new InsnNode(RETURN));l.add(normal);l.add(new FrameNode(F_SAME,0,null,0,null));m.instructions.insertBefore(first,l);
    }
    static void changeDuration(ClassNode n,boolean large){
        MethodNode m=method(n,large?"serverTickLarge":"serverTick");int count=0;
        for(AbstractInsnNode x:m.instructions.toArray())if(x.getOpcode()==ICONST_3&&(nextReal(x).getOpcode()==IREM||nextReal(x).getOpcode()==IDIV)){
            InsnList add=new InsnList();add.add(new InsnNode(ICONST_3));add.add(new VarInsnNode(ALOAD,2));add.add(call(INVOKESTATIC,WIDE,"isFireplace","("+obj(STATE)+")Z"));add.add(new InsnNode(IADD));m.instructions.insertBefore(x,add);m.instructions.remove(x);count++;
        }
        if(count!=(large?4:2))throw new IllegalStateException("Unexpected burn divisor count "+count);
    }
    static void changeAudio(ClassNode n){
        MethodNode m=method(n,"onTick");for(AbstractInsnNode x:m.instructions.toArray())if(x instanceof MethodInsnNode a&&a.owner.equals("com/daldon/cozywoodstoves/audio/AudioLitCompat")&&a.name.equals("isLit")){
            a.owner=WIDE;a.name="usesCustomStoveAudio";return;
        }throw new IllegalStateException("Could not isolate stove custom loop");
    }
    public static void main(String[] args)throws Exception{if(args.length!=3)throw new IllegalArgumentException("base.jar shapes.tsv output-directory");Path output=Path.of(args[2]);try(ZipFile z=new ZipFile(args[0])){
        for(String c:List.of(B+"AbstractStoveBlock", B+"LargeStoveBlock",MB,MI,BE,P+"client/ClientSetup",CORE+"ModCreativeTabs",B+"entity/AbstractStoveBlockEntity",B+"entity/LargeStoveBlockEntity","com/daldon/cozywoodstoves/audio/ClientSounds")){ClassNode n=read(z,c);if(c.equals(MB))extendRegistry(n,true);else if(c.equals(MI))extendRegistry(n,false);else if(c.equals(BE)){extendEntityType(n,0,SMALL);extendEntityType(n,SMALL,IDS.length);}else if(c.endsWith("/ClientSetup"))extendClientCutout(n);else if(c.endsWith("/ModCreativeTabs"))hideLegacy(n);else if(c.endsWith("/ClientSounds"))changeAudio(n);else if(c.endsWith("/AbstractStoveBlockEntity"))changeDuration(n,false);else if(c.endsWith("/LargeStoveBlockEntity"))changeDuration(n,true);else suppressFuel(n);Path p=output.resolve(c+".class");Files.createDirectories(p.getParent());Files.write(p,write(n));System.out.println("Patched and verified "+c);}
        Path p=output.resolve(NEW_CLASS+".class");Files.createDirectories(p.getParent());Files.write(p,generateSubclass(Path.of(args[1])));System.out.println("Generated and verified "+NEW_CLASS);Files.write(output.resolve(WIDE+".class"),generateWide());System.out.println("Generated and verified "+WIDE);Files.write(output.resolve(CONNECT+".class"),generateConnected());System.out.println("Generated and verified "+CONNECT);
    }}
}
