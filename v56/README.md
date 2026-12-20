# v56 — Iron texture and geometry polish
Visual-only maintenance for Forge 1.20.1. Removes the protruding Cabin side panels and coplanar wall edges; rebuilds Potbelly's upper shoulder and lintel so no gaps remain above the glass; preserves its stepped cast-iron silhouette. Dims the original and new cast iron palettes by 13%, and iron rail by 8%, leaving fire, logs and glass unchanged. All registry IDs, classes, blockstates, recipes and audio are identical to v55.

Build with the authorized v55 JAR (SHA-256 bedb8c5abce2c156087f78f141b777621226f0852f2187a66a5d657066bce147) and Python Pillow:

```sh
python3 patch_v56.py CozyWoodStoves_Forge_1.20.1_v55.jar CozyWoodStoves_Forge_1.20.1_v56.jar
```

Per-file integrity verification and all 72 Cabin/Potbelly body variants passed. Live-game verification remains outstanding.
