#!/bin/bash
# sheet.sh out.jpg shot...   quick stills
o=$1; shift; printf "%s\n" "$@" | TH=1 xargs -P 2 -I{} bash -c 'python3 rshot.py still {} 324 576 6 ${U:-.7} 2>&1 | grep -E "^STILL|Error|rror:|line [0-9]+, in s" | grep -v CUEW'
python3 - $o "$@" <<'E'
import sys,cv2,numpy as np
ims=[]
for n in sys.argv[2:]:
    i=cv2.imread(f"/tmp/st_{n}.png"); i=np.zeros((576,324,3),np.uint8) if i is None else i; cv2.putText(i,n,(6,20),0,.6,(0,255,255),2); ims.append(i)
while len(ims)%6: ims.append(np.zeros((576,324,3),np.uint8))
cv2.imwrite(sys.argv[1],cv2.vconcat([cv2.hconcat(ims[k:k+6]) for k in range(0,len(ims),6)]))
E
