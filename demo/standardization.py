from scipy.special import expit

def targets(a,b,c):
    p0=(expit(a)+expit(a+c))/2
    p1=(expit(a+b)+expit(a+b+c))/2
    return p0,p1,p1-p0,p1/p0
