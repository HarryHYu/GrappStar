import os, sys

import pytest

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE not in sys.path:
    sys.path.insert(0, BASE)


@pytest.fixture(scope="module", autouse=True)
def _archived_build_unless_a_file_asks():
    """Most tests check the archived machine and need GRAPPSTAR_BUILD unset. Some tools (build_check, book_of_plates, stages) ask for D51 as soon as they
    are imported: without this one such import made ten tests of other files fail. A file that wants D51 sets it itself, after this."""
    os.environ.pop("GRAPPSTAR_BUILD", None)
    yield
    os.environ.pop("GRAPPSTAR_BUILD", None)
