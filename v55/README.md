# Cozy Wood Stoves v55 — Cast iron and glass

Forge 1.20.1. The original v52 base mod is required locally; no original base assets or binaries are redistributed here. The authoring script extracts the authorized original model and its firewood stack at build time. Generates the new/updated stove registry and geometry.

- Four new cast iron stove models with opening translucent glass doors.
- Separate glass variations of original small and large stoves, keeping original outlines and registry IDs.
- The fireplace is a single 1×1×1 block with a flush top and no chimney collar, connecting horizontally to matching, same-facing neighbors.
- Left and right fireplace states mirror the door hinges at the ends of a connected pair.
- Glass and iron-fender fireplaces retain separate fuel per block, a 60-minute burn at full fuel (20 TPS), and ordinary campfire sound.
- Existing legacy wide fireplaces remain registered and loadable but are not listed in creative or craftable.
- Stoves retain 45 minutes at full fuel and the fuel-added notification is suppressed. New geometry uses scaled actual firelog stack with spruce, oak and pine faces.

## Local build

Supply the exact authorized base v52 JAR in `inputs/CozyWoodStoves_v52_45min.jar` (SHA-256 `f0d24fc1da1ff525bad0bfdac50dd832713000f3f5d05fb2eb661e303fd9d635`). Python with Pillow and JDK 21 required; generated classes target Java 17.

```sh
python3 design_v55_final.py
java --add-exports java.base/jdk.internal.org.objectweb.asm=ALL-UNNAMED --add-exports java.base/jdk.internal.org.objectweb.asm.tree=ALL-UNNAMED --add-exports java.base/jdk.internal.org.objectweb.asm.tree.analysis=ALL-UNNAMED StoveCollectionPatch55.java inputs/CozyWoodStoves_v52_45min.jar v55_shapes.tsv v55_classes
python3 assemble_v55.py inputs/CozyWoodStoves_v52_45min.jar v55_classes v55_overlay CozyWoodStoves_Forge_1.20.1_v55.jar
```

Static verification passed for all 5,472 added blockstates, model layer selection, resource paths, registry wiring and burn math. Live client and dedicated server verification remains required. Preview script renders the actual model geometry from generated resources (Pillow and NumPy).
