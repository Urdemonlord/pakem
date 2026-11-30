# Temuan 005: GenCV saveDocument non-atomik

- Sumber: `~/workspace/validation/gencv.md` bagian 3.1
- Tanggal validasi: 29 Nov 2026, sekitar 18:50-19:15 WIB
- Pakem saat temuan: v1.2.0
- Repo yang dinilai: `Urdemonlord/GenCV`, clone `~/workspace/gencv-sandbox`, branch `main`, commit `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Aturan terkait: Pakem seksi 2 DDD
- Catatan istilah: istilah kanonik di file ini adalah "temuan". Nama direktori penyimpanan (`incidents/`) adalah nama lama dan bukan istilah yang dipakai di isi file ini.

## Masalah yang ditemukan

`saveDocument` menulis dokumen lalu menulis index dalam dua langkah terpisah, tanpa snapshot dan tanpa pemulihan kalau langkah kedua gagal. `deleteDocument` punya pola yang sama, hapus dokumen lalu tulis ulang index. Tidak ada tipe aggregate root atau repository di `apps/web/lib/cv/`. Penyimpanan lokal adalah fungsi bebas `saveDocument`, `loadDocument`, `listDocuments`. Ini pelanggaran terpenting di validasi GenCV karena seksi 2 bersifat Conditional dan kondisinya terpenuhi (GenCV punya domain dan persistent state), dan karena Ponytail secara eksplisit melarang memotong atomicity repository.

## Akar penyebab

Penyimpanan lokal ditulis sebagai fungsi bebas dua langkah tanpa satu apply path yang atomik. Pola yang benar sudah dikenal di sisi server, `apps/web/lib/billing/server.ts:9-11` memakai conditional UPDATE di dalam transaksi supaya webhook yang datang dua kali hanya mengkredit satu kali, tapi pola itu tidak diterapkan ke penyimpanan lokal.

## Proyek dan lingkungan yang terdampak

- Proyek: GenCV, repo `Urdemonlord/GenCV`, main `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Lingkungan: penyimpanan lokal CV di browser (localStorage), `apps/web/lib/cv/`
- Frekuensi: setiap simpan, duplikat, dan hapus CV lokal lewat jalur ini

## Solusi yang dicoba

Belum ada yang dicoba, validasi hanya observasi. Tidak ada perbaikan yang diterapkan saat validasi, dan tidak ada rekomendasi perbaikan spesifik yang sudah dieksekusi saat file ini ditulis.

## Bukti pengujian

- `apps/web/lib/cv/storage.ts:96-101`, `saveDocument` menulis dokumen lalu menulis index dalam dua langkah terpisah, tanpa snapshot dan tanpa pemulihan kalau langkah kedua gagal: `storage.setItem(docKey(id), JSON.stringify(cv));` lalu `writeIndex(storage, [summarize(id, cv, updatedAt), ...index]);`
- `apps/web/lib/cv/storage.ts:117-120`, `deleteDocument` hapus dokumen lalu tulis ulang index, pola yang sama
- Tidak ada tipe aggregate root atau repository di `apps/web/lib/cv/`
- Pembanding sisi server: `apps/web/lib/billing/server.ts:9-11`, conditional UPDATE di dalam transaksi
- Verdict klaim di laporan validasi: FAILED

## Efek samping

Tidak ada efek samping yang teramati, karena tidak ada perubahan yang diterapkan. Apakah corrupt index atau localStorage yang penuh pernah merusak dokumen user di produksi tidak diketahui, tidak ada bukti kejadian, hanya bentuk kodenya yang tidak tahan terhadap kegagalan di tengah jalan (status UNVERIFIED di laporan validasi).

## Versi aturan yang berubah

Tidak ada, aturan saat temuan adalah Pakem v1.2.0, belum ada adaptasi.

## Cara rollback

Tidak berlaku, belum ada perubahan yang diterapkan.
