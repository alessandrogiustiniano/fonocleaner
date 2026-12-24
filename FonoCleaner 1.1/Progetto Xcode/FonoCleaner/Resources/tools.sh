#!/bin/bash
###############################################################################
#  tools.sh  -  spazio libero sul disco e peso della cartella (in KB)
#  USO: tools.sh space <cartella>
###############################################################################
export LC_ALL=C LANG=C
if [ "$1" = "space" ]; then
  df -k "$2" 2>/dev/null | awk 'NR==2{print "AVAIL_KB "$4}'
  du -sk "$2" 2>/dev/null | awk '{print "SRC_KB "$1}'
fi
