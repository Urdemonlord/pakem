# ADR 0002: v1.3 tidak mengubah aturan, proposal adaptasi hanya draf

## Status

Accepted. Diputuskan Arya pada 30 November 2026 lewat sesi grill Pakem v1.3.

## Konteks

Pakem menganut adaptation without mutation: belajar dari kegagalan tanpa mengubah fondasi atas dasar satu kejadian (CODING-RULES.md bagian 9).

## Keputusan

v1.3 hanya mengumpulkan temuan dan menulis proposal adaptasi sebagai draf. Tidak ada perubahan pada `CODING-RULES.md`, adapter, template, atau checker di v1.3. Penerapan menunggu v1.4, setelah validasi dan persetujuan Arya.

## Alternatif yang ditolak

- Terapkan adaptasi kecil langsung di v1.3: ditolak karena menghapus pemisah v1.3 dan v1.4 dan melanggar prinsip satu kejadian tidak cukup jadi aturan.
- Tunda penulisan proposal sampai v1.4: ditolak karena pola yang sudah terbukti berulang akan menunggu tanpa jejak tertulis.

## Konsekuensi

v1.3 tidak memperbaiki satu pun pelanggaran yang ditemukannya secara langsung. Nilai v1.3 adalah jejak bukti, bukan perbaikan.

## Catatan uji tiga syarat

Keputusan ini lolos tiga syarat. Syarat 1, sulit dibalik: ya, aturan yang diubah atas dasar satu temuan mahal untuk dibatalkan setelah proyek mengikutinya. Syarat 2, mengejutkan tanpa konteks: ya, pembaca akan bertanya kenapa proposal yang sudah ditulis tidak langsung diterapkan. Syarat 3, hasil trade-off nyata: ya, kecepatan melawan kehati-hatian Mahoraga.
