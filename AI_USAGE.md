# Süni İntellekt İstifadəsi (AI_USAGE.md)

**Tələbə:** Uğur Muxtarov · **Tələbə ID:** `M2026201231` · **Qrup:** `M656a`

Bu sənəd tapşırığın icrası zamanı süni intellekt (Gemini) alətindən harada və necə istifadə edildiyini şəffaf şəkildə sənədləşdirir.

## İstifadə olunan sahələr
1. **Kod strukturu və modullaşdırma:** `src/explore.py`, `src/clean.py`, `src/merge_and_analyze.py` və `src/polars_benchmark.py` modullarının təmiz strukturlaşdırılması və təmizləmə qaydalarının parametr şəklində çıxarılması.
2. **Polars Lazy API sintaksisi:** `pl.scan_csv`, `pl.scan_ndjson`, `str.to_date("%d.%m.%Y")`, `replace()` və `explain(optimized=True)` ifadələrinin pandas boru xətti ilə tam eyni nəticə verəcək şəkildə qurulması.
3. **Sənədləşdirmə:** `REPORT.md` və `DECISIONS.md` fayllarının strukturunun tərtib edilməsi və bütün rəqəmlərin real icra nəticələri ilə uyğunlaşdırılması.

## Yoxlama və anlayış
- Bütün nəticələr fərdi dataset (`orders_2026201231.csv`, `customers_2026201231.jsonl`) üzərində birbaşa icra edilərək yoxlanılmışdır.
- pandas və Polars pivot cədvəlləri arasında maksimum fərqin `0.0000000000` olduğu avtomatik `assert` ilə təsdiqlənmişdir.
- `src/clean.py` faylındakı bütün təmizləmə qaydaları (`DROP_OUTLIERS`, `OUTLIER_THRESHOLD`, `MAX_VALID_DATE` və s.) şifahi müdafiə zamanı dəyişdirilib yeni sətir sayını yerində göstərmək üçün aydın şəkildə yazılmışdır.
