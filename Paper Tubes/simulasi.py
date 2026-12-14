"""Simulasi sabuk–puli dan dua takometer optik."""
import csv
from math import asin, expm1, floor, pi, tanh
from pathlib import Path

# Parameter studi kasus; sumber dan batasnya dijelaskan dalam laporan.
R1, R2, C = 0.025, 0.050, 0.25  # m
I1, I2 = 0.0002, 0.005           # kg m^2
ALPHA1, TAU0, B = 2.0, 0.20, 0.040  # rad/s^2, N m, N m s/rad
T0, MU = 15.0, 0.30
DURASI, DT = 20, 0.01
MARKA, GATE = 60, 0.5
T_VARIASI, MU_VARIASI = (10, T0, 25), (0.15, MU, 0.45)

K = R1 / R2
A2 = K * ALPHA1
BETA = pi - 2 * asin((R2 - R1) / C)
RPM = 60 / (2 * pi)
DATA = Path(__file__).resolve().parent / 'data'


def model(tegangan, mu, dt):
    batas = 2 * tegangan * tanh(mu * BETA / 2)
    ts = (batas * R2 - TAU0 - I2 * A2) / (B * A2)
    if ts < 0 or not 0 < dt * B / I2 < 1:
        raise ValueError('Pilih parameter tanpa selip awal dan 0 < dt < I2/B.')
    if not abs(round(DURASI / dt) * dt - DURASI) < 1e-10:
        raise ValueError('Langkah waktu harus membagi durasi simulasi.')
    omega, sudut = 0.0, 0.0
    galat_maks = 0.0
    for i in range(round(DURASI / dt) + 1):
        t = i * dt
        awal = (i - 1) * dt
        if i and t > ts:
            # ponytail: Euler cukup untuk uji ini; kecilkan dt untuk akurasi lebih baik.
            mulai = max(awal, ts)
            if awal < ts:
                omega = A2 * ts
            omega_baru = omega + (t - mulai) * (batas * R2 - TAU0 - B * omega) / I2
        else:
            omega_baru = A2 * t
        if i:
            sudut += (omega + omega_baru) / 2 * dt
        omega = omega_baru
        ideal = A2 * t
        gaya = min(batas, (I2 * A2 + TAU0 + B * ideal) / R2)
        selip = 100 * (1 - omega / ideal) if t else float('nan')
        analitik = ideal if t <= ts else A2 * ts - I2 * A2 / B * expm1(-B * (t - ts) / I2)
        galat_maks = max(galat_maks, abs(omega - analitik) * RPM)
        yield t, ALPHA1 * t * RPM, ideal * RPM, omega * RPM, selip, gaya, batas, ts, sudut, galat_maks


def takometer(baris):
    interval = round(GATE / DT)
    if MARKA <= 0 or interval < 1 or abs(interval * DT - GATE) > 1e-10:
        raise ValueError('Gunakan jumlah marka positif dan gate kelipatan dt.')
    pulsa_per_rad = MARKA / (2 * pi)
    skala = 60 / (MARKA * GATE)
    t_lama = sudut1_lama = sudut2_lama = 0.0
    for t, _, _, _, _, _, _, _, sudut2, _ in baris[interval::interval]:
        sudut1 = ALPHA1 * t**2 / 2
        n1, n2 = (floor(x * pulsa_per_rad) - floor(y * pulsa_per_rad)
                  for x, y in ((sudut1, sudut1_lama), (sudut2, sudut2_lama)))
        ref1 = (sudut1 - sudut1_lama) * RPM / GATE
        ref2 = (sudut2 - sudut2_lama) * RPM / GATE
        assert abs(n1 * skala - ref1) <= skala + 1e-9
        assert abs(n2 * skala - ref2) <= skala + 1e-9
        selip_ukur = 100 * (1 - n2 / (K * n1)) if n1 else float('nan')
        selip_ref = 100 * (1 - ref2 / (K * ref1))
        yield (t + t_lama) / 2, n1, n2, n1 * skala, n2 * skala, ref2, selip_ukur, selip_ref
        t_lama, sudut1_lama, sudut2_lama = t, sudut1, sudut2


def ekspor(nama, kepala, baris):
    with (DATA / f'{nama}.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(kepala.split())
        w.writerows((f'{x:.10g}' for x in row) for row in baris)


def main():
    DATA.mkdir(exist_ok=True)
    baseline = list(model(T0, MU, DT))
    akhir = baseline[-1]
    assert all(-1e-9 <= row[3] <= row[2] + 1e-9 and row[5] <= row[6] + 1e-9 for row in baseline)
    assert all(abs(row[3] - K * row[1]) < 1e-9 for row in baseline if row[0] <= row[7])
    galat = [list(model(T0, MU, h))[-1][9] for h in (DT, DT / 2, DT / 4)]
    if akhir[7] < DURASI - 2 * DT:
        assert 0 < galat[2] < galat[1] < galat[0]
    ekspor('waktu', 't RPM1 RPM2_ideal RPM2_model selip_persen gaya_N batas_N t_selip sudut2_rad galat_maks_RPM', baseline)
    sensor = list(takometer(baseline))
    ekspor('takometer', 't_tengah pulsa1 pulsa2 RPM1_ukur RPM2_ukur RPM2_rerata selip_ukur_persen selip_rerata_persen', sensor)
    print(f'Baseline: beta={BETA:.5f} rad; Fmaks={akhir[6]:.5f} N; ts={akhir[7]:.5f} s; RPM2={akhir[3]:.5f}; selip={akhir[4]:.5f}%')
    print(f'Tegangan minimum tanpa selip pada akhir simulasi: {(I2*A2 + TAU0 + B*A2*DURASI)/(2*R2*tanh(MU*BETA/2)):.5f} N')
    print('Galat maksimum (RPM):', galat)
    print('Gate terakhir:', sensor[-1])
    print('Galat maksimum pembacaan RPM2:', max(abs(r[4] - r[5]) for r in sensor))
    for nama, nilai, studi in (('tegangan', T_VARIASI, lambda x: model(x, MU, DT)),
                                ('gesek', MU_VARIASI, lambda x: model(T0, x, DT))):
        hasil = []
        for x in nilai:
            row = list(studi(x))[-1]
            hasil.append((x, row[6], row[7], row[3], row[4]))
        ekspor(nama, f'{nama} batas_N t_potong_teoretis RPM2_akhir selip_akhir_persen', hasil)
        print(nama, hasil)


if __name__ == '__main__':
    main()
