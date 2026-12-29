"""asphalt under the cut corners of the square behind the church, where the old street stopped short of the new ground"""
import numpy as np
BOX=((-78.,-65.5,74.5,87.),(26.5,38.,74.5,86.),(-77.,-68.5,181.5,190.),(29.5,38.,181.5,190.));Z=-.012
def web():
    V=np.array([(x,y,Z) for a,b,c,d in BOX for x,y in((a,c),(b,c),(b,d),(a,d))],'f8');T=np.array([(4*k+i,4*k+j,4*k+l) for k in range(len(BOX)) for i,j,l in((0,1,2),(0,2,3))],'i4');n=len(V)
    return V,T,np.tile([.0561,.0545,.0482],(n,1)),np.tile([0,0,1.],(n,1)),np.ones(n),np.array(['asphalt']*n)
