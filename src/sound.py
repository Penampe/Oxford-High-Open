# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
import numpy as np,wave
from pathlib import Path
sr=32000;N=sr*120;t=np.arange(N)/sr;R=np.random.default_rng(1826)
def band(lo,hi):
 f=np.fft.rfftfreq(N,1/sr)
 x=np.fft.irfft(np.fft.rfft(R.normal(size=N))*(1-np.exp(-(f/lo)**2))/(1+(f/hi)**3))
 return x/x.std()
road=band(59,240);wind=band(300,1810)
y=np.zeros((N,2))
for i in range(2):
 y[:,i]=.016*band(750,8100)+.009*band(260,3800)+.011*wind+.014*road
 for x in [16,46,82,101]:
  y[:,i]+=.033*np.exp(-((t-x-.26*i)/2.42)**2)*band(106,1321)
 y[:,i]*=.84+.12*np.sin(t*.54)+.082*np.sin(t*1.73)
for i in range(15800):
 p=R.integers(N-1900);x=t[:1760];f=R.uniform(625,6830)
 v=np.exp(-x*R.uniform(96,560))*np.sin(6.283*x*f*(1+x*R.uniform(-3,5)))*R.uniform(.005,.082)
 y[p:p+len(v)]+=v[:,None]*R.uniform(.12,1,2)
for sec,note in [(7,329.63),(10,246.94),(14,293.66),(17,220),(68,392),(71,329.63),(75,261.63),(105,293.66),(108,246.94),(111,196)]:
 x=t[:sr*8];p=sr*sec
 for j,r in enumerate([.501,1,1.202,1.503,2.005,2.718,3.01,4.234]):
  v=.031*np.sin(6.283*r*note*x)*np.exp(-x*(.61+j*.17))*(1-np.exp(-x*147))/(1+.24*j)
  y[p:p+len(v)]+=v[:,None]*R.uniform(.59,1,2)
# Free-running ambience across the walking loop. Add a thirteen-second
# coda for the faster traversal, with a final bell into the street noise.
for sec,pan in [(36,.15),(61,.72),(65,.29),(72,.73),(91,.46)]:
 for j in range(7):
  start=int(sr*(sec+j*.489+R.normal()*.014))
  wet=np.arange(4800)/sr
  step=np.sin(2*np.pi*R.uniform(80,128)*wet)*np.exp(-wet*49)*.012
  step+=R.normal(size=len(wet))*.007*np.exp(-wet*19)
  a=np.clip(pan+(j-3)*.08,.06,.94)
  y[start:start+len(step)]+=step[:,None]*np.array([1-a,a])
y*=np.clip(np.minimum(t/.012,(120-t)/.012),0,1)[:,None]
coda=y[25*sr:39*sr].copy()
u=np.arange(len(coda))/sr
for i in range(2):
 for n,freq in enumerate([164.8,329.6,395.5,494.1,661.1,900.1]):
  a=np.maximum(u-3.24-.028*i,0)
  coda[:,i]+=.026*np.sin(2*np.pi*freq*a)*np.exp(-(.58+.14*n)*a)*(1-np.exp(-a*96))/(1+n*.3)
coda*=np.clip(np.minimum(u/.025,(132.93-120-u)/2.48),0,1)[:,None]
y[:sr]*=np.minimum(1,t[:sr]*3)[:,None]
y=np.concatenate([y,coda]);N=len(y)
with wave.open(str(Path(__file__).resolve().parents[1]/'Rain.wav'),'wb') as f:
 f.setparams((2,2,sr,N,'NONE',''));f.writeframes((np.tanh(y*2.1)*32767).astype('<i2').tobytes())
