# Simulasi selip transmisi sabuk–puli

Mulai dari folder `Hasil_Simulasi`. Berkas `laporan.pdf` sudah dikompilasi dari `laporan.tex` memakai kelas MDPI dari template dosen.

## Ulangi hasil

1. Jalankan `py simulasi.py` (Python 3, tanpa paket tambahan). Data CSV masuk ke `data/`. Ringkasan dan galat muncul di terminal; pemeriksaan otomatis berjalan langsung.
2. Jalankan `gnuplot grafik.gp` dari folder ini. Jika Gnuplot belum ada di PATH Windows, gunakan `& 'C:\Program Files\gnuplot\bin\gnuplot.exe' grafik.gp` di PowerShell. Hasilnya empat PNG bernomor 01–04.
3. Dengan TeX Live atau MiKTeX serta paket yang diminta kelas MDPI, jalankan `pdflatex -interaction=nonstopmode -halt-on-error laporan.tex` dua kali agar rujukan silang terisi. Biarkan `Definitions/` sejajar dengan `laporan.tex`.

Data `waktu.csv` berisi keluaran model setiap langkah, `takometer.csv` berisi hasil tiap jendela 0,5 s, dan `tegangan.csv` serta `gesek.csv` berisi hasil variasi satu parameter. Nilai `nan` menyatakan rasio tidak terdefinisi saat penyebut nol. Waktu potong yang melebihi 20 s berarti selip tidak terjadi dalam durasi simulasi.
