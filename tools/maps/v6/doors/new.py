"""python3 new.py -> /tmp/new.pkl: maps as they are now with their collision"""
import sys,pickle; sys.path[:0]=['/root/mp']
import chk, maps2 as MM, cover, solids as SO
MS=[chk.ready(F) for F in MM.MAPS]; SOL=cover.run(MS,SO.run(MS,False),False); pickle.dump((MS,SOL),open('/tmp/new.pkl','wb')); [SO.walk(m,SOL) for m in MS]
