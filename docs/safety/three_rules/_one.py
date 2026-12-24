import rules as C


def check(rule):
    m = C.missing(rule) + C.wrong(rule)
    assert not m, "\n".join(m)


def notices(rule, monkeypatch):
    """each place alone loses the words of the rule: the check has to name it"""
    for f, rx in C.RULES[rule]:
        t = C.text(f); changed = C.re.sub(rx, " ", t, flags=C.re.I)
        with monkeypatch.context() as k:
            k.setitem(C._seen, f, changed)
            if rx.startswith("(?="): k.setitem(C._seen, f, C.re.sub("smell", "", t, flags=C.re.I))      # one of the four words is gone
            assert any(x.startswith(f) for x in C.missing(rule)), (f, rx)
