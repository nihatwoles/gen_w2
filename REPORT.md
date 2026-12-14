# Həftə 2 Hesabatı — Çirkli Datanın Təmizlənməsi

- **Ad, soyad:** Uğur Muxtarov
- **Tələbə ID:** `M2026201231` (`gen_w2.py` seed: `2026201231`)
- **Qrup:** `M656a`
- **Tarix:** 14 dekabr 2026

---

## 1. İlkin Tanıma və İlk Baxışda 3 Şübhəli Məqam

| Fayl | Başlanğıc sətir | Sütun sayı | Yekun təmiz sətir |
| :--- | ---: | ---: | ---: |
| `customers_2026201231.jsonl` | 2,260 | 4 | 2,231 |
| `orders_2026201231.csv` | 61,638 | 5 | 59,699 (birləşdirilmiş) |

İlk baxışda (`shape`, `info()`, `isna().sum()`, `value_counts()`) aşkarlanan 3 əsas şübhəli məqam:
1. **Şəhər adlarında 11 fərqli yazılış (Ardıcıllıq problemi):** 4 şəhər əvəzinə `Bakı`, `BAKU`, `baki`, `' Bakı '` (boşluqlu), `Gəncə`, `Gence`, `GANJA`, `Sumqayıt`, `Sumgait`, `Lənkəran`, `Lankaran` kimi 11 variant var.
2. **Status sütununda böyük/kiçik hərf fərqi:** `Completed` (15,404 sətir) və `completed` (15,382 sətir) ayrı kateqoriyalar kimi bölünüb.
3. **Məbləğdə boş dəyərlər və anomaliyalar:** `orders` faylında 174 boş `amount` (`"N/A"`), mənfi məbləğlər və `97,390.00 AZN`-ə qədər ekstremal dəyərlər mövcuddur; `customers` faylında isə 81 boş `email` və 29 dublikat `customer_id` var.

---

## 2. Altı Keyfiyyət Ölçüsü üzrə Təmizləmə Xülasəsi

Bütün addımlar ardıcıl şəkildə `cleaning_log.csv` faylında qeydə alınmışdır:

| Keyfiyyət ölçüsü | Cədvəl | Aşkarlanan problem və say | Tətbiq edilən əməliyyat |
| :--- | :--- | :--- | :--- |
| **Unikallıq** | `customers` / `orders` | 29 dublikat müştəri; 407 dublikat sifariş | `drop_duplicates` ilə silindi (`2,260 → 2,231`; `61,638 → 61,231`) |
| **Tamlıq** | `orders` / `customers` | 173 boş `amount` (`"N/A"`); 80 boş `email` | Boş `amount` silindi (`61,231 → 61,058`); boş `email` saxlanıldı |
| **Düzgünlük** | `orders` / `customers` | 312 mənfi `amount < 0`; 1,496 qeyri-standart telefon | Mənfi məbləğlər silindi (`61,058 → 60,746`); telefonlar `+994 XX XXXXXXX` formatına salındı |
| **Ardıcıllıq** | `customers` / `orders` | 1,326 qeyri-standart şəhər adı; 15,125 böyük hərfli `Completed` statusu | Şəhərlər NFC + vahid adlara, status kiçik hərfə gətirildi (sətir itkisi: 0) |
| **Vaxtında olma** | `orders` | 130 gələcək tarixli sifariş (`15.03.2027`) | `order_date <= 2026-12-31` filtri ilə silindi (`60,746 → 60,616`) |
| **Dəqiqlik** | `orders` | 119 ekstremal 500× outlier (`> 1000 AZN`); 798 müştərisi tapılmayan (orphan) sifariş | Outlier-lər (`60,616 → 60,497`) və orphan sifarişlər (`60,497 → 59,699`) çıxarıldı |

**Outlier-lərin silinmə əsası:** Müsbət məbləğlərin 99.7-ci persentili `398.66 AZN`, normal paylanmanın maksimumu `902.91 AZN`-dir. Bundan dərhal sonra `2,225.00 AZN`-dən `97,390.00 AZN`-ə qədər kəskin sıçrayış (500× artım xətası) müşahidə olunur. Bu **119** sətrin ümumi məbləği **2,379,180.00 AZN** olub bütün ilin təmiz tamamlanmış gəlirindən (**1,358,327.75 AZN**) böyükdür. Onları saxlamaq bütün şəhər və ay hesabatlarını ciddi şəkildə təhrif edəcəyi üçün silinməsinə qərar verildi.

---

## 3. Birləşdirmə (Merge) Nəticələri

- Birləşdirmədən əvvəl `customers` cədvəlindəki **29** dublikat `customer_id` təmizləndi ki, `validate="many_to_one"` yoxlaması uğurla keçsin.
- `how="left", validate="many_to_one", indicator=True` birləşdirməsi nəticəsində **59,699** sifariş uyğunlaşdı (`both`), **798** sifarişin isə müştərisi tapılmadı (`left_only`, müştəri ID-ləri `2232–2261` aralığında; tamamlanmış gəlir dəyəri **16,978.84 AZN**).
- İstinad bütövlüyü pozulmuş bu 798 sətir şəhər analitikasından çıxarıldı; yekun təmiz birləşdirilmiş cədvəldə **59,699** sətir (onlardan **29,828**-i `completed`) qaldı.

---

## 4. Analitik Nəticələr

### 4(a) Şəhər × Ay Gəlir Pivot Cədvəli (AZN, yalnız `completed` sifarişlər)

| Şəhər | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | Cəmi |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Bakı** | 25,976.98 | 27,893.20 | 23,100.61 | 27,844.22 | 25,225.05 | 25,305.73 | 26,867.31 | 26,523.68 | 30,414.46 | 25,251.01 | 26,496.85 | 25,714.56 | **316,613.66** |
| **Gəncə** | 27,442.44 | 29,228.10 | 27,947.17 | 31,333.16 | 28,387.73 | 27,363.31 | 28,156.40 | 27,830.22 | 30,461.05 | 28,182.56 | 29,123.48 | 31,831.76 | **347,287.38** |
| **Lənkəran** | 30,379.79 | 25,426.71 | 29,781.63 | 29,084.77 | 28,881.34 | 27,085.63 | 29,028.57 | 28,990.06 | 27,349.44 | 30,304.95 | 31,862.50 | 31,238.71 | **349,414.10** |
| **Sumqayıt** | 27,883.39 | 27,299.48 | 29,261.71 | 27,863.23 | 31,772.87 | 29,044.63 | 28,950.15 | 28,082.26 | 30,262.40 | 26,857.06 | 30,118.80 | 27,616.63 | **345,012.61** |
| **Ay cəmi** | **111,682.60** | **109,847.49** | **110,091.12** | **116,125.38** | **114,266.99** | **108,799.30** | **113,002.43** | **111,426.22** | **118,487.35** | **110,595.58** | **117,601.63** | **116,401.66** | **1,358,327.75** |

### 4(b) Müştərinin 1-ci və 2-ci Sifarişi Arasındakı Günlərin Medianası
- **Bütün təmiz birləşdirilmiş sifarişlər üzrə** (`n = 2,231` müştəri): **9.0 gün** (orta: `13.76` gün).
- **Yalnız `completed` sifarişlər üzrə** (`n = 2,231` müştəri): **18.0 gün** (orta: `26.42` gün).

### 4(c) Ən Yüksək Gəlirli Ay və Şəhər
- **Ən yüksək gəlirli ay:** **9-cu ay (Sentyabr)** — **118,487.35 AZN**
- **Ən yüksək gəlirli şəhər:** **Lənkəran** — **349,414.10 AZN**
- **Ən yüksək ayrı-ayrı (Şəhər × Ay) xanası:** **Lənkəran, 11-ci ay (Noyabr)** — **31,862.50 AZN**

---

## 5. pandas və Polars Lazy API Müqayisəsi

Hər iki boru xətti eyni təmizləmə qaydalarını və 4(a) pivot cədvəlini icra etmişdir. Nəticələr arasında maksimum mütləq fərq **`0.0000000000 AZN`** olmuşdur (tam eynilik).

| Alət | 3 ölçmənin müddətləri (saniyə) | Orta müddət (saniyə) | Sürət nisbəti |
| :--- | :--- | ---: | ---: |
| **pandas** | `[0.1739, 0.2067, 0.1887]` | **0.1898 s** | 1.00× |
| **Polars (Lazy API)** | `[0.0242, 0.0271, 0.0258]` | **0.0257 s** | **7.39× sürətli** |

### Polars Optimallaşdırılmış Sorğu Planı (`lf.explain(optimized=True)`)

```text
SORT BY [col("city"), col("month")]
  AGGREGATE[maintain_order: false]
    [col("amount").sum().alias("revenue")] BY [col("city"), col("month")]
    FROM
    simple π 3/3 ["city", "month", "amount"]
       WITH_COLUMNS:
       [col("order_date").dt.month().alias("month")] 
        simple π 3/3 ["order_date", "amount", "city"]
          INNER JOIN:
          LEFT PLAN ON: [col("customer_id")]
            simple π 3/3 ["order_date", "amount", ... 1 other column]
              FILTER (col("order_date") <= 2026-12-31) & (col("status") == "completed")
              FROM
                simple π 4/4 ["order_date", "amount", ... 2 other columns]
                   WITH_COLUMNS:
                   [col("order_date").str.strptime(["raise"]), col("status").str.strip_chars([null]).str.to_lowercase()] 
                    simple π 4/4 ["customer_id", "order_date", ... 2 other columns]
                      UNIQUE[maintain_order: false, keep_strategy: Any] BY None
                        Csv SCAN [orders_2026201231.csv]
                        PROJECT */5 COLUMNS
                        SELECTION: (col("amount").is_not_null() & ((col("amount") >= 0.0) & (col("amount") <= 1000.0)))
                        ESTIMATED ROWS: 80906
          RIGHT PLAN ON: [col("customer_id")]
             WITH_COLUMNS:
             [col("city").str.strip_chars([null]).str.to_lowercase().replace([["bakı", "baku", … "lankaran"], ["Bakı", "Bakı", … "Lənkəran"]])] 
              UNIQUE[maintain_order: false, keep_strategy: First] BY Some(["customer_id"])
                NDJson SCAN [customers_2026201231.jsonl]
                PROJECT 2/4 COLUMNS
          END INNER JOIN
```

---

## 6. "Maraqlı Məsləhətlər" Sınaqlarından Öyrəndiklərim

1. **`df.sample(15, random_state=1)`:** `head()` yalnız ilk sətirləri göstərdiyi halda, təsadüfi nümunə faylın ortasındakı `Completed` / `completed` yazılış uyğunsuzluğunu dərhal üzə çıxardı.
2. **`unicodedata.normalize("NFC", s)` və `s.encode("utf-8")`:** Azərbaycan əlifbasındakı `ı`, `ə`, `ğ` kimi hərflərin UTF-8-də 2 bayt tutduğunu (məsələn, `'Bakı'` 4 simvol / 5 bayt, `' Bakı '` 6 simvol / 7 bayt) və bütün şəhər adlarının NFC normasında olduğunu təsdiqlədik.
3. **`lf.explain(optimized=True)`:** Polars optimallaşdırıcısının `customers` faylından yalnız 2 sütunu (`PROJECT 2/4 COLUMNS`) oxuduğunu və `amount` filtrlərini birbaşa CSV oxuma mərhələsinə endirdiyini (`SELECTION` predicate pushdown) gördük.
4. **Müştəri dublikatının gəlirə təsiri (Maraqlı sual):** `customers` cədvəlindəki 29 dublikat sətir silinmədən `merge` edilsəydi, tamamlanmış gəlir **1,358,327.75 AZN** əvəzinə **1,376,686.38 AZN** görünərdi — yəni **+18,358.63 AZN (+1.35%)** və **+404** süni sətir artımı yaranardı.
