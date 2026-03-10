#!/bin/bash

#i=0

#while [[ -r "imperialcollege_$i" ]]; do
#    cd imperialcollege_$i
#    python ~/myrepos/imperialcollegeaveraging/averaging.py
#    cd ..
#    ((i++))
#done

minRun=0
maxRun=80

for ((i=$minRun;i<=$maxRun;i++)); do
    echo $i
    cd imperialcollege_$i
    python ~/myrepos/imperialcollegeaveraging/averaging.py
    cd ..
done