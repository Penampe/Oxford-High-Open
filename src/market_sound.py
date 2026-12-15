# SPDX-License-Identifier: GPL-3.0-or-later
"""Foley for the twelve studies. Rain.wav, oscillators and seeded noise only."""
from pathlib import Path
import wave
import numpy as np

def make(root):
    with wave.open(str(root/'Rain.wav')) as f:
        rate=f.getframerate()
        assert rate==32000 and f.getnchannels()==2 and f.getsampwidth()==2
        f.setpos(54*rate)
        rain=np.frombuffer(f.readframes(48*rate),dtype='<i2').reshape(-1,2)/32768.
    t=np.arange(len(rain))/rate
    rng=np.random.default_rng(1774)
    tau=2*np.pi
    def fade(lo,hi):
        x=np.clip((t-lo)/(hi-lo),0,1)
        return x*x*(3-2*x)
    def filtered(x,lo,hi):
        hz=np.fft.rfftfreq(len(x),1/rate)
        return np.fft.irfft(np.fft.rfft(x)*(1-np.exp(-(hz/lo)**2))/(1+(hz/hi)**4),n=len(x))
    def noise(n,lo,hi):
        v=filtered(rng.normal(size=n),lo,hi)
        return v/np.std(v)
    # Street noise loses its treble first under the lintel. In the court it
    # arrives indirectly, echoed once off the opposite wall.
    court=fade(3.85,4.4)-fade(7.62,8.14)
    hall=fade(36.95,39.32)
    wet=rain*(1-.69*court-.95*hall)[:,None]
    for c in range(2):
        low=filtered(rain[:,c],53,766)
        wet[:,c]+=low*(.31*hall+.48*court)
        wet[:,c]+=.16*court*np.roll(rain[:,1-c],int(rate*(.128+.013*c)))
    tail=13*rate
    room=np.zeros((tail,2))
    u=np.arange(tail)/rate
    for c in range(2):
        room[:,c]=.011*noise(tail,145,590)+.012*noise(tail,1260,5100)
    def put(sec,v,side):
        start=round((sec-35)*rate)
        n=min(tail-start,len(v))
        if n>0:room[start:start+n]+=v[:n,None]*np.sqrt([1-side,side])
    # Sporadic impacts on glass, two sets of shoes on flags and a crate.
    x=np.arange(int(rate*.21))/rate
    for _ in range(860):
        f=rng.uniform(540,3130)
        d=.036*rng.random()**2*np.exp(-x*rng.uniform(57,170))
        put(rng.uniform(35,48),d*(np.sin(tau*x*f)+.34*np.sin(tau*x*1.717*f)),rng.random())
    for when,n,pan,step in [(37.2,10,.25,.528),(41.62,9,.74,.476)]:
        for i in range(n):
            a=rng.uniform(94,155)
            v=.095*np.sin(tau*a*x)*np.exp(-x*46)+.04*noise(len(x),265,3570)*np.exp(-x*24)
            v+=.012*noise(len(x),1346,5760)*np.exp(-((x-.084)/.036)**2)
            put(when+step*i+rng.normal(0,.012),(.72+.23*np.sin(i*.63))*v,pan+.03*(-1)**i)
    for when in (40.36,40.53,43.81):
        put(when,.092*noise(len(x),128,712)*np.exp(-x*35),.13)
    # A gentle alternating escapement is audible close to the hanging clock.
    for i in range(9):
        v=np.sin(tau*(924+219*(i%2))*x)+.66*noise(len(x),1170,3200)
        put(43.56+i*.5,(.027+.006*i)*v*np.exp(-x*170),.46)
    # Short, asymmetric reflections and a frequency-damped diffuse tail.
    direct=room.copy()
    for c in range(2):
        q=np.arange(rate)/rate
        impulse=noise(rate,180,3400)*np.exp(-q*6.15)*np.minimum(1,q/.06)
        impulse*=.17/np.linalg.norm(impulse)
        for delay,amp in ((.021,.27),(.043,.18),(.084,.11)):
            impulse[round(rate*(delay+.005*c))]+=amp
        room[:,c]+=np.fft.irfft(np.fft.rfft(direct.mean(axis=1),tail+rate)*np.fft.rfft(impulse,tail+rate))[:tail]
    wet[-tail:]+=room*fade(36.63,39.91)[-tail:,None]
    wet*=(fade(0,.61)*(1-fade(46.71,48)))[:,None]
    mix=wet*min(.049/np.sqrt((wet**2).mean()),.72/abs(wet).max())
    assert np.sqrt((mix[-7*rate:-rate]**2).mean())>.012
    dest=root/'proofs'/'Market.wav'
    dest.parent.mkdir(exist_ok=True,parents=True)
    with wave.open(str(dest),'wb') as f:
        f.setparams((2,2,rate,len(mix),'NONE',''))
        f.writeframes(np.rint(mix*32767).astype('<i2').tobytes())
    return dest

if __name__=='__main__':
    print(make(Path(__file__).resolve().parents[1]))
