# Cozy Wood Stoves v62 — fireplace mantels, connected skins, stage-driven smoke

Forge 1.20.1. Input: original v61 release JAR (SHA-256 `10a7f0f0ea7d95a8a832974d020ce4b099d8198820db68b86d914f34e027678b`).

- Fix the v61 reported rendering crash by calling the Forge/SRG 1.20.1 `MultiBufferSource.m_6299_` method. Both material renderers use it.
- Craft three Fireplace Mantels from a row of three stone brick slabs. Sneak-use the mantel item on the side or top of an ordinary/tall connected fireplace or Fireplace Frame. The shelf is a real separate block, 16 pixels wide and 3 pixels high, bottom at exactly y=16 or y=24 of the supported fireplace. Frame mantels follow its six-pixel footprint. Adjacent shelves align; each support needs its own mantel. Removing the supporting appliance removes the mantel.
- Sneak-use a building block on the mantel to apply its material without consuming the block. The independent material ID is saved and synchronized. Full-cube models use their directional baked faces; models without one use their particle sprite. Straight-cut UVs preserve one-block texture scale. Custom-rendered material blocks may not reproduce all of their visual details.
- One material click on a connected tall fireplace or frame updates the same-model, same-facing loaded row, bounded to 32 blocks per side. Matching installed mantels can likewise be recolored together. Body, frame and mantel materials remain independent.
- Physical chimneys trace loaded straight/elbow pipes up to 64 cells, including a vertical mantel above the source. Full fire uses longer-lived signal smoke with two directed puffs; ember stage uses occasional cozy smoke, and extinguished fire produces no chimney smoke. Hidden piping emits two upward puffs every four ticks at high stage and one every 14 ticks at low stage. Fuel timings unchanged.

## Build
```sh
bash run.sh /path/to/CozyWoodStoves_Forge_1.20.1_v61.jar /path/to/CozyWoodStoves_Forge_1.20.1_v62.jar
```

JDK 21, Python 3; compiled Java 17 class files. Compile stubs and behavior-test stand-ins are not included in the release. ASM BasicVerifier, archive/model/registry validation, the UV extents test and the synthetic connected-row/smoke-stage/geometry tests passed. No live Forge runtime available; test on the client and matching server before release. Back up the world and replace v61, do not install both.
