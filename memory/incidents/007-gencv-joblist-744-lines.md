# Temuan 007: GenCV JobList sekitar 744 baris dalam satu fungsi

- Sumber: `~/workspace/validation/gencv.md` bagian 3.3
- Tanggal validasi: 29 Nov 2026, sekitar 18:50-19:15 WIB
- Pakem saat temuan: v1.2.0
- Repo yang dinilai: `Urdemonlord/GenCV`, clone `~/workspace/gencv-sandbox`, branch `main`, commit `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Aturan terkait: Pakem seksi 3 Clean Code
- Catatan istilah: istilah kanonik di file ini adalah "temuan". Nama direktori penyimpanan (`incidents/`) adalah nama lama dan bukan istilah yang dipakai di isi file ini.

## Masalah yang ditemukan

Komponen `JobList` sekitar 744 baris dalam satu fungsi. File `apps/web/app/lowongan/job-list.tsx` punya 917 baris. Satu-satunya fungsi komponen, `export function JobList({`, mulai di baris 173 dan berjalan sampai akhir file (baris 917). Pakem seksi 3 menuntut fungsi kecil, satu tugas, satu level abstraksi, dan fungsi yang lebih panjang dari satu layar adalah sinyal untuk dipecah.

## Akar penyebab

Satu komponen menampung seluruh logika daftar lowongan dalam satu fungsi tanpa dibelah. Penyebab pastinya tidak ditelusuri lebih jauh oleh validasi, yang menilai hanya bentuk kodenya terhadap aturan seksi 3.

## Proyek dan lingkungan yang terdampak

- Proyek: GenCV, repo `Urdemonlord/GenCV`, main `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Lingkungan: halaman lowongan, `apps/web/app/lowongan/job-list.tsx`
- File terbesar kedua yang relevan adalah `apps/web/app/career-intelligence/career-intelligence.tsx` (393 baris) dan `apps/web/lib/sync/client.ts` (335 baris). `JobList` jauh di atas keduanya.

## Solusi yang dicoba

Belum ada yang dicoba, validasi hanya observasi. Tidak ada pembelahan fungsi yang dilakukan saat validasi.

## Bukti pengujian

- `apps/web/app/lowongan/job-list.tsx` 917 baris total
- `export function JobList({` mulai di baris 173 dan berjalan sampai akhir file (baris 917), jadi sekitar 744 baris dalam satu fungsi
- Pembanding: `apps/web/app/career-intelligence/career-intelligence.tsx` 393 baris, `apps/web/lib/sync/client.ts` 335 baris
- Verdict klaim di laporan validasi: FAILED

## Efek samping

Tidak ada efek samping yang teramati, karena tidak ada perubahan yang diterapkan. Apakah panjang ini pernah menyebabkan bug tidak diketahui, yang dinilai hanya bentuk kodenya terhadap aturan seksi 3 (status UNVERIFIED di laporan validasi).

## Versi aturan yang berubah

Tidak ada, aturan saat temuan adalah Pakem v1.2.0, belum ada adaptasi.

## Cara rollback

Tidak berlaku, belum ada perubahan yang diterapkan.
