library("rgl")
library("tcltk")

#Get Commands
args <- commandArgs(trailingOnly = TRUE)
numberOfGeodesic <- as.numeric(args[1])
treesPerGeo <- as.numeric(args[2])
distanceFile <- args[3]
topologies <- args[4] 
plotTopologies <- args[5]
plotDiff <- args[6]
if (length(args)>6) {
	binFile <- args[7]
	binPlot <- args[8]
}

#Distance Read
data_RF<-scan(distanceFile)
root = sqrt(length(data_RF))
dist_mat_RF<-matrix(data_RF,root,root)

#MDS
fit<-cmdscale(dist_mat_RF,eig=TRUE,k=2)
d2_x<-fit$points[,1]
d2_y<-fit$points[,2]
fit_3D<-cmdscale(dist_mat_RF,eig=TRUE,k=3)
d3_x<-fit_3D$points[,1]
d3_y<-fit_3D$points[,2]
d3_z<-fit_3D$points[,3]

#Topology
labels<-read.table(topologies)$V1
n = max(labels)
col.list<-rainbow(n)
palette(col.list)
pdf(plotTopologies)
plot(d2_x,d2_y,pch=19,col=col.list[labels],xlab="x",ylab="y",main="MDS Topology")
legend("bottomleft",legend = unique(sort(labels)), fill=col.list[unique(sort(labels))], bg = "white", ncol = 7)
dev.off()
open3d()
plot3d(d3_x,d3_y,d3_z,size=8,col=col.list[labels],xlab="x",ylab="y",zlab="z", main="MDS Topology")

#Different File Origin
labels<-c()
for (i in 1:numberOfGeodesic) {labels<-c(labels,rep(i,treesPerGeo))}
labels<-c(labels,rep(numberOfGeodesic+1,root-length(labels)))
n <- max(labels)
col.list<-rainbow(n)
palette(col.list)
pdf(plotDiff)
plot(d2_x,d2_y,pch=19,col=col.list[labels],xlab="x",ylab="y",main="MDS Diff")
legend("bottomleft",legend=unique(sort(labels)), fill=col.list[unique(sort(labels))], bg = "white", ncol = 7)
dev.off()
open3d()
plot3d(d3_x,d3_y,d3_z,size=8,col=col.list[labels],xlab="x",ylab="y",zlab="z", main="MDS Diff")

if (length(args)>6) {
#Bin
labels<-read.table(binFile)$V1
n = max(labels)
col.list<-rainbow(n)
palette(col.list)
pdf(binPlot)
plot(d2_x,d2_y,pch=19,col=col.list[labels],xlab="x",ylab="y",main="MDS Bins")
legend("bottomleft",legend = unique(sort(labels)), fill=col.list[unique(sort(labels))], bg = "white", ncol = 7)
dev.off()
open3d()
plot3d(d3_x,d3_y,d3_z,size=8,col=col.list[labels],xlab="x",ylab="y",zlab="z", main="MDS Bins")
}

graphics.off()
tk_messageBox(message="Press OK to end")