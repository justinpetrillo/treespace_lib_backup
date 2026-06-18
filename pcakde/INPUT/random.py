def read(x): return [i for i in open(x).read().split('\n')if len(i)>0 and i[0]=='(']
def write(s,x): open(x,'w').write(s)
from random import sample

#Reads a tree File and randomly leaves x of the trees in the file
def main(file,randomN): write('\n'.join(sample(read(file),randomN)),file)
#Careful it actually edits the file it does not make a new one.

main('newTrees.txt',10)
