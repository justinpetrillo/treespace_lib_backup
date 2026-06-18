from subprocess import call
from os import renames
from glob import glob
from sys import argv

def distancesToGeodesic(treeFile, geodesicFile, outputFile='output.txt', epsilon=.01):
    callList = ('java -jar ../PCA.jar -u -a distances_to_geo -e').split()+[str(epsilon),'-f',geodesicFile,'-o',outputFile,treeFile]
    return not call(callList)

def callNrename(i,outputFile='output.txt'):
    call(['rscript','histogram.r',outputFile,str(i)])
    renames('Rplots.pdf','Rplots'+str(i)+'.pdf')

def findTag(tag,lis):
    try:
        a = lis.index(tag)
        lis.pop(a)
        return lis.pop(a)
    except: return False

def readLen(file): return len(open(file).read())

def main(argv):
    #If you specified the files then you are done with this step
    trees = findTag('-t',argv)
    geo = findTag('-g',argv)
    #If not it will search for something in the INPUT directory
    if not (trees and geo):
        pos = glob('INPUT/*.txt')
        #If there are 2 things in there it will use the shorter one as the geodesic
        if len(pos)==2: geo,trees=sorted(pos, key=readLen)
        #If there is onlyy 1 thing in there it will only assign it if you specified the other one
        elif len(pos)==1:
            if trees: geo = pos[0]
            elif geo: trees = pos[0]
        #If after all that it still isn't complete there us nothing this program can do to continue    
        if not (trees and geo):
            print("There's no info to use...")
            return None
    #Once found, it runs PCA alg: distance to geo
    distancesToGeodesic(trees,geo)
    #Then depeding on what else was passed in it runs histogram with different bins
    try:
        #if there are 2 numbers at the end it returns a range of rPlots
        if len(argv)>2:
            mi = int(argv[1])
            if mi>1: mi=1
            for i in range(mi+1,int(argv[2])): callNrename(i)
        #if there is only 1 number it just gives that number
        elif len(argv)==2: callNrename(int(argv[1]))
        else: raise Exception()
    #if anything at all goes wrong the final choice is 6 bins
    except: callNrename(6)
     
main(argv)
