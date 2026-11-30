# Temuan 002: IRIS 10 literal password di kode test

- Sumber: `~/workspace/validation/iris.md` bagian 4.2
- Tanggal validasi: 29 Nov 2026
- Pakem saat temuan: v1.2.0
- Repo yang dinilai: `Urdemonlord/irisproject`, clone `~/workspace/iris-work/irisproject`, main `6e903c7d` (v0.5.0)
- Aturan terkait: Pakem seksi 10 Security
- Catatan istilah: istilah kanonik di file ini adalah "temuan". Nama direktori penyimpanan (`incidents/`) adalah nama lama dan bukan istilah yang dipakai di isi file ini.

## Masalah yang ditemukan

Ada 10 literal password di kode test, tersebar di 4 file, semua di dalam modul test. Pakem seksi 10 melarang literal secret di kode test, bahkan yang palsu, dan memerintahkan merakit string dari bagian-bagian. Tim IRIS sudah tahu sebagian, `linked_mailboxes.rs:649` berkomentar bahwa GitGuardian menandai literal `password: "..."` dan di tempat lain string sudah dirakit, tapi 10 literal di bawah ini masih tersisa. GitGuardian CI dilaporkan lolos di PR #53 walau literal ini ada, jadi scanner evidently mentolerir nilai-nilai ini, tapi aturan Pakem tetap dilanggar apa adanya.

## Akar penyebab

Literal ditulis langsung saat menulis test, dan pola rakit-string yang sudah dipakai sebagian di `linked_mailboxes.rs` belum diterapkan merata ke semua file test. Ini pelanggaran mekanis, bukan desain.

## Proyek dan lingkungan yang terdampak

- Proyek: IRIS (self-hosted email), repo `Urdemonlord/irisproject`, main `6e903c7d`
- Lingkungan: kode test di `apps/api/src`, 4 file
- Tidak ada secret ter-commit di luar test, `git ls-files` hanya menemukan `.env.example` (placeholder) dan file `packaging/*/versions*.env` (pin versi, bukan kredensial)

## Solusi yang dicoba

Belum ada yang dicoba, validasi hanya observasi. Perbaikan yang direkomendasikan laporan validasi adalah merakit 10 literal password dari bagian-bagian dengan pola yang sudah dipakai sebagian di `linked_mailboxes.rs`. Perbaikan itu belum dilakukan saat file ini ditulis.

## Bukti pengujian

- `apps/api/src/aliases.rs:1309`, `stalwart_admin_password: "admin-pass"`
- `apps/api/src/audit.rs:585`, `password: "alice-pass"`
- `apps/api/src/audit.rs:623`, `password: "wrong-pass"`
- `apps/api/src/linked_mailboxes.rs:771,784,813,910,923`, lima kali `"whatever"` dan sekali `"pass"`
- `apps/api/src/main.rs:4232`, `password: "secret"`
- Total 10 kemunculan di 4 file, semua di dalam modul test
- Verdict klaim terkait di laporan validasi: VERIFIED untuk klaim tidak ada secret ter-commit, temuan ini sendiri dicatat sebagai pelanggaran seksi 10

## Efek samping

Tidak ada efek samping yang teramati, karena tidak ada perubahan yang diterapkan. Efek samping yang sudah diketahui dari riwayat proyek: GitGuardian menandai literal `password: "..."` bahkan di kode test (lihat `linked_mailboxes.rs:649`), jadi literal yang tersisa berisiko memicu peringatan scanner yang sama.

## Versi aturan yang berubah

Tidak ada, aturan saat temuan adalah Pakem v1.2.0, belum ada adaptasi.

## Cara rollback

Tidak berlaku, belum ada perubahan yang diterapkan.
