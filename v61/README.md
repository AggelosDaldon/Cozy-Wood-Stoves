# Cozy Wood Stoves v61 — full-height fireplaces and pixel-scale skins

Forge 1.20.1. Input: original authorized v60 JAR (SHA-256 `df3535d8524b830a83dc407a8d2b4c2f62480e79956658a6b838ee1a12ecf999`). Existing registry IDs, recipes, block entity data, audio, burn behavior and hidden piping are retained. The existing tall open and glass fireplaces and their optional frame now have actual 24-pixel-high geometry, with the roof at y=21–24 rather than a false decorative extension. The glass panes and door frames extend with the opening. The fire, embers and logs are unchanged.

Sneak-use an opaque full-cube building block on an exposed fireplace or the frame to select its finish. The client renderer crops the material's actual directional baked faces at the standard one-block scale and tiles at the block boundaries, maintaining texture orientation and tint. If a custom model exposes no full face, its particle sprite is used at the same scale. The overlay mesh is cached by model and style. The upper half is a projected portion of the lower block's model and collision shape; new placement requires air immediately above. Leave this space clear, including around existing tall fireplaces.

## Build and static tests

Run from the v61 directory with Python 3 and JDK 21:
```sh
bash run.sh /path/to/CozyWoodStoves_Forge_1.20.1_v60.jar /path/to/CozyWoodStoves_Forge_1.20.1_v61.jar
```

Compile-only SRG signature doubles and test mocks are not packed into the JAR. Static verification tests the Java 17 class files, all 776 tall block models including glass pane models, registry/model references, and against changes to the old fuel geometry. The synthetic UV test covers face extents for all four directions. No live Forge client or dedicated server was available; test the glass variants, frame, material changes, reload, multiplayer sync and collision in-game. Back up worlds first.
