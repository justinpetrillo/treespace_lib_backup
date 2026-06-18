from subprocess import call

'''
What is in here:
    getGeodesic(file<trees>, file<output><geodesic>, [file<output><info>, str<analyses>]) -> bool<did it work?>
    scanInfoFromPhytter(file<input><info>,file<output>='PhytterInfo.txt') -> scans info outputted by GeoPhytter for special info
    showGeodesic(file<geodesic>) -> null
    compareGeodesic(file<geodesic>, file<geodesic>, file<output><info>) -> null
    rewriteNewicks(file<geodesic><rooted>, file<geodesic><unrooted>) -> null
        findNewNewick(str<tree><rooted>) -> str<tree><unrooted>
            findExternalClosure(str<tree><newick>) -> int<str index>
    makeTreesInGeodesic(file<geodesic>, file<output><trees>, int<amount of trees you want?>) -> null
        makeTreeAT(file<geodesic>, float<geodesic index>, [file<temp><output><tree>]) -> str<tree>
    findLengths(file<trees>, [file<output>])
    getTopologies(file<trees>, [file<output>])
    projectTreesToGeodesic(file<trees>, file<geodesic>, [file<output><floats><geodesic indexes>, float<epsilon>]) -> bool<did it work?>
    distancesToGeodesic(file<trees>, file<geodesic>, [file<output><floats><distances>, float<epsilon>]) -> bool<did it work?>
    truncateGeodesicsWithTrees(file<geodesic>,trees, file<trees>, [file<output><basename>])
    truncateGeodesicsWithProjections(file<geodesic>,file<floats><geodesic indexes>, [file<output><basename>])
    groupNewicksEvenly(file, file, fileBase, int, [file, float])
        newicksInOrder(file, file, [file]) -> str[]
            getIndexes(file) -> float[]
            getNewicks(file) -> str[]
            rearrange(str[], float[], [file]) -> str[]
    findManyGeodesics(treeFile[], rootedGeo, unrootedGeo, projections)
        findGoodGeodesic(trees, rootedGeo, unrootedGeo, projections)
    makeTreesManyGeodesics(file[]<geodesics>, file<output><trees>, int<trees you want>)
files are strings representing the name of the file
'''
'''
GeoPhytter Usage:
java -classpath parallelcolt.jar:GeoPhytter.jar Analyser treeFile
                                                        ^
                                                     OPTIONS
-o outfile:
-p num_processors:
-n: normalize (mean of each split is 1)
-r -t -f and -x options:
    -r intx: sample x pairs of trees at random with replacement. 
    -t tree1 tree2: start with geodesic of two trees. 
    -f file_name:
    -x: exhaustive search. 
    default is -r 1
-m '': specify moves used. 
	r=random walk, 
	d=data point, 
	n=nni, 
	e=mean of segment-end projecting points, 
	l=gamma perturbation of leaves. 
	Examples: -m rnd or -dr. 
	default rnd
-l: include leaf edges (pendants).
-diff nSteps sd: provide number of steps per edge and standard deviation for Gaussian random walk on segment ends. 
-c nits thresh: specify convergence criteria.
-g file_for_geodesic: write the endpoints of the geodesic to a file for use with the Viewer.
'''
#Reads in a text file and reads trees
#Trees in newick form seperated by semicolons
#Dependent on GeoPhytter
#Returns False when cannot find; outputGeodesic is not modified nor created
#Returns True when geodesic found; outputGeodesic overwritten or created
#Analysis Types:
#   r = random walk 
#   d = data point 
#   n = nni
#   e = mean of segment-end projecting points
#   l = gamma perturbation of leaves
#default rnd
def getGeodesic(inputFile, outputGeodesic, outputInfo=False, analysis='rnd', maxCnum=25, epsilon=.0001, includeLeaves=False):
    if type(inputFile)!=str or type(outputGeodesic)!=str or not type(outputInfo) in [str, bool] or type(analysis)!=str or not set(analysis).issubset({'r','d','n','e','l'}):
        print("@getGeodesicFromFile: Incorrect Parameter Types")
        return False
    cnum = len([i for i in read(inputFile).split('\n') if len(i)>0 and i[0]=='('])
    if cnum>maxCnum: cnum=maxCnum    
    opt = "-l -c " if includeLeaves else "-c "
    callList = ("java -classpath parallelcolt.jar:GeoPhytter.jar Analyser "+opt).split()+[str(cnum),str(epsilon),"-g",outputGeodesic, inputFile]
        
    if outputInfo:
        f = open(outputInfo, 'a')
        f.write(inputFile+'\n'+'-'*60)
        errorAmount = call(callList, stdout=f)
        f.close()
    else: errorAmount = call(callList)
    
    return not errorAmount

#If you want information on the last geodesic calculated by
#GeoPhytter Like lets say you want to know where it is up to
def scanInfoFromPhytter(file,output='PhytterInfo.txt',tag='w'):
    acc = ''
    s = read(file)
    if s.find('Converged.')>0: acc += 'It has converged\n'
    else: acc += 'It has not Converged.\n'
    a = s.rfind('perp sum squares =')
    b = s.find('\n',a)
    acc += '\n'.join(s[a:b].split(', '))+'\n'
    a = s.find('Segment length =',a)
    b = s.find('\n',a)
    acc += s[a:b]+'\n'
    write(acc,output,tag)

#If you have a geodesic in a file then you can generate a
#Human visualization of the geodesic
#Returns None
def showGeodesic(inputFile,outputInfo=False):
    callList = 'java -classpath parallelcolt.jar:GeoPhytter.jar Viewer'.split()+[inputFile]
    if outputInfo:
        f = open(outputInfo, 'a')
        call(callList, stdout=f)
        f.close()
    else: call(callList)

#If you have 2 geodesics from same data set from diffirent analyses then
#you can run this and comparison is appended to file of choice
def compareGeodesics(geo1, geo2, outputFile):
    f = open(outputFile, 'a')
    callList = 'java -classpath parallelcolt.jar:GeoPhytter.jar Compare'.split()+[geo1, geo2]
    f.write(geo1+geo2+'-'*60)
    call(callList, stdout=f)
    f.close()

'''
Newicks From GeoPhytter come in a strange rooted format that PCA cannot handle
So this section changes/combines the newicks to match a unrooted format
'''
#Gets newickFile and outputs new newicks to outFile
def rewriteNewicks(newickFile, outputFile):
    try: s = read(newickFile)
    except:
        print("@rewriteNewick: cannot read newick file")
        return None
    write('\n'.join([findNewNewick(newick) for newick in s.split('\n')]),outputFile)
        
#Gets a single newick and rewrites it
def findNewNewick(newick):
    if newick[:2]!='((' or newick[-2:]!=');': return newick
    xIndex = newick.rfind(':')+1
    x = float(newick[xIndex:-2])
    junkEndIndex = findExternalClosure(newick)
    commaIndex = newick.find(',',junkEndIndex)
    if x==float(newick[junkEndIndex+2:commaIndex]):
        return '('+newick[commaIndex+1:xIndex]+str(2*x)+','+newick[2:junkEndIndex]+');'
    return newick

#Finds the closing parenthesis around junk
def findExternalClosure(newick):
    count = 1
    i = 1
    while count!=0:
        i+=1
        if newick[i]=='(': count+=1
        if newick[i]==')': count-=1
    return i    

'''
Analysis.jar USage: java -jar analysis.jar treefile
                                          ^
                                       OPTIONS
Optional arguments:	
    -a <algorithm> 	 specifies what to compute
    -e <epsilon> 	 specifies epsilon, if needed.
    -f <otherTreeFile> 	 reads in an additional tree file
    -o <outfile> 	 store the output in the file <outfile>.  Default is output.txt
    -s <sample point> 	 a number between 0 and 1, inclusive.
    -u trees are unrooted. Default is trees are rooted.
Algorithms are:
    compute_SSD	        computes the sum of square distance from the tree in otherTreeFile to the trees in treefile
    gtp_twofiles        computes the geodesic distance between all trees in treefile and all trees in otherTreeFile
    verify_treefile     verifies that all trees in the treefile can be read in without errors
    project 	        projects the first tree in otherTreeFile onto the geodesic between the first two trees in treefile
    project_distance    projects the first tree in otherTreeFile onto the geodesic between the first two trees in treefile and outputs the distance
    lengths 	        computes the lengths (norm of edge vectors) of all trees in treefile
    diff_splits         nicely prints out (to the output file) the splits that differ between trees in treefile and trees in otherTreeFile
    diff_splits_paired  nicely prints out (to the output file) the splits the differ between tree i in treefile and tree i in otherTreeFile
    sample_point        returns the tree on the geodesic between the trees in treefile at <sample point>
    topology_count      returns a file containing information about the topologies in treefile
    split_count         returns a file containing information about the splits appearing in the trees in treefile
'''

#Takes in a geodesic
#Output many trees on that geodesic
def makeTreesInGeodesic(geodesic, outputTrees, howManyTrees):
    s=''
    for i in range(howManyTrees):
        #Write tree to file
        s += makeTreeAt(geodesic, i/(howManyTrees-1))
    write(s,outputTrees)
#Takes in a geodesic and a number
#Outputs the tree at that index
def makeTreeAt(geodesic, number, temp=None):
    from os import remove as close
    if temp==None: temp='/'.join(geodesic.split('/')[:-1]+[geodesic.split('/')[-1].replace('.','_tmp.')])
    callList="java -jar analysis.jar -u -a sample_point -s".split()+[str(number),'-o',temp,geodesic]
    errorAmount = call(callList)
    s=''
    if not errorAmount:
        s=read(temp)
        close(temp)
    return s

def findLengths(treeFile, output='output.txt'):
    callList="java -jar analysis.jar -u -a lengths -o".split()+[output,treeFile]
    errorAmount = call(callList)
    return not errorAmount

def getTopologies(treeFile, output='output.txt'):
    callList = 'java -jar analysis.jar -u -a topology_count -o'.split()+[output,treeFile]
    errorAmount = call(callList)
    if not errorAmount:
        s = [i for i in read(output).split('\n') if len(i)>0 and len(i)<4]
        write('\n'.join(s),output.replace('.','_edited.'))
    return not errorAmount

'''
PCA.jar Usage: java -jar PCA.jar treefile
                                ^
                             OPTIONS
-a <random/projection_indices/distances_to_geo>
-e <epsilon> the precision of the tree projections.
-f <otherTreeFile> specify a second tree file.
-h display a summary of the options.
-i <numIterations> max number of iterations. Default: 100. Less than 2,147,483,647.
-o <outfile> store the output in the specified file. Default is output.txt.
-r output the number of orthants that a geodesic passes through.
-u set input trees as unrooted. Default is trees are rooted.
'''
#Input treeFile and geodesicFile
#Get a bunch of numbers between 0 and 1 to outputFile
def projectTreesToGeodesic(treeFile, geodesicFile, outputFile='output.txt', epsilon=.01):
    callList = ('java -jar PCA.jar -u -a projection_indices -e').split()+[str(epsilon),'-f',geodesicFile,'-o',outputFile,treeFile]
    return not call(callList)

#Input treeFile and GeodesicFile
#Get minimum distance from every tree to geodesic
def distancesToGeodesic(treeFile, geodesicFile, outputFile='output.txt', epsilon=.01):
    callList = ('java -jar PCA.jar -u -a distances_to_geo -e').split()+[str(epsilon),'-f',geodesicFile,'-o',outputFile,treeFile]
    return not call(callList)

'''
Now that you have the indexes of where the project points project
You might notice that geophytter created geodesics that are extended
So you might want to cut them to where the last ones project
'''
def truncateGeodesicWithProjections(geodesicFile, projectionIndexes, outputGeodesic=None):
    if type(geodesicFile)!=str or type(projectionIndexes)!=str:
        print('Files must be strings')
        return False
    if type(outputGeodesic)!=str:
        a = geodesicFile.rfind('/')+1
        if not a: outputGeodesic = 'truncated'+geodesicFile
        else: outputGeodesic = geodesicFile[:a]+'truncated'+geodesicFile[a:]
    #find lowest and highest projection index
    indexes = [i for i in getIndexes(projectionIndexes) if i>=0 and i<=1]
    maxIn = max(indexes)
    minIn = min(indexes)
    #find tree on those indexes
    s=makeTreeAt(geodesicFile, minIn)+makeTreeAt(geodesicFile, maxIn)
    #make those points new geodesic
    write(s,outputGeodesic)
    return s

def truncateGeodesicWithTrees(geodesic, trees, outputProjections, outputGeodesic=None):
    if type(geodesic)!=str or type(trees)!=str or type(outputProjections)!=str:
        print('Files must be strings')
        return False
    projectTreesToGeodesic(trees, geodesic, outputProjections)
    truncateGeodesicWithProjections(geodesic, outputProjections, outputGeodesic)
    
'''
Puts the trees in order given from the projections given from PCA
Then seperates them into different files 
'''
#Get trees and indexes.
#Order trees in index order.
#Cut list into sections
#Output to different files.
#If infoFile is given, Outputs the newick's order (indexes from tree file)
def groupNewicksEvenly(newickTrees, projectionIndexes, outputFileBase, sections, infoFile=False):
    if type(newickTrees)!=str or type(projectionIndexes)!=str or  type(outputFileBase)!=str or type(sections)!=int or not type(infoFile) in [str,bool]:
        print('@groupNewicks: Inccorect Parameter Types')
        return None
    newickOrder = newicksInOrder(newickTrees, projectionIndexes, infoFile)
    if newickOrder==None: return None
    if len(newickOrder)//sections < 2:
        print('Too many Sections')
        return None
    exten='.'+outputFileBase.split('.')[-1]
    name = outputFileBase.replace(exten,'')
    perSec = len(newickOrder)//sections
    notPerfect = sections*perSec != len(newickOrder)
    for i in range(sections):
        fName = '{0}{1}{2}'.format(name,i,exten)
        for j in newickOrder[perSec*i:perSec*(i+1)]: write(j,fName)
        if notPerfect and i==sections-1:
            for j in newickOrder[perSec*(i+1):]: write(j,fName)
    
#Input is file with a float on each line
#corresponding to the projection index of the trees to the geodesic
#Return a string[] with the newicks in order.
def newicksInOrder(newickTrees, projectionIndexes, infoFile=False):
    treeList = getNewicks(newickTrees)
    indexList= getIndexes(projectionIndexes)
    if not (treeList and indexList): return None
    orderedTrees = rearrange(treeList, indexList, infoFile)
    if not orderedTrees:
        print("Projection Files must be larger than or equal to Newick Files")
        return None
    return orderedTrees
#Open File and make float[] from numbers on seperate lines
def getIndexes(file):
    def toFloats(string): return [makeFloat(i) for i in string.split('\n')]
    def makeFloat(string):
        try: return float(string)
        except: return -1
    indexes = False
    try: indexes = toFloats(read(file))
    except: print("Unable to read Index File")
    return indexes
#Open File and make str[] from newick trees on seperate lines
def getNewicks(file):
    trees = False
    try: read(file).split('\n')
    except: print("Unable to read Tree File")
    return trees
#Input is float[] and str[] of same len
#If the value of any number in float[] is not positive
#the corresponding item in str[] does not get returned
#Return str[] ordered in terms of the numbers in float[]
def rearrange(stringList, numberList, infoFile=False):
    if len(stringList)>len(numberList): return False
    if infoFile: write("Order Given to Newicks is...",infoFile)
    orderedNums = numberList.copy()
    orderedNums.sort()
    out=[]
    #pop(0) gets the lowest value
    #index(value) gets the index of one of those values
    #s[index] gets string with that index
    for j in range(len(stringList)):
        value=-1
        while value<0 and len(orderedNums)>0: value = orderedNums.pop(0)
        if value>=0:
            index = numberList.index(value)
            numberList[index]=-1
            out += [stringList[index]]
            if infoFile: write(index, infoFile, 'a')
    return out

#Tiny Test Run
def test():
    from time import time
    z = time()
    import os
    if not os.path.exists('Test'): os.mkdir('Test')

    a = getGeodesic('input.txt','Test/rootedGeo.txt')

    if a:
        rewriteNewicks('Test/rootedGeo.txt', 'Test/geo.txt')
        projectTreesToGeodesic('input.txt','Test/geo.txt', 'Test/index.txt')

        n=3
        groupNewicks('input.txt','Test/index.txt','Test/sep.txt',n)

        for i in range(n):
            print(getGeodesic('Test/sep'+str(i)+'.txt','Test/sepGeo'+str(i)+'.txt'))
        
    print(time()-z, "sec")

#This one will do most of the work.
#Input is trees. Just tell it where to put the other junk.
def findGoodGeodesic(trees, rootedGeo, unrootedGeo, projections, cnumMax=25, output=None, includeLeaves=False):
    try: cnumMax=int(cnumMax)
    except: cnumMax=25
    getGeodesic(trees, rootedGeo, maxCnum=cnumMax, outputInfo=output, includeLeaves=includeLeaves)
    rewriteNewicks(rootedGeo, unrootedGeo)
    truncateGeodesicWithTrees(unrootedGeo, trees, projections)

#The treesFileArray should be an array treeFiles
#All else is the base for the new files
def findManyGeodesics(treeFileArray, rootedGeo, unrootedGeo, projections, cnumMax=25, output=None,includeLeaves=False):
    rootedGeoName  =rootedGeo.replace('.'+rootedGeo.split('.')[-1],'')
    unrootedGeoName=unrootedGeo.replace('.'+unrootedGeo.split('.')[-1],'')
    projectionName =projections.replace('.'+projections.split('.')[-1],'')
    
    for treeFile in treeFileArray:
        treeName = treeFile.split('/')[-1]
        if output: out = output.replace('.'+output.split('.')[-1],treeName)
        findGoodGeodesic(treeFile,
                         rootedGeoName+treeName,
                         unrootedGeoName+treeName,
                         projectionName+treeName,
                         cnumMax, out, includeLeaves)
        
#TreeBase will be appended to the end of the geodesics' names
#Will make many files for each geodesic given
def makeTreesManyGeodesics(geodesics, treeBase, numTrees=25):
    for geo in geodesics:
        geoName = geo.replace('.'+geo.split('.')[-1],'')
        makeTreesInGeodesic(geo,geoName+treeBase, numTrees)
    
def read(file): return open(file).read()
def write(s,file,tag='w'): open(file,tag).write(s)
