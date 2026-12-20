# Cozy Wood Stoves v53 – Stove Collection & Fireplace

This version adds five original models to **the full v52 45-minute build** (`CozyWoodStoves_v52_45min.jar`), preserving its namespace, existing models, registry IDs, audio, tools, firewood stacks, chopping stumps, and cooking grill. The new blocks reuse the small stove's existing fuel, NBT, charcoal, ignition, door and burn-time behavior. The free-standing stoves have hinged firebox doors, and the one-block fireplace insert has a hinged iron screen for custom surrounds. The cooking range has decorative upper plates and a fixed decorative secondary panel; no additional cooking inventory. Heat/cooking compatibility tags follow the existing small stove. Only the successful fuel-added actionbar notification is suppressed. Warnings are preserved.

This directory contains original geometry, a registry integration/bytecode patch generator and an assembly script; it does **not** redistribute the original third-party binary, textures, sounds or decompiled source. The models reference textures that are already installed in the user's v52 JAR. Apply locally only to an authorized copy of the exact base.

## Build locally

Requires Java 21 (source-file compiler) and Python 3; resulting classes target Java 17 and Forge 1.20.1. From this directory:

```sh
python3 -m zipfile -e new-models.zip overlay
java --add-exports java.base/jdk.internal.org.objectweb.asm=ALL-UNNAMED \
  --add-exports java.base/jdk.internal.org.objectweb.asm.tree=ALL-UNNAMED \
  --add-exports java.base/jdk.internal.org.objectweb.asm.tree.analysis=ALL-UNNAMED \
  StoveCollectionPatch.java CozyWoodStoves_v52_45min.jar v53_shapes.tsv classes
python3 assemble_v53.py CozyWoodStoves_v52_45min.jar classes overlay CozyWoodStoves_Forge_1.20.1_v53_Stoves_Fireplace.jar
```

Exact base checksum: `f0d24fc1da1ff525bad0bfdac50dd832713000f3f5d05fb2eb661e303fd9d635`.

The patch is structurally verified with ASM BasicVerifier; the assembly checks ZIP integrity, every previous entry, original burn-time class bytes, all 1,440 new states, recipes, model and texture references. Client and dedicated-server runtime tests are still required. Models use instantaneous hinged door states, not animated rotation. Outside-cell door projections are non-solid.
