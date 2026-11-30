# Temuan 001: IRIS tanpa aggregate root dan single apply path

- Sumber: `~/workspace/validation/iris.md` bagian 4.1, dan klaim kedua di bagian 3
- Tanggal validasi: 29 Nov 2026
- Pakem saat temuan: v1.2.0
- Repo yang dinilai: `Urdemonlord/irisproject`, clone `~/workspace/iris-work/irisproject`, main `6e903c7d` (v0.5.0)
- Aturan terkait: Pakem seksi 2 DDD
- Catatan istilah: istilah kanonik di file ini adalah "temuan". Nama direktori penyimpanan (`incidents/`) adalah nama lama dan bukan istilah yang dipakai di isi file ini.

## Masalah yang ditemukan

IRIS tidak punya aggregate root dan tidak punya single apply path. Semua jalur tulis di 20 file `apps/api/src` memanggil `sqlx` langsung dari handler. State persisten adalah SQLite dengan 16 migrasi (`migrations/001` sampai `016_aliases_restrict.sql`), tanpa satu pun penjaga invariant terpusat. Tidak ada fungsi `apply` atau pola snapshot, mutate, save, restore di repo manapun. Temuan ini bersifat pervasive, seluruh permukaan tulis terdampak.

## Akar penyebab

Codebase IRIS lahir sebelum Pakem, jadi struktur DDD dengan aggregate root tidak pernah dirancang sejak awal. Aturannya jelas, yang sulit adalah biayanya, karena ini retrofit struktural, bukan perbaikan drive-by, dan butuh keputusan desain Arya. Apakah ada rencana desain sebelumnya untuk mengenalkan apply path tidak diketahui, karena tidak ada jejaknya di repo.

## Proyek dan lingkungan yang terdampak

- Proyek: IRIS (self-hosted email), repo `Urdemonlord/irisproject`, main `6e903c7d`
- Lingkungan: seluruh permukaan tulis API, 20 file di `apps/api/src`, SQLite dengan 16 migrasi
- Transaksi hanya ad hoc di 3 tempat, jadi sebagian besar tulis tidak berada dalam satu jalur yang dijaga

## Solusi yang dicoba

Belum ada yang dicoba, validasi hanya observasi. Validasi ini mencatat temuan sebagai gap di suplemen seksi 3 dan merekomendasikan Arya memutuskan apakah retrofit satu apply path masuk scope Pakem v2.0 atau dicatat sebagai pengecualian berjangka. Keputusan itu belum dibuat saat file ini ditulis.

## Bukti pengujian

- `crates/database/src/lib.rs:6-33`, `init_pool` hanya membuat pool dan menjalankan `sqlx::migrate!`, tidak ada tipe repository
- Handler di `apps/api/src` memanggil `sqlx::query` langsung, transaksi hanya ad hoc di 3 tempat (`integration_apps.rs:286`, `linked_mailboxes.rs:103,299`, `main.rs:922`)
- Tidak ada fungsi `apply` atau pola snapshot, mutate, save, restore di repo manapun
- 16 migrasi SQLite, `migrations/001` sampai `016_aliases_restrict.sql`
- Verdict klaim di laporan validasi: VERIFIED

## Efek samping

Tidak ada efek samping yang teramati, karena tidak ada perubahan yang diterapkan. Risiko yang dicatat laporan validasi: tanpa penjaga invariant terpusat, invariant domain hanya dijaga oleh disiplin tiap handler, jadi pelanggaran invariant bisa masuk lewat jalur tulis mana pun.

## Versi aturan yang berubah

Tidak ada, aturan saat temuan adalah Pakem v1.2.0, belum ada adaptasi.

## Cara rollback

Tidak berlaku, belum ada perubahan yang diterapkan.
