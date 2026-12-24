"""WILL_AN_ANCHOR_HELP.html, one file for the phone.   python make_page.py   (again after any change of a source; test_page.py goes red until then)"""
from numbers_from import *
def html(): return open(H+"/page.template.html", encoding="utf-8").read().replace("[[DATA]]", json.dumps(D))
if __name__ == "__main__": open(H+"/WILL_AN_ANCHOR_HELP.html", "w", encoding="utf-8").write(html())
