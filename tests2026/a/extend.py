exec(open('paths.py').read().split('rows=[]')[0])
import scipy.optimize as opt
def run(R,W,O,ws,dep):
 plane=still-u(W)*ws*time[:,None]/3600
 N=u(W+O+90)
 rho=((R*np.cos(dep*rad)*los[0]-plane)@N)/(los@N)
 H=R*np.sin(dep*rad)
 return rho,H
def angles(rho,H):return np.arctan(H/rho)/rad
