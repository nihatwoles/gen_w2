# Qərar Jurnalı (DECISIONS.md)

**Tələbə:** Uğur Muxtarov · **Tələbə ID:** `M2026201231` (seed: `2026201231`) · **Qrup:** `M656a`

Bu sənəd çirkli datanın təmizlənməsi və birləşdirilməsi zamanı qəbul edilmiş əsas mühəndislik qərarlarını, rədd edilmiş alternativləri və dataya əsaslanan səbəbləri əks etdirir.

---

## Qərar 1: Tələbə ID-sinin `gen_w2.py` generatoruna ötürülməsi
- **Seçilən yanaşma:** Tələbə ID-si `M2026201231` olduğuna və `gen_w2.py` skripti `int(sys.argv[1])` tələb etdiyinə görə rəqəmsal hissə olan `2026201231` ötürüldü (`python gen_w2.py 2026201231`).
- **Rədd edilən alternativ:** `gen_w2.py` skriptini dəyişib string hash istifadə etmək.
- **Səbəb:** Müəllim yoxlama zamanı orijinal `gen_w2.py` skriptini dəyişmədən çalışdırır; generator kodunu dəyişmək nəticələrin təkrarlanmasını (reproducibility) pozardı.

## Qərar 2: Boş məbləğ (`amount = "N/A"`) sətirlərinin silinməsi
- **Seçilən yanaşma:** Dublikatlar silindikdən sonra qalan **173** boş məbləğli sifariş sətri silindi (`61,231 → 61,058`).
- **Rədd edilən alternativ:** Boş məbləğləri mediana (`33.13 AZN`) və ya şəhər üzrə orta məbləğlə doldurmaq (imputation).
- **Səbəb:** Sifariş məbləği əsas maliyyə göstəricisidir. 173 sətri süni rəqəmlə doldurmaq şəhər × ay gəlir pivot cədvəlini təhrif edərdi; itki cəmi `0.28%` olduğundan silmək daha etibarlıdır.

## Qərar 3: Mənfi məbləğli (`amount < 0`) sifarişlərin silinməsi
- **Seçilən yanaşma:** **312** mənfi məbləğli sifariş silindi (`61,058 → 60,746`).
- **Rədd edilən alternativ:** `abs(amount)` ilə işarəni müsbətə çevirmək və ya geri qaytarma (refund) kimi saxlamaq.
- **Səbəb:** Datada geri qaytarma növünü göstərən əlavə sütun yoxdur; mənfi dəyərlər həm `completed`, həm `new`, həm də `cancelled` statuslarında təsadüfi paylandığından məlumat girişi xətası kimi qiymətləndirilib çıxarıldı.

## Qərar 4: 500× ekstremal outlier məbləğlərin (`amount > 1000 AZN`) silinməsi
- **Seçilən yanaşma:** `amount > 1000 AZN` olan **119** ekstremal sətir silindi (`60,616 → 60,497`).
- **Rədd edilən alternativ:** (a) Outlier-ləri olduğu kimi saxlamaq; (b) 99-cu persentilə winsorize/clip etmək; (c) 500-ə bölmək.
- **Səbəb:** Datanın paylanmasında `902.91 AZN` (normal maksimum) ilə `2,225.00 AZN` (ekstremal minimum, maksimum `97,390.00 AZN`) arasında kəskin boşluq var. Bu 119 sətir təkbaşına **2,379,180.00 AZN** təşkil edir ki, bu da bütün ilin həqiqi tamamlanmış gəlirindən (**1,358,327.75 AZN**) çoxdur. Saxlamaq bütün aylıq və şəhər hesabatlarını yararsız edərdi; 500-ə bölmək isə real biznes ssenarisində sənədləşdirilməmiş fərziyyə olardı.

## Qərar 5: Gələcək tarixli (`15.03.2027`) sifarişlərin silinməsi
- **Seçilən yanaşma:** 2026 hesabat dövründən kənara çıxan **130** sətir (`order_date > 2026-12-31`, hamısı `15.03.2027`) silindi (`60,746 → 60,616`).
- **Rədd edilən alternativ:** İli `2026` kimi düzəldib saxlamaq.
- **Səbəb:** Tarixin `15.03.2027` olması sistem saatı və ya test qeydi xətası ola bilər; onu özbaşına `15.03.2026`-ya dəyişmək Mart ayı gəlirini əsassız şişirdərdi.

## Qərar 6: Müştərisi tapılmayan (orphan) sifarişlərin analitikadan çıxarılması
- **Seçilən yanaşma:** `orders` və deduplikasiya olunmuş `customers` cədvəlləri `validate="many_to_one", indicator=True` ilə birləşdirildikdə **798** sifarişin (`_merge == "left_only"`, tamamlanmış gəliri **16,978.84 AZN**) müştərisi tapılmadı (`customer_id` 2232–2261 aralığında). Bu sətirlər `cleaning_log.csv`-də qeydə alınaraq şəhər analitikasından çıxarıldı (`60,497 → 59,699`).
- **Rədd edilən alternativ:** Onları `"Naməlum"` şəhəri altında pivot cədvəlinə daxil etmək.
- **Səbəb:** İstinad bütövlüyü (referential integrity) pozulmuş qeydlərin şəhəri məlum deyil; onları ayrıca saxlamaq 4 real şəhər (Bakı, Gəncə, Sumqayıt, Lənkəran) üzrə müqayisəni və Polars `inner join` axınını qarışdırardı. Eyni zamanda maliyyə şəffaflığı üçün həmin 798 sifarişin sayı və 16,978.84 AZN gəliri hesabatda ayrıca qeyd edildi.

## Qərar 7: Müştərilərdə boş `email` dəyərlərinin saxlanılması
- **Seçilən yanaşma:** Deduplikasiyadan sonra `customers` cədvəlində **80** müştərinin `email` sahəsi boşdur (`None`). Bu sətirlər silinmədi.
- **Rədd edilən alternativ:** `email`-i boş olan müştəriləri silmək.
- **Səbəb:** `email` sütunu şəhər/ay gəlir hesabatında və sifariş intervalı hesablamasında istifadə olunmur; bu 80 müştərini silmək onların yüzlərlə düzgün sifarişini itirməyə səbəb olardı.
