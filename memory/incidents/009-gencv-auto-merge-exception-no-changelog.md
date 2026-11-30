# Temuan 009: GenCV pengecualian auto-merge tanpa CHANGELOG proyek

- Sumber: `~/workspace/validation/gencv.md` bagian 3.5
- Tanggal validasi: 29 Nov 2026, sekitar 18:50-19:15 WIB
- Pakem saat temuan: v1.2.0
- Repo yang dinilai: `Urdemonlord/GenCV`, clone `~/workspace/gencv-sandbox`, branch `main`, commit `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Aturan terkait: Pakem seksi 7 Enforcement
- Catatan istilah: istilah kanonik di file ini adalah "temuan". Nama direktori penyimpanan (`incidents/`) adalah nama lama dan bukan istilah yang dipakai di isi file ini.

## Masalah yang ditemukan

Pengecualian auto-merge GenCV tidak tercatat di CHANGELOG proyek. Pakem seksi 7 mewajibkan pengecualian yang disetujui tercatat di dua tempat, project supplement seksi 6 dan CHANGELOG proyek. Pengecualian "PR hijau boleh squash merge tanpa tanya" (disetujui Arya 2 Nov 2026, tanpa batas, GenCV saja) tercatat di `CODING-RULES.md` seksi 7 dan di `PROJECT-SUPPLEMENT.md` GenCV seksi 6 yang ditulis dalam validasi ini. Tapi tidak ada file CHANGELOG di repo (`CHANGELOG*` tidak ada di root maupun `apps/web`, dicek 29 Nov 2026), jadi tempat pencatatan kedua yang diwajibkan seksi 7 tidak ada.

## Akar penyebab

Repo GenCV tidak punya file CHANGELOG sama sekali, jadi tidak ada tempat untuk memenuhi separuh kedua kewajiban pencatatan seksi 7. Pengecualiannya sendiri sudah dicatat di dua tempat lain (`CODING-RULES.md` seksi 7 dan `PROJECT-SUPPLEMENT.md` GenCV seksi 6), yang dicatat pertama bukan bagian dari kewajiban seksi 7 itu sendiri.

## Proyek dan lingkungan yang terdampak

- Proyek: GenCV, repo `Urdemonlord/GenCV`, main `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Lingkungan: proses pencatatan pengecualian proyek, berlaku untuk pengecualian auto-merge GenCV saja (disetujui Arya 2 Nov 2026, tanpa batas, GenCV saja)
- Pola yang sama juga dicatat di validasi IRIS (IRIS juga tidak punya CHANGELOG.md, versi produk hidup di `packaging/VERSION`), tapi temuan ini khusus GenCV

## Solusi yang dicoba

Belum ada yang dicoba, validasi hanya observasi. Tidak ada file CHANGELOG yang dibuat saat validasi.

## Bukti pengujian

- Pengecualian tercatat di `CODING-RULES.md` seksi 7 dan di `PROJECT-SUPPLEMENT.md` GenCV seksi 6
- Tidak ada file CHANGELOG di repo (`CHANGELOG*` tidak ada di root maupun `apps/web`, dicek 29 Nov 2026)
- Verdict klaim di laporan validasi: PARTIAL

## Efek samping

Tidak ada efek samping yang teramati, karena tidak ada perubahan yang diterapkan. Apakah Arya pernah menyetujui pengecualian lain yang belum tercatat di manapun tidak diketahui, tidak ada jejaknya di repo (status UNVERIFIED di laporan validasi).

## Versi aturan yang berubah

Tidak ada, aturan saat temuan adalah Pakem v1.2.0, belum ada adaptasi.

## Cara rollback

Tidak berlaku, belum ada perubahan yang diterapkan.
