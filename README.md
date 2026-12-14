# Həftə 2 — Çirkli Datanın Təmizlənməsi (`de-w2-M2026201231`)

**Tələbə:** Uğur Muxtarov · **Tələbə ID:** `M2026201231` (seed: `2026201231`) · **Qrup:** `M656a`

## İcra təlimatı

Xam data faylları `.gitignore` ilə istisna edildiyi üçün repozitoriyada saxlanılmır. Kodu yerli mühitdə yenidən icra etmək üçün:

```bash
pip install -r requirements.txt
python gen_w2.py 2026201231
python run_all.py
```

## Repozitoriya strukturu

- `src/explore.py` — Tapşırıq 1: İlkin data tanıma (`shape`, `info`, `isna`, `value_counts`, `sample`, Unicode NFC)
- `src/clean.py` — Tapşırıq 2: 6 keyfiyyət ölçüsü üzrə təmizləmə və `cleaning_log.csv`
- `src/merge_and_analyze.py` — Tapşırıq 3 & 4: `validate`/`indicator` birləşdirməsi, pivot cədvəli, sifariş intervalı medianası
- `src/polars_benchmark.py` — Tapşırıq 5: Polars Lazy API, eynilik yoxlaması, 3 ölçmənin ortası və `explain(optimized=True)`
- `cleaning_log.csv` — Hər addımın əvvəl/sonra/təsir edən sətir sayı və səbəbi
- `REPORT.md` — Yekun analitik hesabat
- `DECISIONS.md` — Təmizləmə qərarları və rədd edilmiş alternativlər
- `AI_USAGE.md` — Süni intellekt istifadəsi qeydləri
- `screenshots/` — `whoami`, `date` və Tələbə ID-si görünən terminal ekran görüntüləri
