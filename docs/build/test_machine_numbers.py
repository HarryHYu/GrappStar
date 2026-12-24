"""docs/NUMBERS.md: every number still stands in the file it comes from, the page is the newest, and no paper that counts today brings an old number back."""
import os
import machine_numbers as m


def test_every_number_stands_in_its_file(): assert not m.wrong_sources()


def test_the_page_is_the_newest(): assert m.read(m.OUT) == m.table(), "run: python3 docs/build/machine_numbers.py"


def test_no_new_paper_says_an_old_number():
    bad = [f"[{o}] {f}:{n}: '{w}', today: {now}" for o, f, n, w, now, _ in m.listing() if f not in m.KNOWN]
    assert not bad, "\n".join(bad)


def test_the_list_of_known_ones_is_not_older_than_the_papers():
    still = {r[1] for r in m.listing()}
    assert not m.KNOWN - still, f"repaired, take it out of KNOWN: {sorted(m.KNOWN - still)}"


def test_the_check_sees_an_old_number_and_leaves_history_alone():
    assert [x[1] for x in m.old_in("docs/x.md", "Three springs throw it 5.8 m far.")] == ["5.8 m"]
    assert m.old_in("docs/x.md", "It was 5.8 m, now 4.8 m.") == []
    assert m.old_in("docs/x.md", "The cart needs 5 kg (49 N).") == [] and m.old_in("docs/x.md", "The dart holds 49 N.")
    n = m.NUMBERS[13]
    assert m.wrong_sources([n], lambda f: "nothing") and not m.wrong_sources([n])
