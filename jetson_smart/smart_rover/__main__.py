import sys

if len(sys.argv) > 1 and sys.argv[1] == "demo":
    from .demo import main
    sys.exit(main(sys.argv[2:]))
from .desk import main

main()
