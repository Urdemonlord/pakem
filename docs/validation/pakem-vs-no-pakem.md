> Note: this report was written in the author's workspace during the experiment (2-3 Dec 2026) and is published here verbatim, numbers and conclusions unchanged. Paths such as `~/workspace/...`, `build-tanpa-pakem/`, `build-dengan-pakem/`, `pakem-v210/`, and `acceptance-tests/` refer to the experiment directories in that workspace; those directories are not shipped in this repo.

# LAPORAN: Build Web Dengan Pakem vs Tanpa Pakem

Eksperimen: satu web yang sama (SPEC.md beku), dibangun dua kali oleh dua
worker terpisah yang tidak saling melihat. Koordinator menjalankan acceptance
test yang sama ke keduanya dan menulis laporan ini. Tanggal: 2-3 Des 2026.

## Yang dibaca koordinator

- `~/workspace/pakem-vs-nopakem/SPEC.md` (ditulis dan dibekukan koordinator
  sebelum build, tidak diubah).
- `~/workspace/CODING-RULES-mini.md` v1.2.0 dan `~/workspace/CODING-RULES.md`
  v2.0.0 (untuk brief worker B).
- `~/workspace/scripts/pakem-check.sh` (305 baris, checker lokal).
- Laporan kedua worker + file hasil keduanya (diverifikasi ulang oleh
  koordinator, bukan dipercaya begitu saja).

Batasan eksperimen (dicatat jujur): mini v2.1.0 dan pakem-check v2.1.0
(dengan launch-web) TIDAK tersedia di sandbox ini, jadi worker B memakai
mini v1.2.0 dan checker lokal. Satu build kecil, satu agent per sisi,
waktu wall-clock bukan ukuran terkontrol ketat (kecepatan agent
berbeda-beda). Biaya maintenance jangka panjang TIDAK terukur dari build
sekali jalan.

## Tabel perbandingan

| Ukuran | Tanpa Pakem (A) | Dengan Pakem (B) |
| --- | --- | --- |
| Waktu build (spawn sampai laporan selesai) | ~1 menit (23:55:08-23:55:53 WIB) | ~2 menit (23:56:13-~23:58 WIB) |
| Jumlah file | 2 | 12 |
| LOC kode | 182 | 363 |
| LOC tes | 0 | 424 |
| LOC lain (pakem.yaml, package.json) | 0 | 5 (+1 baris JSON) |
| Total LOC | 182 | 792 |
| Tes milik worker (jumlah, hasil) | 0 tes | 38 tes, 38 lolos, 0 gagal |
| Ronde perbaikan setelah tes pertama gagal | 0 | 0 (satu perbaikan hanya pada perintah test runner, bukan kode) |
| Acceptance test (14 cek, sama) | 14/14 lolos | 14/14 lolos |
| Bug ditemukan acceptance test | 0 | 0 |
| pakem-check (checker lokal) | exit 2 (tidak ada pakem.yaml); dengan pakem.yaml minimal di salinan /tmp: exit 0, 2 passed | exit 0, 3 passed (test, build, no-justification-comments) |
| Mutation proof | tidak ada | ada, diverifikasi ulang koordinator: injeksi `"<": "<"` di lib/escape.js membuat 3 tes RED, exit 1 |

## Temuan per build (konkret, file/baris)

### Tanpa Pakem: semua 14 cek acceptance lolos, tapi dua mode gagal tersembunyi

Acceptance test tidak menemukan bug. Uji tambahan koordinator di luar
14 cek beku (file data korup dan file data bukan array) menemukan:

1. File data korup (bukan JSON): server A tetap jalan, POST valid 303,
   dan file korup DITIMPA diam-diam dengan array baru berisi 1 submission.
   Data lama yang ada di file itu hilang tanpa peringatan.
   Akar: `build-tanpa-pakem/server.js:9-14`, `loadSubmissions()` menangkap
   SEMUA error (termasuk JSON.parse gagal) dan mengembalikan `[]`.
2. File data berisi JSON bukan array (`{"bukan":"array"}`): GET / tetap
   200, tapi POST valid pertama membuat SELURUH proses server mati.
   Log: `TypeError: list.push is not a function` di
   `build-tanpa-pakem/server.js:18`, uncaught, proses exit. Server tidak
   bisa dihubungi lagi sampai di-restart manual. Data file tetap utuh.
   Akar yang sama: tidak ada validasi bentuk hasil parse, tidak ada
   error handler di sekitar penyimpanan.

Dua temuan ini BUKAN bagian dari 14 cek acceptance, jadi tidak mengubah
skor 14/14. Mereka ditemukan karena koordinator menguji mode gagal yang
Pakem §2 atur (fail-fast, jangan reset diam-diam), dan dicatat di sini
sebagai uji tambahan, bukan sebagai cek acceptance.

### Dengan Pakem: 14/14 juga, plus perilaku gagal yang benar

1. File data korup: server B MENOLAK start, log jelas:
   `Cannot start: Data file is corrupt, refusing to start`, exit.
   Tidak ada data yang ditimpa. (`lib/store.js`, `load()` throw.)
2. File data bukan array: server B juga menolak start dengan alasan yang
   sama. Tidak ada crash saat request masuk, karena server tidak pernah
   jalan dalam keadaan rusak.
3. Tulis atomik (temp + fsync + rename, mode 0o600) dan add paralel
   diserialisasi lewat promise chain di `lib/store.js`.
4. 38 tes sendiri menutup batas: nama tepat 100 lolos, pesan tepat 10
   dan 2000 lolos, semua field buruk dilaporkan sekaligus, input
   non-string ditolak tanpa throw.

## Di mana Pakem membantu (terbukti)

- Mode gagal: B gagal dengan keras dan jelas saat data rusak; A diam-diam
  menghapus data (file korup) atau mati saat request masuk (file bukan
  array). Ini perbedaan perilaku nyata, direproduksi koordinator, bukan
  opini.
- Jaring pengaman regresi: 38 tes B, 3 di antaranya terbukti bisa RED
  saat bug disuntikkan (diverifikasi ulang koordinator). A punya 0 tes,
  jadi tidak ada yang menangkap regresi kalau kodemu berubah besok.
- Bukti yang bisa diperiksa: pakem-check exit 0 dan outputnya tersimpan
  di `build-dengan-pakem/pakem-check-output.txt`.

## Di mana Pakem menambah biaya (terukur)

- Waktu: ~2x lipat (sekitar 2 menit vs sekitar 1 menit). Angka ini
  kasar, satu sampel, jangan dibaca sebagai "Pakem selalu 2x lebih lambat".
- Kode: 4,3x total LOC (792 vs 182), 54 persennya tes (424 dari 792).
  Kode produk B sendiri 2x A (363 vs 182) karena pemisahan modul
  (validate, escape, store, pages) dan penanganan error eksplisit.
- Satu file tambahan yang wajib ada: `package.json` 1 baris (hanya agar
  `server.js` bisa ESM), dan `pakem.yaml` 5 baris.

## Yang TIDAK terbukti (jangan diklaim)

- Acceptance 14/14 SAMA di keduanya. Untuk spesifikasi sekecil ini,
  Pakem tidak mengubah hasil happy path sama sekali. Klaim "Pakem
  membuat build ini lolos tes" adalah salah: A lolos juga.
- Konkurensi 10 POST paralel lolos di keduanya. A memakai write
  sinkron di event loop single-thread, dan itu cukup untuk beban ini.
  Keunggulan B di konkurensi (serialisasi promise chain) tidak terukur
  bedanya pada beban 10 paralel. Jangan klaim Pakem memperbaiki
  konkurensi dari eksperimen ini.
- Biaya maintenance jangka panjang, keterbacaan oleh orang lain, dan
  kecepatan onboarding tidak terukur dari build sekali jalan.
- Checker sendiri tidak membedakan keduanya: dengan pakem.yaml minimal,
  A juga lolos 2/2 cek checker (build + no-justification-comments).
  Nilai checker di sini adalah memaksa adanya pakem.yaml dan tes yang
  dideklarasikan, bukan menemukan bug di A.

## Kesimpulan jujur

Untuk web kecil sekali jalan, Pakem menambah biaya sekitar 2x waktu dan
4x LOC, dan TIDAK mengubah hasil acceptance test. Yang dibeli dari biaya
itu: perilaku gagal yang benar (tidak ada data hilang diam-diam, tidak
ada server mati saat request masuk) dan 38 tes yang terbukti bisa
menangkap regresi. Itu nilai asuransi, bukan nilai kecepatan. Keputusan
apakah asuransi itu sepadan tergantung pada berapa lama kode itu hidup
dan siapa yang akan mengubahnya nanti, dan itu tidak terjawab oleh
eksperimen ini.

## Bukti verifikasi (koordinator, bukan klaim worker)

- `node --check` lolos di kedua `server.js`. LOC dihitung ulang
  koordinator dengan `wc -l`: A 182, B 792 (363 kode + 424 tes + 5 yaml).
- Tes B dijalankan ulang koordinator: 38 pass, 0 fail.
- pakem-check B dijalankan ulang koordinator: exit 0, 3 passed, 0 failed.
- pakem-check A: exit 2 (tidak ada pakem.yaml); salinan A di /tmp dengan
  pakem.yaml minimal: exit 0, 2 passed.
- Acceptance test dijalankan koordinator ke keduanya, hasil tersimpan:
  `acceptance-tests/hasil-tanpa-pakem.txt` (14/14) dan
  `acceptance-tests/hasil-dengan-pakem.txt` (14/14).
- Mutation proof B diverifikasi ulang koordinator di salinan /tmp
  (bukan di build beku): 3 tes RED, exit 1. Build beku tidak diubah.
- Uji tambahan file korup / bukan array dijalankan koordinator dengan
  curl, log tersimpan di atas. Build beku tidak diubah; semua uji
  memakai DATA_FILE di /tmp.

---

# Ronde v2.1.0 (3 Des 2026, build B2)

Ronde pertama punya satu kelemahan jujur: worker B memakai mini v1.2.0 dan
checker lokal 305 baris, karena v2.1.0 tidak tersedia di sandbox. Ronde ini
mengulang sisi "dengan Pakem" memakai Pakem v2.1.0 ASLI. Build tanpa Pakem
(A) TIDAK diulang, hanya dijalankan lagi sebagai kontrol, dan tetap 14/14.

## File v2.1.0 (bukti versi)

Salinan di `pakem-v210/`, catatan sha256 di `pakem-v210/SHA256.md`.
Sumber: checkout VPS `/home/meowlabs/pakem`, transfer base64 per chunk
maksimal 35000 byte, tiap chunk di-decode terpisah dan digabung sebagai
byte mentah, lalu sha256 dicocokkan dengan VPS. Kelima file cocok persis:

| File | sha256 |
| --- | --- |
| CODING-RULES-mini.md | 1dcc79ff53f36cc4237a5d72c6aa6b7b2a03c91e74f9845d0a540358dbde48a4 |
| CODING-RULES.md | ceb053154519dba662d28c469ffde2eba9a26d68c18638d1793fe5a3e9cea6c3 |
| scripts/pakem-check.sh | 55db95528b865f5c663ea7046a078691bb65974220a735d985c756b5dacbc42d |
| scripts/launch-check.py | 5420a61dccb827c1a59de68e358db6804733ed50608a2d3c28b2faf3d39edbc3 |
| templates/workflows/pakem-check.yml | dfd14a0ee50bd748a1d0869a5198407038b7c5ad95588ef572f00da1cb2b0cad |

Catatan versi (jujur): `git rev-parse HEAD` di checkout VPS adalah 9cd5514
di branch `fix/launch-check-word-boundary-gsc`, bukan bf7715d. Tapi
`bf7715d^{tree}` == `HEAD^{tree}` == 0884b293, dan `git diff bf7715d HEAD`
kosong. Isi working tree byte-identik dengan main hasil merge PR #3
(bf7715d), dan judul mini menyebut v2.1.0. File yang dipakai adalah konten
v2.1.0, bukan versi salah.

Diff mini v1.2.0 vs v2.1.0 (dihitung koordinator, 71 vs 86 baris, tepat 15
baris tambah, tidak ada baris lain yang berubah): hanya dua tambahan,
yaitu paragraf Launch DoD di section 5 dan section 10 Application
security A1-A10. Validasi env (P8) SUDAH ada di mini v1.2.0, jadi P8
bukan delta v2.1.0 di eksperimen ini.

## Tabel perbandingan (tiga build)

| Ukuran | Tanpa Pakem (A) | Dengan Pakem (B, mini v1.2.0 + checker lokal) | Dengan Pakem v2.1.0 (B2, asli) |
| --- | --- | --- | --- |
| Waktu build (spawn sampai laporan selesai) | ~1 menit | ~2 menit | ~4 menit (00:05-00:09 WIB) |
| Jumlah file build | 2 | 12 | 13 (+ REPORT-B2.md sebagai laporan, bukan file build) |
| LOC kode | 182 | 363 | 339 |
| LOC tes | 0 | 424 | 372 |
| LOC lain (pakem.yaml) | 0 | 5 | 5 |
| Total LOC | 182 | 792 | 716 |
| Tes milik worker (jumlah, hasil) | 0 tes | 38 tes, 38 lolos | 44 tes, 44 lolos |
| Ronde perbaikan setelah tes pertama gagal | 0 | 0 | 0 |
| Acceptance test (14 cek, sama) | 14/14 lolos | 14/14 lolos | 14/14 lolos |
| Bug ditemukan acceptance test | 0 | 0 | 0 |
| pakem-check | exit 2 (tidak ada pakem.yaml); dengan pakem.yaml minimal di salinan /tmp: exit 0, 2 passed | exit 0, 3 passed (checker lokal) | exit 0, 3 passed (checker ASLI v2.1.0: test, build, no-justification-comments; launch-web SKIP) |
| Mutation proof | tidak ada | ada, diverifikasi ulang koordinator | ada, diverifikasi ulang koordinator: injeksi escapeHtml tanpa escape di salinan /tmp, 3 tes RED (41 pass / 3 fail), restore 44/44 |
| File data korup | ditimpa diam-diam, data lama hilang | tolak start, pesan jelas, tidak ada data ditimpa | tolak start, exit 1, pesan `Gagal start: DATA_FILE ... corrupt: bukan JSON valid`, file korup tetap utuh |
| File data JSON bukan array | server mati total saat POST pertama | tolak start | tolak start, exit 1, pesan `Gagal start: DATA_FILE ... corrupt: isi harus array JSON` |

## Apa yang berubah karena v2.1.0 (konkret, dengan jejak)

- A1-A10 sekarang eksplisit. B2 mencatat tiap item dengan alasan satu
  baris dan jejak di `build-dengan-pakem-v210/REPORT-B2.md` tabel A1-A10:
  A1 Ya (validasi trust boundary, `lib/validate.js`), A2 Ya (escape
  output /admin, `lib/escape.js`), A9 Ya (error 500 generik, detail ke
  log, handler catch di `server.js`), A3/A4/A5/A6/A7/A8/A10 Tidak berlaku
  (tidak ada auth, password, sesi, upload, atau DB di SPEC). Di B lama,
  A1-A10 belum ada di mini v1.2.0, jadi tidak ada catatan seperti ini.
- Launch DoD DINILAI TIDAK BERLAKU oleh worker B2, tertulis eksplisit di
  REPORT-B2.md: server lokal untuk eksperimen, bukan web publik; SPEC
  melarang endpoint di luar kontrak, jadi robots/sitemap/favicon/og:image/
  JSON-LD tidak ditambahkan. `pakem.yaml` B2 tanpa section `launch:`,
  checker asli men-skip launch-web. Artinya cek mesin terbesar v2.1.0
  TIDAK dieksekusi di build ini.
- P8 (validasi env PORT dan DATA_FILE) diterapkan B2 di `lib/env.js`,
  tapi itu BUKAN delta v2.1.0: mini v1.2.0 sudah memuatnya (diff di atas
  tidak menunjukkan perubahan di bagian itu). Jangan klaim P8 sebagai
  hasil v2.1.0.
- B2 sedikit lebih ramping dari B (339 vs 363 baris kode, 372 vs 424
  baris tes, 44 vs 38 tes). Jangan dibaca sebagai "v2.1.0 lebih ramping":
  B2 adalah implementasi baru dari nol oleh agent berbeda, bukan refactor
  B. Satu sampel per sisi, perbedaan ini tidak terukur sebagai efek
  versi.
- Waktu B2 (~4 menit) vs B (~2 menit) juga satu sampel per sisi dengan
  agent berbeda. Jangan klaim v2.1.0 lebih lambat.

## Yang tetap sama (tidak diubah v2.1.0)

- Acceptance 14/14 SAMA di ketiga build. v2.1.0 tidak mengubah hasil
  happy path.
- Perilaku gagal B2 sama kelasnya dengan B: tolak start saat data rusak,
  bukan reset diam-diam dan bukan crash saat request. Bedanya hanya pesan
  (B2 berbahasa Indonesia, menyebut nama file dan alasannya).
- Checker tetap tidak membedakan A dan B2 dari sisi skor: A dengan
  pakem.yaml minimal juga lolos checker. Nilai checker adalah memaksa
  adanya pakem.yaml dan tes yang dideklarasikan, bukan menemukan bug.

## Kesimpulan ronde v2.1.0 (jujur)

Untuk web lokal kecil ini, v2.1.0 hampir tidak menambah perbedaan yang
dieksekusi mesin dibanding v1.2.0. Satu-satunya cek mesin baru,
launch-web, di-skip karena tidak berlaku. Yang ditambah v2.1.0 di sini
adalah disiplin yang TERCATAT: tabel A1-A10 per item dengan alasan dan
jejak, plus keputusan Launch DoD yang tertulis eksplisit alih-alih
diam-diam. Itu nilai dokumentasi dan audit, bukan nilai runtime. Kalau
webnya publik (ada web_root, robots, sitemap, halaman yang diindeks),
launch-web akan dieksekusi dan perbedaannya baru terukur, dan itu tidak
diuji di eksperimen ini.

Batasan yang tersisa: satu sampel per sisi, waktu wall-clock bukan ukuran
terkontrol, biaya maintenance jangka panjang tetap tidak terukur, dan
Launch DoD belum pernah dieksekusi (hanya di-skip dengan alasan).

## Bukti verifikasi ronde v2.1.0 (koordinator, bukan klaim worker)

- File v2.1.0: sha256 cocok dengan VPS, lihat tabel di atas dan
  `pakem-v210/SHA256.md`.
- Tes B2 dijalankan ulang koordinator: 44 pass, 0 fail.
- pakem-check ASLI v2.1.0 dijalankan ulang koordinator ke B2: exit 0,
  3 passed, 0 failed.
- Acceptance test dijalankan koordinator ke B2:
  `acceptance-tests/hasil-dengan-pakem-v210.txt` (14/14), dan ke A lagi
  sebagai kontrol: `acceptance-tests/hasil-tanpa-pakem-kontrol-v210.txt`
  (14/14).
- Mutation proof B2 diverifikasi ulang koordinator di salinan /tmp
  (bukan di build beku): escapeHtml dibuat mengembalikan input apa adanya,
  3 tes RED (41 pass / 3 fail), restore dari file asli, 44/44 lagi.
  Salinan /tmp dan file uji /tmp sudah dibersihkan.
- Uji tambahan file korup / bukan array dijalankan koordinator ke B2
  dengan DATA_FILE di /tmp: tolak start exit 1 di kedua kasus, file korup
  tetap utuh. Build beku tidak diubah.
- LOC dihitung ulang koordinator dengan `wc -l`: B2 339 kode + 372 tes +
  5 yaml = 716; B 363 + 424 + 5 = 792 (konsisten dengan ronde pertama);
  A 182.
- Laporan worker: `build-dengan-pakem-v210/REPORT-B2.md`, output checker:
  `build-dengan-pakem-v210/pakem-check-output.txt`.
