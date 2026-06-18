import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

print("=" * 60)
print("Treespace - Phylogenetic Tree Analysis Library")
print("=" * 60)
print()
print("Available modules:")
print("  from treetools import tree_utils as tu")
print("  from treetools import w_tree_utils as wtu")
print("  from pcakde.pcakde import pcakde")
print()
print("Quick demo: generating random binary trees...")
print()

from treetools import tree_utils as tu
from treetools import w_tree_utils as wtu
import numpy as np

leaves = ['A', 'B', 'C', 'D', 'E', 'F']

tree = tu.genRandBinTree(leaves[:])
print("Unweighted tree (Newick):")
print(" ", tu.toNewickTree(tree))
print()

rnddistr = np.random.poisson
wtree = wtu.genRandBinTree(leaves[:], rnddistr)
print("Weighted tree (Newick):")
print(" ", wtu.toNewickTree(wtree))
print()

print("Node count:", tu.countNodes(tree))
print()
print("Ready. Import the library in your scripts to begin analysis.")
print("See Tree_Experiment.py for a full usage example.")
