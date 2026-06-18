#Gets a file filled with locations to cut
#Makes new files containing the trees between those numbers
#newickFile contains the original newicks used
#cutIndexes contains all the numbers where we will use to seperate the file
#indexFile the indexes of the original newicks
def groupNewicks(newickFile, indexFile, cutIndexes, outputBase):
    trees = getNewicks(newickFile)
    indexes = getIndexes(indexFile)
    cut = sorted([i for i in getIndexes(cutIndexes) if 0<i and i<1])
    exten= '.'+outputBase.split('.')[-1]
    name = outputBase.replace(exten,'')
    for i in range(len(trees)):
        fileNum = findLocation(indexes[i], cut)
        f = open('{0}{1}{2}'.format(name,fileNum,exten),'a')
        f.write(trees[i]+'\n')
        f.close()
    combineWhereNeeded(outputBase)
#Open File and make float[] from numbers on seperate lines
def getIndexes(file):
    def toFloats(lis): return [makeFloat(i) for i in lis]
    def makeFloat(string):
        try: return float(string)
        except: return -1
    return toFloats(open(file).read().split())
#Open File and make str[] from newick trees on seperate lines
def getNewicks(file): return [i for i in open(file).read().split('\n') if len(i)>0 and i[0]=='(']
#gets a float and a float[]
#finds which location the float should be in
#ex: 5,[1,3,4,6] -> 3
#ex: 0,[1,3,4,6] -> 0
def findLocation(num, lis, bottom=0, top=-1, preSorted=True):
    if top==-1: top=len(lis)
    if top==bottom+1:
        if num>lis[bottom]: return top
        return bottom
    if not preSorted: lis.sort()
    mid = bottom+((top-bottom)//2)
    if num<lis[mid]: return findLocation(num, lis, bottom, mid, True)
    else: return findLocation(num, lis, mid, top, True)
def combineWhereNeeded(outputBase):
    exten='.'+outputBase.split('.')[-1]
    name = outputBase.replace(exten,'') 
    combineFunc(name, exten)
def combineFunc(name, exten):
    from glob import glob
    from os import remove
    #returned in numerical order
    files = sortNumerically(glob(name+'*'+exten), name, exten)
    i=0
    mid = len(files)/2
    #Find and combine Files with 4 or less
    while i<len(files):
        file = files[i]
        trees = [j for j in getNewicks(file) if len(j)>0 and j[0]=='(']
        if len(trees)<4:
            #if we are in lower half write to next file
            #else: write to previous file
            if i<mid: f = open(files[i+1],'a')
            else: f = open(files[i-1],'a')
            f.write('\n'.join(trees)+'\n')
            f.close()
            files.pop(i)
            remove(file)
        else: i+=1
def sortNumerically(files, name, exten):
    ints = [int(file.replace(name,'').replace(exten,'')) for file in files]
    ints.sort()
    return [name+str(i)+exten for i in ints]

def sortIntoFolders(directory,globBase='trees*.txt'):
    from glob import glob
    from os import renames
    if not directory.endswith('/'): directory+='/'
    for treeName in glob(directory+globBase):
        folder=treeName[:-4]+'/'
        for file in glob(directory+'*'+treeName.replace(directory,'')):
            renames(file, file.replace(directory, folder))
