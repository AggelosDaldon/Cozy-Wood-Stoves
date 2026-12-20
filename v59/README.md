# Cozy Wood Stoves v59 — Continuous fires and concealed chimneys

Forge 1.20.1. Requires the exact authorized v58 JAR (SHA-256 `41c43fcde92e6e3b721906ed9cd5b6ee0ba7a3752dce33225e90ecc7b85c9071`). No base assets or binaries are included.

- Larger cross-stacked firewood and a shared seamless animated fire texture for double stove chambers and joined fireplaces. Individual fuel inventories, charring, ember stages, and independent doors are preserved.
- Flint and steel lights every fueled side of a double stove from either side. Connected fireplaces ignite along a same-model, same-facing row; scan is bounded to 32 blocks in each direction. One tool use per successful interaction.
- Double stoves burn for up to 90 minutes per fully filled chamber; joined fireplaces and legacy wide fireplaces burn up to 120 minutes, at 20 TPS. A single fireplace remains one hour.
- Straight and elbow pipe, outlet and new Chimney Top have matching dark cast-iron models with open bores, collar seams and distinct caps.
- 159 vanilla full-block disguised-pipe variants, one pipe + one material block, with subtle end port markers and axis-based placement. The original vanilla block is not modified. No arbitrary modded block skins or automatic block entities. New variants are full cubes and drop themselves.
- Smoke now checks a continuous compatible route along the pipe axis and both elbow ports, up to 64 connected segments; the outlet selects compatible adjacent ports. A lit stove or campfire beneath the route is the source. Gaps and incompatible axes stop the smoke.
- Revised stump's embedded hatchet geometry follows the original tool's broad steel cutting edge, dark poll and amber ferrule.

## Build
Python 3 with Pillow, JDK 21 recommended (class files retain Java 17 compatibility). From this directory:

```sh
java --add-exports java.base/jdk.internal.org.objectweb.asm=ALL-UNNAMED --add-exports java.base/jdk.internal.org.objectweb.asm.tree=ALL-UNNAMED --add-exports java.base/jdk.internal.org.objectweb.asm.tree.analysis=ALL-UNNAMED StoveChimney59.java CozyWoodStoves_Forge_1.20.1_v58.jar classes palette59.txt
PYTHONPATH=../v58:../v57 python3 patch_v59.py CozyWoodStoves_Forge_1.20.1_v58.jar CozyWoodStoves_Forge_1.20.1_v59.jar classes palette59.txt
python3 preview_v59.py CozyWoodStoves_Forge_1.20.1_v59.jar CozyWoodStoves_v59_Preview.png
```

Preview also requires NumPy. Static validation checks ZIP integrity, all 1,344 revised large/joined fire models, texture/model reference integrity for new assets, model bounds and generated/revised bytecode via ASM BasicVerifier. Live Minecraft client/dedicated server verification remains outstanding.
