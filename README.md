# Hamster vs. Croissant: The Wordless Rescue

[![make.fun bounty](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f.svg)](https://make.fun/bounty/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f)
[![rank](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f/erniemuse536-a11y/hamster-croissant-rescue/rank.svg)](https://make.fun/bounty/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f)
[![reward](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f/erniemuse536-a11y/hamster-croissant-rescue/reward.svg)](https://make.fun/bounty/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f)

A tiny hamster, an oversized croissant, and a rescue mission told
entirely in pictures — no captions, no dialogue, just one determined
rodent against a mountain of laminated pastry.

`main.py` handles delivery of the artwork. It walks the PNG chunk
stream of `entry.png` by hand, checking the PNG signature, the 1 MiB
size cap, the 1024×1024 canvas recorded in the IHDR chunk, every
chunk's CRC-32, and the closing IEND chunk. Only after all of that
passes does it copy the image to `/output/entry.png`, read the copy
back, re-run the same examination on it, and print a summary. Pure
Python 3 standard library, nothing to install.

Run it with:

```bash
python3 main.py
```

MIT licensed.
