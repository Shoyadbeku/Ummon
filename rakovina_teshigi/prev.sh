# bash prev.sh <out> <frames> : quick contact sheet preview, split over two processes
O=$1; A=$2; B=$3; rm -rf $O; mkdir -p $O
HASH="#s0.25" node render.mjs $O $A 1 0.9 & HASH="#s0.25" node render.mjs $O $B 1 0.9 & wait
