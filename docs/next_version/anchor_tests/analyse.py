"""Your pulls against the prediction.   python3 analyse.py my_pulls.csv     The program itself is garden_analyse.py: two files called analyse.py got mixed up when both tests ran in one call."""
if __name__ == "__main__":
    import garden_analyse as g, sys
    g.main(sys.argv[1]) if len(sys.argv) == 2 else sys.exit(g.__doc__)
