#!/bin/bash
# build.sh NN  -> Mushiking_ES_vNN.gba (texto + gráficos) y zip en outputs
set -eo pipefail; cd /home/claude/w; O=/mnt/user-data/outputs; N=$1
python3 mh/aplica.py $O/mushiking_guion_jp.csv mh/guion/bloque*.txt >/dev/null
python3 mh/inserta.py rom/*.gba $O/mushiking_guion_jp.csv /tmp/b0.gba | tail -1; test ${PIPESTATUS[0]} -eq 0
(cd gfx && python3 patch.py /tmp/b0.gba /tmp/b1.gba >/dev/null && python3 ui_patch.py /tmp/b1.gba /tmp/b2.gba | tail -1)
cp /tmp/b2.gba Mushiking_ES_v$N.gba; cp /tmp/b2.gba /tmp/Mushiking_ES_v$N.gba
rm -f $O/Mushiking_ES_v*.zip; (cd /tmp && zip -q -9 $O/Mushiking_ES_v$N.zip Mushiking_ES_v$N.gba); ls -la $O/Mushiking_ES_v$N.zip
