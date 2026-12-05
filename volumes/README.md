# Volumes of edition 1.0-rc23

One edition, one decimal spine, printed nine ways for nine readers. Built by `python3 build_pdf.py --volume all`; each release commits its versioned set (`ciris_constitution-<version>-<volume>.pdf`) and refreshes the fixed-name copies (`ciris_constitution-<volume>.pdf`) the README links to; earlier releases live in git history under their tags. The map of sections to volumes is `constitution/volumes.tsv`; the section is always the authority and a volume is a lens on it. 
Each volume opens with its plain-language cover from `constitution/covers/`.

| Volume | Sections | Pages |
|---|---|---|
| The Charter (`charter`) | 89 | 42 |
| The Constitution (`constitution`) | 53 | 101 |
| The Wire (`wire`) | 140 | 299 |
| The Dictionary (`dictionary`) | 77 | 194 |
| The Reader's Policies (`policies`) | 50 | 45 |
| The Mathematics (`maths`) | 18 | 25 |
| The Evidence Register (`register`) | 42 | 157 |
| The Threat Model (`threats`) | 48 | 80 |
| The Digest (`digest`) | digest + executive summary | 39 |
