# Temuan 003: IRIS web tanpa tes, linter, dan formatter

- Sumber: `~/workspace/validation/iris.md` bagian 4.3
- Tanggal validasi: 29 Nov 2026
- Pakem saat temuan: v1.2.0
- Repo yang dinilai: `Urdemonlord/irisproject`, clone `~/workspace/iris-work/irisproject`, main `6e903c7d` (v0.5.0)
- Aturan terkait: Pakem seksi 1 XP dan seksi 5 DoD
- Catatan istilah: istilah kanonik di file ini adalah "temuan". Nama direktori penyimpanan (`incidents/`) adalah nama lama dan bukan istilah yang dipakai di isi file ini.

## Masalah yang ditemukan

Web IRIS tidak punya tes, linter, dan formatter. `apps/web/package.json` hanya punya script `dev`, `build`, `postbuild`, `prebuild`, `pretypecheck`, `preview`, `typecheck`. Tidak ada script test, lint, atau format. `apps/web/src/main.ts` 3650 baris tanpa satu pun file test. Pakem seksi 1 menuntut component atau behavior test plus browser smoke test untuk perubahan UI, dan tidak ada bukti keduanya di repo. Validasi ini mencatatnya sebagai gap di suplemen seksi 5.

## Akar penyebab

Harness test untuk UI belum pernah dimulai. Aturannya jelas, yang sulit adalah memulai harness test untuk file UI monolitik 3650 baris, itu pekerjaan nyata, bukan satu baris.

## Proyek dan lingkungan yang terdampak

- Proyek: IRIS (self-hosted email), repo `Urdemonlord/irisproject`, main `6e903c7d`
- Lingkungan: seluruh UI web (login, compose, organize, alias), `apps/web/src/main.ts` 3650 baris
- Check otomatis Pakem untuk bagian Rust tetap hijau (327 tes lolos, clippy dan typecheck bersih, fmt bersih, build bersih), jadi temuan ini khusus sisi web

## Solusi yang dicoba

Belum ada yang dicoba, validasi hanya observasi. Rekomendasi laporan validasi adalah menambahkan satu script test web dulu (atau mencatat resmi mengapa tidak ada) sebelum validasi berikutnya. Rekomendasi itu belum dieksekusi saat file ini ditulis.

## Bukti pengujian

- `apps/web/package.json` hanya punya script `dev`, `build`, `postbuild`, `prebuild`, `pretypecheck`, `preview`, `typecheck`, tanpa script test, lint, atau format
- `apps/web/src/main.ts` 3650 baris tanpa satu pun file test
- Tidak ada bukti component test, behavior test, atau browser smoke test untuk perubahan UI di repo

## Efek samping

Tidak ada efek samping yang teramati, karena tidak ada perubahan yang diterapkan. Risiko yang dicatat laporan validasi: perubahan UI berjalan tanpa jaring pengaman test, jadi regresi UI hanya ketahuan lewat pemakaian manual.

## Versi aturan yang berubah

Tidak ada, aturan saat temuan adalah Pakem v1.2.0, belum ada adaptasi.

## Cara rollback

Tidak berlaku, belum ada perubahan yang diterapkan.
