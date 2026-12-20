# Cozy Wood Stoves v57 — Fixed fender and staged firewood

Forge 1.20.1. Requires the exact authorized v56 build (SHA-256 `b148e4162effe340af67a4d173e1bac0c72d1cee46fb31f0c4657a28458473b8`). No base assets or binaries are included here.

- Iron fender and legacy wide iron fender are fixed, not doors. The rails reach the connecting edge and omit internal uprights, handles and hinges. Fuel, light, extinguish and charcoal interactions retain the parent implementation. Glass variants still open normally.
- All stove fireboxes have compact spruce/oak/pine logs, three stable position-based layouts, staged scorch textures and shrinking geometry/coal footprint with remaining fuel. Both halves of wide stoves and connected fireplace end blocks draw their logs toward the join. Fuel and burn timing unchanged; char appearance is calculated while lit, not persisted as separate history.
- Tall stove sides eliminate overlapping garnish. Four raised legs, compressed firebox body and matching outline shape retain the 16-unit height and top pipe connection.
- No registry, recipes, audio or existing block-state properties changed. Blockstate model references now select weighted alternatives for each nonempty fuel level.

## Build
Use Python 3 + Pillow and a JDK (21 recommended). From this directory:

```sh
export E1=java.base/jdk.internal.org.objectweb.asm=ALL-UNNAMED
export E2=java.base/jdk.internal.org.objectweb.asm.tree=ALL-UNNAMED
export E3=java.base/jdk.internal.org.objectweb.asm.tree.analysis=ALL-UNNAMED
mkdir -p classes build
java --add-exports "$E1" --add-exports "$E2" --add-exports "$E3" StovePolish57.java CozyWoodStoves_Forge_1.20.1_v56.jar classes
javac --add-exports "$E1" --add-exports "$E2" --add-exports "$E3" -d build ../v55/StoveCollectionPatch55.java TallShape57.java
java --add-exports "$E1" --add-exports "$E2" --add-exports "$E3" -cp build TallShape57 v57_shapes.tsv classes
python3 patch_v57.py CozyWoodStoves_Forge_1.20.1_v56.jar CozyWoodStoves_Forge_1.20.1_v57.jar classes
```

Verified archive integrity, JVM ASM BasicVerifier on generated classes, every modified model's textures and bounds, model references, fixed fender equality between open/closed state, and rendered previews from the resulting JAR. Live Forge client/server testing remains outstanding.
