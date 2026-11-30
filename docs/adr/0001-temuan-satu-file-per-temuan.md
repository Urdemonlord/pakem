# ADR 0001: Catatan temuan sebagai satu file markdown per temuan

## Status

Accepted. Diputuskan Arya pada 30 November 2026 lewat sesi grill Pakem v1.3.

## Konteks

Validasi Pakem menemukan pelanggaran berulang tanpa tempat pencatatan yang tetap, sehingga pola yang sama harus ditemukan ulang di tiap proyek.

## Keputusan

Setiap temuan dicatat sebagai satu file markdown di `memory/incidents/` repo Pakem, dengan field masalah, akar penyebab, proyek dan lingkungan terdampak, bukti, dan versi aturan yang berlaku saat temuan ditemukan.

## Alternatif yang ditolak

- Lanjutkan file `validation/iris.md` dan `validation/gencv.md`: ditolak karena temuan tercampur dengan laporan validasi dan sulit dicari per pola.
- Issue tracker GitHub repo Pakem: ditolak karena temuan hidup di luar repo aturan dan tercerai dari versi aturan yang diusulkan diubah.

## Konsekuensi

Format catatan harus ditetapkan sebelum temuan pertama ditulis, kalau tidak file-file awal harus dimigrasi.

## Catatan uji tiga syarat

Keputusan ini lolos uji tiga syarat dengan nilai sedang pada syarat 1 dan 2, sesuai penilaian jujur di draf. Syarat 1, sulit dibalik: sedang, migrasi format setelah puluhan temuan tercatat akan mahal, tapi bukan mustahil. Syarat 2, mengejutkan tanpa konteks: sedang, pembaca masa depan akan bertanya kenapa temuan tidak dicatat di issue tracker. Syarat 3, hasil trade-off nyata: ya, ada tiga alternatif sungguhan, satu file per temuan, lanjut di file validasi, atau issue tracker GitHub. Nilai sedang pada syarat 1 dan 2 dicatat di sini secara terbuka dan tidak disembunyikan.
