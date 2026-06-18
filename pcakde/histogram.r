args <- commandArgs(trailingOnly=T)
data <- scan(args[1])
brkN <- as.numeric(args[2])
if (brkN>0) {
	ma = max(data)
	mi = min(data)
	span <- (0:brkN)*(ma-mi)/brkN+mi
	hist(data, breaks=span, labels=T, freq=T)
} else {
	hist(data, labels=T, freq=T)
}