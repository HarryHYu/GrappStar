"""A trained forest of OpenCV as plain numbers, walked with numpy: OpenCV 5 has no cv2.ml any more, so the Jetson and a new laptop need this.

    python forest.py tiny_forest.yml.gz tiny_forest.npz      turns what cv2.ml saved into the small file (needs no cv2.ml either)"""
import sys

import cv2
import numpy as np


def convert(yml, npz):
    fs = cv2.FileStorage(yml, cv2.FILE_STORAGE_READ)
    top = fs.getNode("opencv_ml_rtrees")
    node = top.getNode("class_labels")
    labels = np.array([node.at(i).real() for i in range(node.size())])
    trees = top.getNode("trees")
    var, thr, left, right, leaf, roots = [], [], [], [], [], []
    for t in range(trees.size()):
        nodes = trees.at(t).getNode("nodes")
        roots.append(len(var))
        waiting = []                                             # splits whose right side has not come yet
        for i in range(nodes.size()):
            n = nodes.at(i)
            here, depth = len(var), int(n.getNode("depth").real())
            if waiting and waiting[-1][1] == depth - 1 and waiting[-1][2]:
                right[waiting.pop()[0]] = here                   # the second child of that split
            elif waiting and waiting[-1][1] == depth - 1:
                waiting[-1][2] = True                            # its first child
            splits = n.getNode("splits")
            if splits.empty():
                var.append(-1), thr.append(0.0), left.append(here), right.append(here), leaf.append(int(n.getNode("value").real()))
                continue
            s = splits.at(0)
            less = not s.getNode("le").empty()
            var.append(int(s.getNode("var").real()))
            thr.append(s.getNode("le" if less else "gt").real())
            left.append(here + 1), right.append(-1), leaf.append(0)
            if not less:
                left[here], right[here] = -2, here + 1           # swapped: filled in when the second child comes
            waiting.append([here, depth, False])
    var, left, right = np.array(var), np.array(left), np.array(right)
    # for a swapped split ("gt") the first child belongs to the right hand side and the second to the left
    swapped = left == -2
    second = np.zeros(len(var), int)
    size = np.ones(len(var), int)
    for i in range(len(var) - 1, -1, -1):                        # sizes of the branches, from the back
        if var[i] >= 0:
            a = i + 1
            b = a + size[a]
            size[i] = 1 + size[a] + size[b]
            second[i] = b
    inner = var >= 0
    left = np.where(inner, np.where(swapped, second, np.arange(len(var)) + 1), np.arange(len(var)))
    right = np.where(inner, np.where(swapped, np.arange(len(var)) + 1, second), np.arange(len(var)))
    np.savez_compressed(npz, var=var.astype(np.int16), thr=np.array(thr, np.float64), left=left.astype(np.int32), right=right.astype(np.int32),
                        leaf=np.array(leaf, np.int8), roots=np.array(roots, np.int32), labels=np.array(labels, np.int8))


class Forest:
    def __init__(self, npz):
        d = np.load(npz)
        self.var, self.thr, self.left, self.right = d["var"].astype(int), d["thr"], d["left"], d["right"]
        self.leaf, self.roots, self.labels = d["leaf"], d["roots"], d["labels"]

    def shares(self, x):
        """x: rows of numbers -> the share of the trees for each of the labels, in their order"""
        at = np.repeat(self.roots[None], len(x), 0)              # (rows, trees): where each row is in each tree
        rows = np.arange(len(x))[:, None]
        while True:
            v = self.var[at]
            if (v < 0).all():
                break
            low = x[rows, np.maximum(v, 0)] <= self.thr[at]
            at = np.where(v < 0, at, np.where(low, self.left[at], self.right[at]))
        said = self.leaf[at]
        return np.stack([(said == k).mean(1) for k in self.labels], 1).astype(np.float32)


if __name__ == "__main__":
    convert(sys.argv[1], sys.argv[2])
