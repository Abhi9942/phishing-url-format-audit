from experiment import *
import sys
w=Path(sys.argv[1])
d=load()
print(len(d),flush=True)
d.to_pickle(w/'d')
np.save(w/'x',matrices(d.url))
