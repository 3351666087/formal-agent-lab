#!/bin/sh
# block_next.sh: once this card's share of Granite 4.2 8B's redraw is over (logs/BLOCK_ALL_DONE), redraw the rows of
# Llama 3.1 8B that the school cluster handed over (slice c1b, in isoflaw-block). The weights file was checked against
# the cluster's checksum by hand before this was started. Log: logs/block-next.log; the end is logs/BLOCK_NEXT_DONE.
R=/root/autodl-tmp
cd $R || exit 1
L=$R/logs/block-next.log
while [ ! -f logs/BLOCK_ALL_DONE ]; do sleep 10; done
echo "$(date +%T) llama-3.1-8b: starting" >> $L
sh isoflaw/autodl/redraw_block.sh llama-3.1-8b 32768 --jinja < /dev/null
echo "$(date +%T) llama-3.1-8b: ended rc=$?" >> $L
touch logs/BLOCK_NEXT_DONE
