# APP-MAP: Pakem (rulebook, bukan app UI)

Tanggal: 19 Desember 2026
Checkout: `~/workspace/pakem-p10/repo` (checkout penuh v2.5.0, cocok versi publik `Urdemonlord/pakem`; folder `pakem-*` lain adalah salinan kerja/diff versi lebih lama). Pakem tidak punya layar; peta ini memetakan dokumen dan seksi utamanya.

| Dokumen/Seksi | Isi utama | File pemilik |
| --- | --- | --- |
| README | The soul: Ponytail, The rules, How Pakem learns, Validation, Use it in your project, Repo layout, Changing the rules, Status | `README.md` |
| Aturan inti (sumber kebenaran) | Rule Classification, Ponytail, 0 Context7 First, 1 XP, 2 DDD, 3 Clean Code, 4 KISS, 5 Definition of Done per PR, 6 Engineering Evidence, 7 Enforcement, 8 Lessons from Hermes, 9 Adaptation Mahoraga, 10 Security, 11 Research First | `CODING-RULES.md` |
| Aturan versi ringkas | Versi mini dan nano dari aturan inti | `CODING-RULES-mini.md`, `CODING-RULES-nano.md` |
| Skill agent | Install Pakem in a project, Which rules to read, Run the checker, Write a Pakem PR, Judge a claim with Engineering Evidence | `SKILL.md` |
| Instruksi repo | Working in this repo, Adopting Pakem in another project | `AGENTS.md` |
| Indeks LLM | Daftar file untuk dibaca agent | `llms.txt` |
| Kesesuaian dan kompatibilitas | Conformance, compatibility antar versi | `CONFORMANCE.md`, `COMPATIBILITY.md` |
| Glosarium | Istilah Pakem | `GLOSSARY.md` |
| Changelog | Riwayat versi | `CHANGELOG.md` |
| Adapter bahasa/deploy | Aturan tambahan per stack | `adapters/typescript.md`, `adapters/python.md`, `adapters/rust.md`, `adapters/deploy.md` |
| Contoh penerapan | Context7, XP/TDD, DDD, Clean Code, KISS/Ponytail, Security | `examples/00-context7.md`, `examples/01-xp-tdd.md`, `examples/02-ddd.md`, `examples/03-clean-code.md`, `examples/04-kiss-ponytail.md`, `examples/10-security.md` |
| FAQ dan validasi | Tanya jawab, hasil uji Pakem vs tanpa Pakem | `docs/faq.md`, `docs/validation/pakem-vs-no-pakem.md` |
| ADR | Keputusan desain tercatat | `docs/adr/0001-finding-one-file-per-finding.md`, `docs/adr/0002-v13-changes-no-rules.md` |
| Memori insiden | Catatan insiden dan kasus regresinya | `memory/incidents/`, `memory/regression-cases/` |
| Template proyek | Checklist rilis, privasi, ketentuan, suplemen proyek, template PR, kontrak task agen, workflow | `templates/LAUNCH_CHECKLIST.md`, `templates/PRIVACY_ID.md`, `templates/TERMS_ID.md`, `templates/PROJECT-SUPPLEMENT.md`, `templates/PULL_REQUEST_TEMPLATE.md`, `templates/AGENT-TASK-CONTRACT.md`, `templates/workflows/` |
| Skrip | Install, checker aturan, launch check, cek bentuk kontrak task, dan tesnya | `scripts/install.sh`, `scripts/pakem-check.sh`, `scripts/launch-check.py`, `scripts/check-task-contract.py`, `scripts/test-install.sh`, `scripts/test-pakem-check.sh`, `scripts/test-check-task-contract.sh`, `scripts/fixtures/` |
| Lisensi | MIT | `LICENSE` |

Tidak ada backend/API dan tidak ada UI; permukaan produknya adalah dokumen di atas plus skrip checker.

Aturan: agent yang menambah, menghapus, atau memindah dokumen dan seksi utama wajib memperbarui peta ini di perubahan yang sama.
