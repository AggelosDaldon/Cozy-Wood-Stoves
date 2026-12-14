import java.nio.file.*;
import java.util.*;
import java.util.zip.*;
import jdk.internal.org.objectweb.asm.*;
import jdk.internal.org.objectweb.asm.tree.*;

/** Patch only the v52 stove fuel decrement, preserving fuel capacity and other behavior. */
public class BurnTimePatch implements Opcodes {
    private static final String PREFIX = "io/github/samispoggers/functional_stoves/block/entity/";
    private static final String SMALL = PREFIX + "AbstractStoveBlockEntity.class";
    private static final String LARGE = PREFIX + "LargeStoveBlockEntity.class";
    private static byte[] patch(byte[] original, String method, Map<String,String> fuelToBurned) {
        ClassReader reader = new ClassReader(original);
        ClassNode node = new ClassNode();
        reader.accept(node, 0);
        Set<String> seen = new HashSet<>();
        for (MethodNode m : node.methods) {
            if (!m.name.equals(method)) continue;
            for (AbstractInsnNode n : m.instructions.toArray()) {
                if (!(n instanceof FieldInsnNode f) || f.getOpcode() != GETFIELD || !f.owner.equals(node.name) || !fuelToBurned.containsKey(f.name)) continue;
                AbstractInsnNode one = n.getNext();
                if (one == null || one.getOpcode() != ICONST_1) continue;
                AbstractInsnNode sub = one.getNext();
                if (sub == null || sub.getOpcode() != ISUB) continue;
                if (!(sub.getNext() instanceof FieldInsnNode put) || put.getOpcode() != PUTFIELD || !put.owner.equals(f.owner) || !put.name.equals(f.name)) continue;
                if (!seen.add(f.name)) throw new IllegalStateException("Duplicate fuel decrement: " + f.name);
                // Subtract 1 only every third burning tick. The existing burn counter
                // still advances each tick, preserving charcoal timing and saved fuel units.
                InsnList delta = new InsnList();
                delta.add(new VarInsnNode(ALOAD, 3));
                delta.add(new FieldInsnNode(GETFIELD, node.name, fuelToBurned.get(f.name), "I"));
                delta.add(new InsnNode(ICONST_3));
                delta.add(new InsnNode(IREM));
                delta.add(new InsnNode(ICONST_1));
                delta.add(new InsnNode(IADD));
                delta.add(new InsnNode(ICONST_3));
                delta.add(new InsnNode(IDIV));
                m.instructions.insertBefore(one, delta);
                m.instructions.remove(one);
            }
        }
        if (!seen.equals(fuelToBurned.keySet())) throw new IllegalStateException("Unexpected base class: " + node.name + " patched " + seen);
        ClassWriter writer = new ClassWriter(reader, ClassWriter.COMPUTE_MAXS);
        node.accept(writer);
        return writer.toByteArray();
    }
    public static void main(String[] args) throws Exception {
        if (args.length != 2) throw new IllegalArgumentException("Usage: BurnTimePatch input.jar output.jar");
        Path input = Path.of(args[0]), output = Path.of(args[1]);
        if (input.toAbsolutePath().normalize().equals(output.toAbsolutePath().normalize())) throw new IllegalArgumentException("Use different input and output files");
        Set<String> patched = new HashSet<>();
        try (ZipFile source = new ZipFile(input.toFile()); ZipOutputStream target = new ZipOutputStream(Files.newOutputStream(output))) {
            Enumeration<? extends ZipEntry> entries = source.entries();
            while (entries.hasMoreElements()) {
                ZipEntry old = entries.nextElement();
                byte[] bytes;
                try (var stream = source.getInputStream(old)) { bytes = stream.readAllBytes(); }
                if (old.getName().equals(SMALL)) {
                    bytes = patch(bytes, "serverTick", Map.of("fuelTicks", "totalBurnedTicksInCurrentCycle")); patched.add(SMALL);
                } else if (old.getName().equals(LARGE)) {
                    bytes = patch(bytes, "serverTickLarge", Map.of("leftFuelTicks", "leftBurnedTicks", "rightFuelTicks", "rightBurnedTicks")); patched.add(LARGE);
                }
                ZipEntry entry = new ZipEntry(old.getName());
                entry.setTime(old.getTime());
                if (old.getComment() != null) entry.setComment(old.getComment());
                target.putNextEntry(entry); target.write(bytes); target.closeEntry();
            }
            if (!patched.equals(Set.of(SMALL, LARGE))) throw new IllegalStateException("Missing required stove classes");
        } catch (Exception e) { Files.deleteIfExists(output); throw e; }
    }
}
