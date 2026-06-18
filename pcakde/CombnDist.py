from subprocess import call
from re import match

def write(s,file,tag='w'): open(file,tag).write(s)
def read(file): return open(file).read()
def readTrees(file): return [i for i in read(file).split('\n') if len(i)>0 and i[0]=='(']

def combineFiles(bigFile,littleFiles):
    write('\n'.join([read(file) for file in littleFiles]), bigFile)
    rewriteGiant(bigFile)
def rewriteGiant(bigFile, times=3):
    for i in range(times): write(read(bigFile).replace('\n\n','\n'), bigFile)

#Finding Distances Between them
def getDistances(inputFile, outputFile='distances.txt', inputFile2=None, gtpWithLeaves=True):
    geo_file_name = runGTP(inputFile,outputFile, inputFile2, gtpWithLeaves)
    max_row = 0; max_col = 0
    # Loop through the geo file the first time to get the dimensions of diss_matrix
    geo_dist_file = open(geo_file_name,'r')
    for line in geo_dist_file:
        match_line = match(r'([0-9]+)\s([0-9]+)\s([0-9\.E-]+)',line)
        if (match_line):
            if (int(match_line.group(1)) > max_row):
                max_row = int(match_line.group(1))
            if (int(match_line.group(2)) > max_col):
                max_col = int(match_line.group(2))
    geo_dist_file.close()
    # Create and populate the diss_matrix
    geo_dist_file = open(geo_file_name,'r')
    #GTP doesn't display unneserry info
    if inputFile2==None: max_row = max_row + 1
    # add one because rows/cols were labelled 0, 1, 2, ... by GTP
    diss_matrix = [ [0]*(max_col+1) for x in range(max_row+1)]
    # Loop through the geo file the second time to populate diss_matrix
    for line in geo_dist_file:
        match_line = match(r'([0-9]+)\s([0-9]+)\s([0-9\.E-]+)',line)
        if (match_line):
            diss_matrix[int(match_line.group(1))][int(match_line.group(2))] = match_line.group(3)
            if inputFile2==None: diss_matrix[int(match_line.group(2))][int(match_line.group(1))] = match_line.group(3)
    geo_dist_file.close()
    # print the geodesic distances as a dissimilarity matrix to the output file.
    o = open(outputFile,'w')
    for row in range(max_row + 1):
        o.write(' '. join([str(diss_matrix[row][col]) for col in range(max_col + 1)])+'\n')
    o.close()
def runGTP(fileName, out, fileName2=None, gtpWithLeaves=True):
    add = lambda x: x if x.endswith('.txt') else x+'.txt'
    fileName = add(fileName)
    if fileName2: fileName2 = add(fileName2)
    out = add(out)
    raw = '/'.join(out.split('/')[:-1]+['raw_'+out.split('/')[-1]])
    if fileName2: command = "java -jar ../analysis.jar -a gtp_twofiles -u -o "+raw+' -f '+fileName2+' '+fileName
    else:
        opt = ' -u ' if gtpWithLeaves else ' -i -u '
        command = "java -jar gtp.jar -o "+raw+opt+fileName
    call(command.split())
    return raw

def extendMatrix(distances, treeLen=0, treeMult=1):
    matrix = [line.split() for line in read(distances).split('\n')]
    for i in range(treeMult-1):
        matrix = [line+line[-treeLen:] for line in matrix]
        matrix = matrix+matrix[-treeLen:]
    write('\n'.join(' '.join(line) for line in matrix),distances)

def orderedGlob(string):
    from glob import glob
    array = glob(string)
    key = lambda s: int(''.join([i for i in s if i.isdigit()]))
    return sorted(array, key=key)

def combineAndDist(littleFiles, bigFile, distances, treeMult=1, includeLeaves=True):
    combineFiles(bigFile, littleFiles)
    getDistances(bigFile, distances, gtpWithLeaves=includeLeaves)
    if treeMult>1: extendMatrix(distances, len(readTrees(littleFiles[-1])),treeMult)

def getBins(allTrees, binTreesGlobBase, output='bins.txt', treesPerGeo=25, treeMult=1):
    trees=[i for i in read(allTrees).split('\n') if len(i)>0 and i[0]=='(']
    binTrees= orderedGlob(binTreesGlobBase)
    for i in range(len(binTrees)+1):
        for j in range(treesPerGeo):
            trees[i*treesPerGeo+j]=str(i+1)
    trees='\n'.join(trees)
    i = 1
    for treeFile in binTrees:
        i+=1
        treesInFile=readTrees(treeFile)
        for tree in treesInFile: trees=trees.replace(tree, str(i))
    trees = trees.split('\n')
    for i in range(treeMult-1): trees+=trees[len(binTrees)*treesPerGeo:] 
    write('\n'.join(trees), output)

def getRepeatTopologies(treeFile, output='output.txt', repeatEnd=0, treeMult=1):
    from runGeo import getTopologies
    if getTopologies(treeFile, output):
        file = output.replace('.','_edited.')
        a = read(file).split('\n')
        for i in range(treeMult-1): a+=a[-repeatEnd:]
    write('\n'.join(a),file)        
    
