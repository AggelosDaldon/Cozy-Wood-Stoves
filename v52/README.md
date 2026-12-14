# CozyWoodStoves v52 restoration

The canonical baseline is the owner's original `CozyWoodStoves_v52_Fixed (1).jar` for Forge 1.20.1 (mod ID `cozywoodstoves`, 7,190 ZIP entries, SHA-256 `e4f8e72b84e25b2a6b2854b1c09665852bf2a9f71c8dbb27d601d812bd9961f4`). The earlier Gradle scaffold under `src/` is a different, incomplete mod and must not be built or distributed as v52.

The original v52 source workspace is not available in this repository. This is a reproducible binary restoration, not a reconstruction of the original Java source. Place the exact original unmodified JAR at `v52/base.jar` (not the patched output). The GitHub Actions workflow verifies its hash, patches only the two stove entity classes and checks that every other ZIP entry is unchanged. The base JAR is not yet committed; until it is supplied, no artifact is produced.

The patch makes a full five-firelog chamber burn for 45 minutes at 20 TPS by consuming one stored fuel unit every three active burning ticks, rather than every tick. Both large stove chambers are independent. Existing fuel capacity, wood levels, saved data format, registry names, sounds, models and other resources are preserved.

Local patch command (JDK 21 used only for the patch tool, not for Minecraft):
```sh
java --add-exports java.base/jdk.internal.org.objectweb.asm=ALL-UNNAMED --add-exports java.base/jdk.internal.org.objectweb.asm.tree=ALL-UNNAMED v52/BurnTimePatch.java v52/base.jar CozyWoodStoves_v52_45min.jar
```

The existing mod attribution and license metadata remain unchanged. The patched JAR has been compared with the base at the ZIP-entry level, but not tested in Minecraft.
