# films scenes one after the other, each in a game of its own: bash film/scenes.sh [sound] <scene> ...   A scene that fails is tried once more
cd "$(dirname "$0")/.."; export COASTER_VIEW=1; [ "$1" = rec ] && { export COASTER_REC=1 COASTER_SOUND=0.08; shift; }; [ "$1" = sound ] && { export COASTER_SOUND=0.08; shift; }
free(){ python -B -X utf8 test/lab.py status | grep -q "'idle': True, 'active': False" || { python -B -X utf8 test/lab.py stop; sleep 8; python -B -X utf8 test/lab.py reset; }; }
for N in "$@"; do [ -z "$N" ] && continue; for t in 1 2; do free; echo "== $N $t $(date +%H:%M:%S)"; timeout 1700 python -B -X utf8 -u film/scenes.py ${N//:/ } 2>&1 | grep --line-buffered -vE "^opened|pipe|프로필"; R=${PIPESTATUS[0]}; free; [ $R = 0 ] && break; done; done; echo ALLDONE
