# Temuan 004: IRIS fungsi panjang

- Sumber: `~/workspace/validation/iris.md` bagian 4.4
- Tanggal validasi: 29 Nov 2026
- Pakem saat temuan: v1.2.0
- Repo yang dinilai: `Urdemonlord/irisproject`, clone `~/workspace/iris-work/irisproject`, main `6e903c7d` (v0.5.0)
- Aturan terkait: Pakem seksi 3 Clean Code
- Catatan istilah: istilah kanonik di file ini adalah "temuan". Nama direktori penyimpanan (`incidents/`) adalah nama lama dan bukan istilah yang dipakai di isi file ini.

## Masalah yang ditemukan

Sejumlah fungsi jauh lebih panjang dari satu layar. Pakem seksi 1 menyebut fungsi lebih panjang dari satu layar sebagai sinyal untuk membelah, bukan larangan keras. Temuan ini dinilai sebagai pelanggaran ringan sampai sedang, paling tajam di `set_catch_all` dan `create_alias` yang mencampur validasi, tulis server, dan rekonsiliasi mirror dalam satu fungsi. `apps/api/src/main.rs` sendiri 4380 baris dengan 88 fungsi async, dan `apps/web/src/main.ts` 3650 baris.

## Akar penyebab

Fungsi tumbuh dengan mencampur beberapa tugas dalam satu badan fungsi, mis. validasi, tulis server, dan rekonsiliasi mirror di `set_catch_all` dan `create_alias`, tanpa dibelah saat bertambah. Penyebab pastinya per fungsi tidak ditelusuri lebih jauh oleh validasi, yang menilai hanya bentuk kodenya terhadap aturan seksi 3.

## Proyek dan lingkungan yang terdampak

- Proyek: IRIS (self-hosted email), repo `Urdemonlord/irisproject`, main `6e903c7d`
- Lingkungan: kode non-test di `apps/api/src` dan `crates/mail/src`, plus `apps/web/src/main.ts`. Test helper seperti `fake_jmap` dan `fake_mgmt` dikeluarkan dari hitungan.

## Solusi yang dicoba

Belum ada yang dicoba, validasi hanya observasi. Tidak ada rekomendasi perbaikan spesifik untuk temuan ini di laporan validasi selain penilaian umum bahwa fungsi-fungsi ini sinyal untuk dibelah.

## Bukti pengujian

- `apps/api/src/main.rs:718`, `login`, 194 baris
- `apps/api/src/main.rs:189`, `main`, 315 baris (wiring startup, sebagian besar deklaratif)
- `apps/api/src/aliases.rs:689`, `set_catch_all`, 232 baris
- `apps/api/src/aliases.rs:243`, `create_alias`, 166 baris
- `apps/api/src/aliases.rs:409`, `delete_alias`, 124 baris
- `crates/mail/src/lib.rs:990`, `put_filter_script`, 112 baris
- `crates/mail/src/lib.rs:103`, `new_mail_count`, 107 baris
- `crates/mail/src/lib.rs:1655`, `detail_from_email`, 104 baris
- `apps/api/src/main.rs` 4380 baris dengan 88 fungsi async, `apps/web/src/main.ts` 3650 baris

## Efek samping

Tidak ada efek samping yang teramati, karena tidak ada perubahan yang diterapkan. Tidak ada bukti bahwa panjang fungsi ini pernah menyebabkan bug, yang dinilai hanya bentuk kodenya.

## Versi aturan yang berubah

Tidak ada, aturan saat temuan adalah Pakem v1.2.0, belum ada adaptasi.

## Cara rollback

Tidak berlaku, belum ada perubahan yang diterapkan.
