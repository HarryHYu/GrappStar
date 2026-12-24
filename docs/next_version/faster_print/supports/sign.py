"""A sign for what matters in a print file: the shapes, their places and the settings. The random ID numbers that are new in every saved file and the order of the pieces do not count"""
import hashlib, re, zipfile
def sign(f):
    h = hashlib.sha256()
    with zipfile.ZipFile(f) as z:
        for n in sorted(z.namelist()):
            if n.endswith(".model") or n.endswith("model_settings.config") or n.endswith("project_settings.config"): h.update(n.encode() + b"\n".join(sorted(re.sub(rb'(?i)[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|<metadata name="(?:Creation|Modification)Date">[^<]*<', b"", z.read(n)).split(b"\n"))))
    return h.hexdigest()
