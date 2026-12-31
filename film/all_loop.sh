# films every scene, each in a game of its own; a scene that fails is tried once more
cd "$(dirname "$0")/.."; export COASTER_VIEW=1
free(){ python -B -X utf8 test/lab.py status | grep -q "'idle': True" || { python -B -X utf8 test/lab.py stop; sleep 8; python -B -X utf8 test/lab.py reset; }; }
one(){ N=$1; shift; for t in 1 2; do free; timeout 1500 python -B -X utf8 -u film/film.py "$@" 2>&1 | grep --line-buffered -E "pictures|Error|rror:|Timeout"; free; [ -f "build/film/$N/times.json" ] && return; echo "again $N"; done; }
[ $# = 0 ] && set -- set-dragon connect-build high-station set-wizard set-eight set-switchback set-mouse set-rabbit set-wolves set-cyclone set-pretzel ride-dragon chase-dragon
for N in "$@"; do case $N in set-*) one $N sets ${N#set-};; connect-*) one $N connect;; high-*) one $N high;; ride-*) one $N ride ${N#ride-};; chase-*) one $N chase ${N#chase-} 24 60;; esac; done; echo ALLDONE
