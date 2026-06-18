import os
import sys
import numpy as np
from treetools import w_tree_utils as wtu
from treetools import tree_utils as tu
from pcakde import pcakde
from math import ceil, factorial, sqrt
from random import randint

###Test of Robustness
##Parameters

#sample tree size parameter: i.e. k=200
k=200

def genleaves(n):
    def numlet(p):
        if p<=26:
            lettchar=chr(ord('@')+p)
            return lettchar
        else:
            rm = p % 26
            div=int((p-rm)/26)
            return numlet(div) + chr(ord('@')+rm)
    leaflst=[]
    for i in range(n):
        leaflst.append(numlet(i+1))
    return leaflst

leaveslst=genleaves(k)

#generate 2 binary trees of size k from an edge legnth poisson distribution of mean 1 via Remy's Alg
rnddistr=np.random.poisson
Trees_init=[wtu.genRandBinTree(leaveslst,rnddistr),wtu.genRandBinTree(leaveslst,rnddistr)]
Trees=[Trees_init]

print(Trees[0][0])
print(Trees[0][1])

#checked
def Find_Distance(T1,T2):
    TreesText=[T1,";",T2,";"]
    file = open(“danieltools_test/INPUT/Trees_file.txt”,”w”)
    file.write(TreesText)
    file.close()
    pcakde(trees='INPUT/Trees_file.txt', output='OUTPUT/Test')

Find_Distance(Trees[0][0],Trees[0][1])

#Determine geodesic gamma
L0 = Find_Distance(Trees[0][0],Trees[0][1])

L=[L0]
print('Initial Distance: ', L[0])

#number of NNI moves parameter: r=5
r=5

#perturb l [0 or 1] trees by r
numtrees=2
#l is the number of trees to be rotated
l=randint(0,numtrees-1)
Trees.append([Trees[0][1-l],rotate(Trees[0][l],r)])

#Determine geodesic gamma of new test space
L1 = Find_Distance(Trees[1][0],Trees[1][1])
L.append(L1)
print('Test1 Distance: ', L[1])

#Compare the 2 geodesic gammas
print('Test Difference: ', L[1]-L[0])
print('Test Proportional Difference: ', (L[1]-L[0])/L[0])
