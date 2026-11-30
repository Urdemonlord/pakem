# Glosarium Pakem v1.3

Glosarium ini kanonik untuk Pakem v1.3. English adalah source of truth Pakem, tapi glosarium ini ditulis dalam Bahasa Indonesia mengikuti laporan grill.

Pertanyaan terbuka: apakah glosarium berbahasa Indonesia bertentangan dengan kebijakan bahasa Pakem yang menetapkan English sebagai source of truth? Kalau ya, apakah perlu dibuat versi English yang mengikat, atau apakah glosarium ini tetap berlaku sebagai rujukan kanonik dalam Bahasa Indonesia? Pertanyaan ini belum diputuskan di sini, dan penulisan dalam Bahasa Indonesia di file ini bukan keputusan kebijakan bahasa.

Sumber: draf di `skill-proof/grilling.md` bagian 8, restatement di bagian 3, dan `CODING-RULES.md` bagian 9 (Mahoraga). Istilah kanonik mengikuti keputusan Arya 30 Nov 2026.

## Temuan

Satu pelanggaran atau kegagalan nyata terhadap aturan Pakem, dicatat dengan akar penyebab dan bukti, bukan sekadar gejala.

Avoid: insiden, pelanggaran sebagai sinonim longgar.

## Proposal adaptasi

Draf perubahan terhadap aturan, adapter, template, atau checker Pakem, yang ditulis dari pola temuan berulang dan belum diterapkan sampai lolos validasi.

Avoid: perubahan aturan yang sudah diterapkan. Proposal adaptasi masih draf, bukan aturan.

## Ambang kepercayaan

Jumlah minimum temuan dengan akar penyebab yang sama sebelum satu proposal adaptasi boleh ditulis. Satu temuan tidak cukup untuk membuat aturan universal.

Avoid: satu temuan sebagai cukup bukti. Satu temuan tidak cukup untuk aturan universal.

## Kasus regresi

Temuan lama yang dipakai ulang untuk membuktikan sebuah adaptasi tidak mengembalikan pelanggaran yang sudah diperbaiki.

Avoid: temuan baru yang belum pernah dicatat. Kasus regresi memakai temuan lama yang sudah tercatat.

## Observer

Bagian dari sistem adaptif yang mengumpulkan temuan dari PR, CI, dan review, tanpa memutuskan perubahan apa pun.

Avoid: validator, pengambil keputusan perubahan. Observer hanya mengumpulkan, tidak memutuskan perubahan.

## Validator

Bagian dari sistem adaptif yang membuktikan sebuah proposal adaptasi tidak menimbulkan regresi, memakai aturan yang sudah stabil, bukan aturan yang baru diubah.

Avoid: observer, engine adaptasi. Validator membuktikan, bukan mengumpulkan temuan dan bukan mengubah aturan.

## Aturan inti

Fondasi Pakem yang tidak boleh diubah adaptasi otomatis: Ponytail, TDD, Security, DDD, dan Honest Verification.

Avoid: aturan yang boleh diubah adaptasi otomatis. Aturan inti tidak boleh diubah adaptasi otomatis.
