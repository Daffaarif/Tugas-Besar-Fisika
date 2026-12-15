set terminal pngcairo size 1200,580 font 'Arial,17' background rgb 'white'
set datafile separator comma
set datafile columnheaders
set grid ytics lc rgb '#dce4eb'
set border 3 lc rgb '#334155'
set tics nomirror
set key left top opaque
set lmargin 10
set rmargin 5
set bmargin 4
set style line 1 lc rgb '#53657a' lw 3 dt 2
set style line 2 lc rgb '#00758a' lw 4 pt 7 ps 1.2
set style line 3 lc rgb '#b94b16' lw 2 pt 5 ps 0.85
set xlabel 'Waktu (s)'
set ylabel 'Kecepatan puli pengikut (RPM)'
set xrange [0:20]
set yrange [0:*]
stats 'data/waktu.csv' using 8 nooutput
if (STATS_min < 20) {
    set arrow 1 from first STATS_min,graph 0 to first STATS_min,graph 1 nohead dt 3 lw 2 lc rgb '#b94b16'
    set label 1 sprintf('Awal selip: %.2f s', STATS_min) at first (STATS_min+0.25),graph 0.23 tc rgb '#943a14'
}
set output '01_kecepatan.png'
plot 'data/waktu.csv' using 1:3 with lines ls 1 title 'Acuan tanpa selip', \
     '' using 1:4 with lines ls 2 title 'Model dengan batas gesekan'
unset arrow 1
unset label 1
set output '02_takometer.png'
set xrange [8:20]
set yrange [70:116]
plot 'data/takometer.csv' using 1:6 with lines ls 2 title 'Rata-rata model per jendela', \
     '' using 1:5 with points ls 3 title 'Pembacaan takometer virtual'
set output '03_tegangan.png'
unset key
set xlabel 'Tegangan awal sabuk (N)'
set ylabel 'RPM puli pengikut pada akhir simulasi'
set xrange [8:27]
set xtics (10,15,25)
set yrange [0:215]
plot 'data/tegangan.csv' using 1:4 with linespoints ls 2 notitle, \
     '' using 1:4:(sprintf('%.2f', $4)) with labels offset 0,1 notitle
set output '04_gesek.png'
set xlabel 'Koefisien gesek (tanpa satuan)'
set xrange [0.11:0.49]
set xtics (0.15,0.30,0.45)
plot 'data/gesek.csv' using 1:4 with linespoints ls 2 notitle, \
     '' using 1:4:(sprintf('%.2f', $4)) with labels offset 0,1 notitle
unset output
