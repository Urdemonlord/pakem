# Temuan 006: GenCV tanpa formatter

- Sumber: `~/workspace/validation/gencv.md` bagian 3.2
- Tanggal validasi: 29 Nov 2026, sekitar 18:50-19:15 WIB
- Pakem saat temuan: v1.2.0
- Repo yang dinilai: `Urdemonlord/GenCV`, clone `~/workspace/gencv-sandbox`, branch `main`, commit `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Aturan terkait: Pakem seksi 1 Continuous integration
- Catatan istilah: istilah kanonik di file ini adalah "temuan". Nama direktori penyimpanan (`incidents/`) adalah nama lama dan bukan istilah yang dipakai di isi file ini.

## Masalah yang ditemukan

GenCV tidak punya formatter. Tidak ada konfigurasi Prettier (`.prettierrc` atau sejenis) di repo, dan tidak ada script format di `package.json` root maupun `apps/web/package.json`. `.github/workflows/ci.yml` menjalankan lint, type-check, test, build, dan test:e2e, tanpa langkah format. Slot format pakem-check tidak pernah bisa jalan di proyek ini, dan `pakem.yaml` GenCV tidak mendeklarasikan check format, sesuai aturan adapter ("when the project has one"). Ini pelanggaran struktural yang murah diperbaiki.

## Akar penyebab

Formatter tidak pernah ditambahkan ke proyek. Apakah format kode dijaga oleh aturan lain (mis. ESLint saja) tidak diketahui, yang pasti tidak ada gate format yang bisa gagal.

## Proyek dan lingkungan yang terdampak

- Proyek: GenCV, repo `Urdemonlord/GenCV`, main `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Lingkungan: semua PR, karena setiap PR lewat CI tanpa langkah format, dan seluruh kode `apps/web`
- Check lain tetap hijau di validasi: test 211 passed 21 skipped, ESLint `--max-warnings 0` exit 0, `tsc --noEmit` exit 0, `next build` 32 halaman statis exit 0

## Solusi yang dicoba

Belum ada yang dicoba, validasi hanya observasi. Tidak ada konfigurasi formatter yang ditambahkan saat validasi.

## Bukti pengujian

- Tidak ada konfigurasi Prettier (`.prettierrc` atau sejenis) di repo
- Tidak ada script format di `package.json` root maupun `apps/web/package.json`
- `.github/workflows/ci.yml` menjalankan lint, type-check, test, build, dan test:e2e, tanpa langkah format
- `pakem.yaml` GenCV tidak mendeklarasikan check format
- Verdict klaim di laporan validasi: PARTIAL

## Efek samping

Tidak ada efek samping yang teramati, karena tidak ada perubahan yang diterapkan. Efek yang dicatat laporan validasi: format check yang hilang membuat slot format pakem-check tidak pernah jalan, jadi konsistensi format tidak punya gate yang bisa gagal.

## Versi aturan yang berubah

Tidak ada, aturan saat temuan adalah Pakem v1.2.0, belum ada adaptasi.

## Cara rollback

Tidak berlaku, belum ada perubahan yang diterapkan.
