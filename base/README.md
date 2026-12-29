# The launcher

The machine that sits on the rover: springs throw the dart, and a winch on the same motor winds the line in.

- **What lies here:** the drawings, print files and calculations of the launcher with its winch. The drawings are programs. **Nothing of it is printed yet.**
- **What is old:** `out/base`, `out/show`, `out/display`, `pack` and `site` show older launchers. Print nothing from them.
- **Where to begin:** with the pictures in [BOOK_1_launcher_by_hand.pdf](print_sets/BOOK_1_launcher_by_hand.pdf), or turn it round on the screen: download [BUILD_IN_3D.html](print_sets/BUILD_IN_3D.html) and open it in a browser.

| You want | Open |
|---|---|
| the print files, every setting inside | [print_sets/ready](print_sets/ready). The 3MF files one folder higher hold the shapes only |
| the same launcher in small steps, each with a test | [stages](stages) |
| how it works: one motor, two jobs | [spec/D51.md](spec/D51.md) |
| the drawing, the source | [cad](cad), and all sizes in [spec/params.py](spec/params.py). `bash base/run_all.sh d51` makes everything again, about an hour |
| what was guessed | [spec/ASSUMPTIONS.md](spec/ASSUMPTIONS.md) |
| how far it throws, calculated | [physics](physics) (programs), [out/d51/physics](out/d51/physics) (results) |
| its program | in [firmware/base](../firmware/base), not here |
