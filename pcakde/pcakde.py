from os import path, chdir, makedirs, renames
from glob import glob
from sys import argv
from subprocess import call


information = '''
PCAKDE Process Steps:
1 - Find PC1
2 - Find Splits
3 - Find PC2
4 - Sample Geos
5 - Distance Matrix
6 - Plot

Arguments:
Start - Step to start in (1)
Bandwidth (0)
Output - Output directory (OUTPUT)
maxGeoPhytter - Maximum geophytter iterations (25)
TreesPerGeo - trees Per geodesic (25)
treeMult - tree multiplicity (1)
includeLeaves - include leaves? (False)
trees - input Tree file (Any txt file in INPUT)
'''
'''
You will see many things hard coded into this thing here.
That is because I don't want people messing with the settings.
If you really need something changed you may edit it but I think I set this up
well enough that you should just be able to search for the file needed
inside the output directory's tree.
'''

#This program's purpose is to get the geodesic of all the trees given
#Then to find chunks of data the trees according to that geodesic
#And get the geodesics of those chunks
#It will sample the geodesics (get points much like a graphing calculator graphs functions) in order to graph them
#Then it will compute the distance matrix between all the points to run mds on it.

#Gets the arguments from argv which is python's way to get arguments from command line

#Finds the tag inside of lis
#Called in getArguments to find where the arguments are
#Technically popping is unnesesarry but I feel better that the list gets shorter
#Because I call this function about 6 times
def findTag(tag,lis):
    try:
        a = lis.index(tag) #Returns error if not in list
        lis.pop(a) #pop tag
        return lis.pop(a) #pop argument
    except: return False
#If you need a number argument this is what to call
def findFloatTag(tag,lis):
    try: return float(findTag(tag,lis))
    except: return 0
def findTagOnly(tag,lis):
    try:
        a = lis.index(tag) #return error if not in list
        lis.pop(a) #pop tag
        return True
    except: return False

#Step 1 - Find the first component of the tree data
def findPC1(trees,output,maxGeoPhytter,includeLeaves):
    print('1 - Finding PC1s')
    rootedGeo = output+'rootedGeo.txt'
    unrootedGeo=output+'unrootedGeo.txt'
    projections=output+'projections.txt'
    outputG=output+'geoMakingInfo.txt'
    from runGeo import findGoodGeodesic
    findGoodGeodesic(trees,rootedGeo,unrootedGeo,projections,maxGeoPhytter, outputG, includeLeaves)
    realGeo = output+'truncatedunrootedGeo.txt'
    from runGeo import projectTreesToGeodesic
    projectTreesToGeodesic(trees,realGeo,projections)
    return realGeo, projections
#The reason so many versions of the geodesic appear is because GeoPhytter does weird things and I work with unrooted trees
#And because GeoPhytter does weird things and I wanted only the important part of the geodesic
#In Euclidean Space the differnce between a line and a line segment is what truncation is

#Step 2 - Find where it would be best to cut the data into chunks
def findAndUseSplits(output,bandwidth,projections,trees):
    print('2 - Finding Splits')
    indexCut=output+"KDE/indexCut.txt"
    call(['rscript','KernelDensityEstimator.r',str(bandwidth),projections,indexCut,output+'KDE/density.pdf'])

    print('Using Splits')
    treeBase=output+'KDE/PC2s/trees.txt'
    from useCuts import groupNewicks
    groupNewicks(trees,projections,indexCut,treeBase)
#As output (kinda) it groups the newicks in the tree file into seperate files
#The seperation for the trees gets the name of trees%.txt with a nonnegative number as the %
#The KDE might not have done a perfect job so the grouping algorithm checks for
#if there are a minimum of 4 trees inside the bins. If not it combines neighboring bins.
#So if you see it skipping numbers do not be alarmed. It was done with a purpose in mind.

#Step 3 - Find the second component of the data.
def findPC2s(output,maxGeoPhytter,includeLeaves):
    print('3 - Finding PC2s')
    rootedGeo2=output+'KDE/PC2s/rootedGeo.txt'
    unrootedGeo2=output+'KDE/PC2s/unrootedGeo.txt'
    projections2=output+'KDE/PC2s/projections.txt'
    treeBaseS=output+'KDE/PC2s/trees*.txt'
    output2=output+'KDE/PC2s/geoMakingInfo.txt'
    from runGeo import findManyGeodesics
    findManyGeodesics(glob(treeBaseS),rootedGeo2,unrootedGeo2,projections2,maxGeoPhytter,output2,includeLeaves)
    sortFiles(output)
    scanInfo(output)
#It will make geodesics the same way it did PC1.
#While it is making them it will be a mess in the PC2 folder so at the end
#It sorts it so that each bin gets its own subdirectory
#Which is a seperate function because it might be helpful
def sortFiles(output):
    print('Sorting Files')
    from useCuts import sortIntoFolders
    sortIntoFolders(output+'KDE/PC2s/')
def scanInfo(output):
    from runGeo import scanInfoFromPhytter
    allGeoInfo = [output+'geoMakingInfo.txt']+glob(output+'KDE/PC2s/*/geoMakingInfo*.txt')
    for gInfo in allGeoInfo: scanInfoFromPhytter(gInfo,gInfo,'a')

#Step 4 - Evenly samples the trees along the geodesics
def makeTreesOnGeos(output,realGeo,treesPerGeo):
    print('4 - Making Trees on Geodesics')
    realGeos2=output+'KDE/PC2s/trees*/truncated*tree*.txt'
    from runGeo import makeTreesManyGeodesics
    makeTreesManyGeodesics([realGeo]+glob(realGeos2),'tree.txt',treesPerGeo)
    treeBaseS=output+"KDE/PC2s/trees*/trees*.txt"
    geoTrees2=output+"KDE/PC2s/trees*/truncated*tree.txt"
    geoTree=output+"truncatedunrootedGeotree.txt"
    return geoTree, geoTrees2, treeBaseS
#Returns the thing you need to glob for in order to find the files again
#geoTrees is PC1 (you don't need to glob this it is a regular string),
#geoTrees2 are the PC2s, treeBaseS are the binned trees


#Step 5 - Finds the distance matrix and the coloring methods
def findColors(output,geoTree,geoTrees2,trees,treeBaseS,treesPerGeo,treeMult,includeLeaves):
    print('5 - Finding Distances and Topologies of all Trees')
    distances=output+'KDE/distances.txt'
    alltrees=output+'KDE/alltrees.txt'
    from CombnDist import combineAndDist
    combineAndDist([geoTree]+glob(geoTrees2)+[trees],alltrees,distances,treeMult,includeLeaves)
    allTopologies=output+'KDE/allTopologies.txt'
    from CombnDist import getRepeatTopologies
    getRepeatTopologies(alltrees,allTopologies,treeMult)
    allTopologies=output+'KDE/allTopologies_edited.txt'
    bins=output+'KDE/bins.txt'
    from CombnDist import getBins
    getBins(alltrees,treeBaseS,bins,treesPerGeo,treeMult)
    return distances,allTopologies,bins
#There are 3 methods to color. 2 of those need extra files to tell them how to color.
#distances is the file with the distance matrix.

#Step 6 - Plot
def plot(output,distances,allTopologies,bins,treesPerGeo,numGeos=False):
    print('6 - Plotting Distances')
    #The number of geodesics in the PC2 folders + the PC1
    if not numGeos: numGeos = len(glob(output+'KDE/PC2s/*'))+1
    call(['rscript','MDS.r',str(numGeos),str(treesPerGeo),distances,allTopologies,output+'KDE/Plots/RPlotTopology.pdf',output+'KDE/Plots/RplotDiff.pdf',bins,output+'KDE/Plots/RplotBins.pdf'])
#It just calls MDS which needs a lot of arguments.

#Step 7 - Plot 2nd seperately
def binGeodesicPlot(output,TreesPerGeo,bandwidth):
    for direc in glob(output+'KDE/PC2s/trees*/'):
        plot = direc+'plot/'
        if not path.exists(plot): makedirs(plot)
        tree = glob(direc+'trees*.txt')[0]
        geoTree = glob(direc+'*tree.txt')[0]
        distances = plot+'Distances.txt'
        alltrees = plot+'PlotTrees.txt'
        from CombnDist import combineAndDist
        combineAndDist([geoTree,tree],alltrees,distances)
        allTopologies=plot+'allTopologies.txt'
        from runGeo import getTopologies
        getTopologies(alltrees,allTopologies)
        allTopologies=plot+'allTopologies_edited.txt'
        call(['rscript','MDS.r','1',str(TreesPerGeo),distances,allTopologies,plot+'RPlotTopology.pdf',plot+'RplotDiff.pdf'])
        from runGeo import distancesToGeodesic
        distances = plot+'treeDist.txt'
        distancesToGeodesic(tree,geoTree,distances)
        call(['rscript','histogram.r',distances,str(bandwidth)])
        renames('Rplots.pdf',plot+'histogram'+str(bandwidth)+'.pdf')


basepath=path.dirname(__file__)
#to move the default IO folders outside the package:
#include the following stand-alone line:
#IOdefpath = path.abspath(path.join(basepath, "..", ".."))
#chage the following in the argument definition of pcakde:
#trees=IOdefpath+'/INPUT/*.txt'
#output=IOdefpath+'/OUTPUT/'

def pcakde(trees=glob('INPUT/*.txt')[0] if glob('INPUT/*.txt') else None,bandwidth=0,output='OUTPUT/',maxGeoPhytter=25,start=1,TreesPerGeo: int =25,treeMult: int =1,includeLeaves=False):
    try: trees
    except:
        print('Could not find Tree file')
        return (None,)*8
    if trees==None: return None

    if not output.endswith('/'): output+='/'
    if not path.exists(output): makedirs(output)
    if not path.exists(output+'KDE/PC2s'): makedirs(output+'KDE/PC2s')
    if not path.exists(output+'KDE/Plots'): makedirs(output+'KDE/Plots')

    treesPerGeo=int(treesPerGeo)
    treeMult=int(treeMult)

    if (start>0 and start<=1) or start==-1: realGeo,projections = findPC1(trees,output,maxGeoPhytter,includeLeaves)
    else: realGeo,projections=output+'truncatedunrootedGeo.txt',output+'projections.txt'

    if (start>0 and start<=2) or start==-2: findAndUseSplits(output,bandwidth,projections,trees)
    if (start>0 and start<=3) or start==-3: findPC2s(output,maxGeoPhytter,includeLeaves)

    if (start>0 and start<=4) or start==-4: geoTree,geoTrees2,treeBaseS = makeTreesOnGeos(output,realGeo,TreesPerGeo)
    else: geoTree,geoTrees2,treeBaseS=output+"truncatedunrootedGeotree.txt",output+"KDE/PC2s/trees*/truncated*tree.txt",output+"KDE/PC2s/trees*/trees*.txt"

    if (start>0 and start<=5) or start==-5: distances,allTopologies,bins = findColors(output,geoTree,geoTrees2,trees,treeBaseS,TreesPerGeo,treeMult,includeLeaves)
    else: distances,allTopologies,bins=output+'KDE/distances.txt',output+'KDE/allTopologies_edited.txt',output+'KDE/bins.txt'

    if (start>0 and start<=6) or start==-6: plot(output,distances,allTopologies,bins,TreesPerGeo)
    if start==7 or start==-7: binGeodesicPlot(output,TreesPerGeo,bandwidth)

#This is your global directory
#There should be 3 folders: INPUT and OUTPUT/KDE/{PC2s,Plots}
#And some jar and python and r files

directory = path.abspath(basepath)
chdir(directory)
