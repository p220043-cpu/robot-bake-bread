# One Image: A Friendly Robot Trying to Bake Bread

Entry program for the make.fun bounty. `main.py` uses only Python + Pillow,
no network and no external assets, and deterministically draws a flour-dusted
little kitchen robot proudly holding a hilariously lopsided sourdough loaf
overhead in a kitchen.

Run:

    python3 main.py

Writes `/output/entry.png` — a 1024×1024 PNG under 1 MiB. Running it twice
produces byte-identical output (fixed random seed for the flour dust).
`entry.png` in this folder is a sample of the generated output.
