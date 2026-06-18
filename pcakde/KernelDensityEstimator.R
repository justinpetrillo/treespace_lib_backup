args <- commandArgs(trailingOnly = TRUE)

bandwidth <- as.numeric(args[1])
filename <- args[2]
indexCut <- args[3]
plot <- args[4]

diss <- scan(filename)

squish <- function(a,b,c) {return ((a>b) & (b<c))}
getArr <- function(d) {
	a <- .5
	for (i in 2:(length(d$y)-1)) {
		if (squish(d$y[i-1],d$y[i],d$y[i+1])) {a<-append(a,d$x[i])}
	}
	if (length(a)>1) {a <- a[-1]}
	return(a)
}
	
if (bandwidth < 0) {
	diss <- sort(diss)
	size <- length(diss) / -bandwidth
	ar <- 1:-(bandwidth+1) * size
	a <- diss[ar]
}  

if (bandwidth == 0) {
	a <- length(getArr(density(diss, bw=bw.nrd(c(0,.02)), kernel="gaussian", from=0, to=1)))
	for (band in (3:20)/100) {
		len = length(getArr(density(diss, bw=bw.nrd(c(0,band)), kernel="gaussian", from=0, to=1)))
		if (len==1) {break}
		a <- append(a,len)
	}
	pdf(paste(substring(plot,0,nchar(plot)-4),"Auto.pdf",sep='-'))
	plot(a)
	dev.off()
	num = round(sum(a[-1])/length(a[-1]))+1
	index <- NA
	while (is.na(index)) {
		num=num-1
		index <- match(num,a[-1])
	}
	bandwidth = index/100
}

if (bandwidth > 0) {
	d <- density(diss, bw=bw.nrd(c(0,bandwidth)), kernel="gaussian", from=0, to=1)
	a <- getArr(d)
	pdf(plot)
	cat(bandwidth, filename, indexCut, plot, file=paste(substring(plot,0,nchar(plot)-4),"txt",sep='.'))
	plot(d)
	dev.off()
}

write(a, file = indexCut)