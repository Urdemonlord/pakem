# Temuan 008: GenCV non-null assertion pada environment variable di kode produksi

- Sumber: `~/workspace/validation/gencv.md` bagian 3.4
- Tanggal validasi: 29 Nov 2026, sekitar 18:50-19:15 WIB
- Pakem saat temuan: v1.2.0
- Repo yang dinilai: `Urdemonlord/GenCV`, clone `~/workspace/gencv-sandbox`, branch `main`, commit `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Aturan terkait: Pakem seksi 3 Clean Code
- Catatan istilah: istilah kanonik di file ini adalah "temuan". Nama direktori penyimpanan (`incidents/`) adalah nama lama dan bukan istilah yang dipakai di isi file ini.

## Masalah yang ditemukan

Kode produksi memakai non-null assertion pada environment variable. Kalau variabelnya tidak diset, ini crash dengan TypeError yang samar, bukan error yang menjelaskan variabel mana yang hilang. Pakem seksi 3 melarang `unwrap()` atau padanannya pada input, dan menuntut error yang jujur serta bisa dibedakan.

## Akar penyebab

Konstruktor `MeowPay` dipanggil dengan `process.env.MEOWPAY_HOST!` dan `process.env.MEOWPAY_KEY!` tanpa pemeriksaan eksplisit bahwa variabelnya ada. Masalahnya sempit dan terlokalisasi, bukan pola yang tersebar.

## Proyek dan lingkungan yang terdampak

- Proyek: GenCV, repo `Urdemonlord/GenCV`, main `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Lingkungan: kode produksi billing, `apps/web/lib/billing/server.ts:20`, jalur yang hanya jalan saat billing aktif. README menyatakan variabel `MEOWPAY_*` opsional.
- Total 43 kemunculan `!` non-null assertion di `apps/web` (dihitung dengan ripgrep). 41 di antaranya ada di file `.test.ts` (pola `expect(x!.field)` yang umum di tes), dan 2 sisanya adalah dua situs di baris `server.ts:20` ini.

## Solusi yang dicoba

Belum ada yang dicoba, validasi hanya observasi. Tidak ada guard env yang ditambahkan saat validasi.

## Bukti pengujian

- `apps/web/lib/billing/server.ts:20`: `new MeowPay({ host: process.env.MEOWPAY_HOST!.trim(), apiKey: process.env.MEOWPAY_KEY!.trim() })`
- Total 43 kemunculan `!` di `apps/web`, 41 di file `.test.ts`, 2 di `server.ts:20`
- Verdict klaim di laporan validasi: PARTIAL

## Efek samping

Tidak ada efek samping yang teramati, karena tidak ada perubahan yang diterapkan. Apakah `panelFromEnv` pernah dipanggil tanpa env di produksi tidak diketahui (status UNVERIFIED di laporan validasi).

## Versi aturan yang berubah

Tidak ada, aturan saat temuan adalah Pakem v1.2.0, belum ada adaptasi.

## Cara rollback

Tidak berlaku, belum ada perubahan yang diterapkan.
