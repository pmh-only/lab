# High-resolution architecture tiles

- **Viewer**: https://arch.pmh.codes/ (OpenSeadragon 4.1.0).
- **Language**: all diagram labels, annotations, and connection labels are in English.
- **High-resolution PNG**: [repository source](./lab-architecture-hires.png) · [deployed image](https://arch.pmh.codes/lab-architecture-hires.png).
- **DZI**: https://arch.pmh.codes/diagram.dzi — the viewer uses this URL across tile versions.
- **Tiles**: `s3://arch/diagram-be411d78eaf2ec0e_files/` — lossless 512px PNG, 1px overlap, 16 levels, 1,385 tiles.
- **Resolution**: 15,360 × 17,200. Re-rendered from the draw.io XML at 4× scale, not upscaled from the previous PNG.
- **Infrastructure snapshot**: 2026-11-03, not live status. English edition published 2026-11-04.

## Rendering and deployment

To avoid browser truncation of oversized screenshots, the diagram was rendered as a 4×4 grid of 3840×4300 sections using coordinate translation, then composited losslessly. Tiles were generated with Sharp 0.35.5 using `png({compressionLevel:9}).tile({size:512,overlap:1,layout:'dz',depth:'onepixel',skipBlanks:-1})`.

Before switching `diagram.dzi`, check tile counts and edge sizes at each level, compare the full-resolution pixels, and inspect all 16 rendered sections for missing content, clipped labels, and overlaps. Compare uploaded object sizes and MD5 hashes with the local files, and fetch a sample of public tiles. After the switch, check the viewer at overview and detail zoom levels.

Previous JPG and Korean PNG tile sets are retained. Versioned tiles use a one-year cache lifetime; `diagram.dzi` uses `no-cache,max-age=0,must-revalidate`. Publishing an update only requires the new versioned tile set and the DZI that points to it.

| File | SHA256 |
| --- | --- |
| `lab-architecture.drawio` | `f7d8b9402e446c919048f6949d7bfe600b77dc4b415b066f1d84dcac87f1ed36` |
| `lab-architecture-hires.png` | `be411d78eaf2ec0ed8c665fc4e2a1af88d802b3f77dbe9df7290c898fbb11ad5` |
