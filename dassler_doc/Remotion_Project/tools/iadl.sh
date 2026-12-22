g(){ [ -s "ia/$1" ] || curl -sL --retry 4 --retry-delay 5 -m 900 -o "ia/$1.part" "https://archive.org/download/$2" && mv "ia/$1.part" "ia/$1" && echo "$1 $(stat -c %s ia/$1)" >> iadl.log; }
g oly36.mp4 0684_Highlights_of_the_1936_Olympics_Berlin_22_01_06_00/0684_Highlights_of_the_1936_Olympics_Berlin_22_01_06_00.mp4 &
g raf43.mp4 youtube-6iZjpy81QJQ/6iZjpy81QJQ.mp4 &
g postwar.mp4 PostwarG/PostwarG.mp4 &
wait
g tiyl.mp4 this_is_your_life_jesse_owens/this_is_your_life_jesse_owens.mp4 &
g wm54.mp4 "west-germany-hungary-fifa-world-cup-1954-final/West%20Germany%20-%20Hungary_FIFA%20World%20Cup%201954%20Final.mp4" &
g wm70.mp4 "1970-fifa-world-cup-final-brazil-italy/1970%20FIFA%20World%20Cup%20Final_Brazil-Italy.mp4" &
g puma94.mp4 "puma-shoes-advert-1994/1994-06-1x-MTV-Europe-Puma---480p.mp4" &
g puma92.mp4 "PumaShoesAdvert/Puma%20Shoes%20Advert.mp4" &
wait
g goals70.mp4 "1970-fifa-world-cup-all-goals/1970%20FIFA%20World%20Cup_All%20Goals.mp4"
echo DONE >> iadl.log
