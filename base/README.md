# The launcher

This folder is the machine that sits on the rover of [GrappStar](../README.md): springs throw the dart, and a winch on the same motor winds the line in.

- **State:** drawn and calculated. **Nothing of it is printed yet.**
- **Look first:** the pictures in [BOOK_1_launcher_by_hand.pdf](print_sets/BOOK_1_launcher_by_hand.pdf). To turn it round on screen, download [BUILD_IN_3D.html](print_sets/BUILD_IN_3D.html) and open it in a browser.
- **The source:** programs that draw every part, in [cad](cad) and [spec/params.py](spec/params.py).
- **Older launchers:** `out/base`, `out/show`, `out/display`, `pack` and `site`. Print nothing from them.

| You want | Open |
|---|---|
| the print files, every setting inside | [print_sets/ready](print_sets/ready). The 3MF files one folder higher hold the shapes only |
| the same launcher in small steps, each with a test | [stages](stages) |
| how it works: one motor, two jobs | [spec/D51.md](spec/D51.md) |
| the drawing, the source | [cad](cad), and all sizes in [spec/params.py](spec/params.py). `bash base/run_all.sh d51` makes everything again, about an hour |
| what was guessed | [spec/ASSUMPTIONS.md](spec/ASSUMPTIONS.md) |
| how far it throws, calculated | [physics](physics) (programs), [out/d51/physics](out/d51/physics) (results) |
| its program | in [firmware/base](../firmware/base), not here |
