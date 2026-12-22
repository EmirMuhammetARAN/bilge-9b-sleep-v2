# BILGEM-AI Turkish Benchmark Diagnostics Report

## 1. Score Comparison vs Published `Bilge-9B-base`

| Benchmark | Metric | Reproduced | Bilge-9B-base (Official) | Delta |
| :--- | :--- | ---: | ---: | ---: |
| ARC-Challenge-TR | `acc_norm,none` | 46.25 | 54.35 | -8.10 |
| GSM8K-TR | `exact_match,strict-match` | 58.00 | 51.48 | +6.52 |
| Hellaswag-TR | `missing` | - | 58.40 | - |
| PIQA-TR | `missing` | - | 72.91 | - |
| **Average (4 tasks)** | - | **-** | **59.29** | **-** |

## 2. GSM8K-TR Error Anatomy

Total evaluated samples: **1319**

| Error Bucket | Count | Share (%) |
| :--- | ---: | ---: |
| `reasoning_or_arithmetic_failure` | 435 | 32.98% |
| `correct_strict` | 765 | 58.00% |
| `format_or_extraction_failure` | 88 | 6.67% |
| `truncation_or_empty_failure` | 31 | 2.35% |

### Accuracy by Solution Step Count

| Step Bucket | Correct / Total | Accuracy (%) |
| :--- | ---: | ---: |
| `6plus_steps` | 44 / 150 | 29.33% |
| `1_3_steps` | 480 / 697 | 68.87% |
| `4_5_steps` | 241 / 472 | 51.06% |

### Accuracy by Question Length

| Length Bucket | Correct / Total | Accuracy (%) |
| :--- | ---: | ---: |
| `<30_words` | 348 / 494 | 70.45% |
| `30_60_words` | 393 / 745 | 52.75% |
| `>60_words` | 24 / 80 | 30.00% |

### Sample Failures (up to 15)

- **doc 0 (`reasoning_or_arithmetic_failure`)** | Gold: `70` | Q: Gretchen'in 110 madeni parası vardır. Gümüş paralardan 30 tane daha fazla altın para vardır. Gretchen'in kaç tane altın parası vardır?
  - Model output: ` Gümüş para sayısı x olsun, o zaman altın para sayısı x+30 olacaktır.
x + (x+30) = 110
2x+30=110
2x=110-30
2x=80
x=80/2
x=40
Bu nedenle, 40 gümüş para ve 40+30=50 altın para vardır.
#### 50`
- **doc 5 (`reasoning_or_arithmetic_failure`)** | Gold: `294` | Q: Lloyd'un bir yumurta çiftliği var. Tavukları günde 252 yumurta üretiyor ve o bu yumurtaları düzinesini 2 dolardan satıyor. Lloyd yumurtalardan haftada ne kadar kazanır?
  - Model output: ` Önce bir düzine yumurtanın fiyatını 2 ile çarparak bir yumurtanın fiyatını bulun: 2 * 2 = $4
Sonra bir düzine yumurta sayısını 12'ye bölerek bir yumurta sayısını bulun: 252 / 12 = <<252/12=21>>21 yumurta
Sonra bir yumurtanın fiyatını bir yumurta sayısıyla çarparak bir haftada elde edilen toplam yumurta sayısını bulun: 21 * 4 = $<<21*4=84>>84
Bu nedenle, Lloyd yumurtalardan haftada $84 kazanır.
##`
- **doc 6 (`reasoning_or_arithmetic_failure`)** | Gold: `243` | Q: Mishka 3 çift şort, 3 çift pantolon ve 3 çift ayakkabı satın aldı. Bir çift şortun maliyeti $16.50. Bir çift pantolonun maliyeti $22.50 ve bir çift ayakkabının maliyeti $42. Mishka tüm giyim eşyaları için toplam kaç dolar harcadı?
  - Model output: ` 3 çift şortun maliyeti: 3 * $16.50 = <<3*16.50=49.50>>$49.50
3 çift pantolonun maliyeti: 3 * $22.50 = <<3*22.50=67.50>>$67.50
3 çift ayakkabının maliyeti: 3 * $42 = <<3*42=126>>$126
Tüm giyim eşyaları için toplam maliyet: $49.50 + $67.50 + $126 = <<$49.50+$67.50+$126=235.00>>$235.00
#### 235`
- **doc 12 (`format_or_extraction_failure`)** | Gold: `20` | Q: Her gün, Wendi, sağlıklı kalmalarına yardımcı olmak için her bir tavuğuna tohum, un kurdu ve sebze içeren üç bardak karışık tavuk yemi verir. Tavuklara yemlerini üç ayrı öğünde verir. Sabah, tavuk sürüsüne 15 bardak yem verir. Öğleden sonra, tavuklarına 25 bardak daha yem verir. Wendi'nin sürüsünde 
  - Model output: ` Wendi, tavuklarına 15 + 25 = <<15+25=40>>40 bardak yem verir.
Her tavuk, her öğünde 3 bardak yem alır, bu yüzden 3*3=<<3*3=9>>9 bardak yem her tavuk alır.
Wendi'nin sürüsünde 20 tavuk olduğu için, 9*20=<<9*20=180>>180 bardak yem her gün sürüsüne verir.
Wendi, sürüsüne 180 bardak yem verir, bu yüzden günün son öğününde sürüsüne 180 - 40 = <<180-40=140>>140 bardak yem vermesi gerekir.
#### 140`
- **doc 19 (`format_or_extraction_failure`)** | Gold: `15` | Q: Üçte ikisi su olan 10 litre portakal içeceğim var ve bunu beşte üçü su olan 15 litre ananas içeceğine eklemek istiyorum. Ancak dökerken, portakal içeceğinin bir litresini döküyorum. Kalan 24 litrenin içinde ne kadar su vardır?
  - Model output: ` 10 litre portakal içeceğinde 10 * 3/5 = <<10*3/5=6>>6 litre su vardır.
15 litre ananas içeceğinde 15 * 2/3 = <<15*2/3=10>>10 litre su vardır.
Dökülen 1 litre portakal içeceğinde 1 * 3/5 = <<1*3/5=0.6>>0.6 litre su vardır.
Bu nedenle, kalan 24 litrede 6 + 10 - 0.6 = <<6+10-0.6=15.4>>15.4 litre su vardır.
#### 15.4`
- **doc 20 (`reasoning_or_arithmetic_failure`)** | Gold: `18` | Q: Melanie kapı kapı dolaşan bir satış temsilcisidir. Elektrikli süpürgelerinin üçte birini yeşil evde, 2 tanesini daha kırmızı evde ve geriye kalanın yarısını turuncu evde sattı. Melanie'nin 5 elektrikli süpürgesi kaldıysa, başlangıçta kaç elektrikli süpürgesi vardı?
  - Model output: ` 5 elektrikli süpürge, turuncu evde sattığı elektrikli süpürgelerin yarısıdır, bu da 5*2=<<5*2=10>>10 elektrikli süpürge sattığı anlamına gelir.
10 elektrikli süpürge, kırmızı evde sattığı elektrikli süpürgelerin 2 fazlasıdır, bu da 10-2=<<10-2=8>>8 elektrikli süpürge sattığı anlamına gelir.
8 elektrikli süpürge, yeşil evde sattığı elektrikli süpürgelerin 3 katıdır, bu da 8/3=<<8/3=2.67>>2.67 elek`
- **doc 21 (`reasoning_or_arithmetic_failure`)** | Gold: `40` | Q: Doubtfire kardeşler, yerel hayvan barınağından sahiplendikleri 7 kedi yavrusuyla eve dönerken anneleri onları arayarak iki ev kedilerinin az önce yavruladığını bildirir. İlk kedileri Patchy'nin, sahiplenilen yavruların üç katı kadar yavrusu olduğunu, diğer kedileri Trixie'nin ise 12 yavrusu olduğunu
  - Model output: ` 7 sahiplenilen yavru + 3 x 7 = <<3*7=21>>21 sahiplenilen yavru
Trixie'nin 12 yavrusu var, bu yüzden 12 + 21 = <<12+21=33>>33 yavruları var
#### 33`
- **doc 22 (`reasoning_or_arithmetic_failure`)** | Gold: `25` | Q: Henry, 60 millik bisiklet yolculuğu sırasında iki mola verdi. İlk molasını 20 mil sonra verdi. İkinci molası ise yolculuğun bitiminden 15 mil önceydi. İlk ve ikinci molaları arasında kaç mil yol aldı?
  - Model output: ` İlk ve ikinci molalar arasında 20 + 15 = <<20+15=35>>35 mil yol aldı.
#### 35`
- **doc 24 (`format_or_extraction_failure`)** | Gold: `15` | Q: Uriah'ın kitap çantası onun için fazla ağırlaşıyor. Çantadan 15 pound çıkarması gerekiyor. Çizgi romanlarının her biri 1/4 pound ve oyuncaklarının her biri 1/2 pound ağırlığında. Eğer 30 çizgi roman çıkarırsa, kaç tane oyuncak çıkarması gerekir?
  - Model output: ` 15 pounddan 15/4=<<15/4=3.75>>3 çizgi roman çıkarabilir.
Yani 15-3=<<15-3=12>>12 pound kalır.
12 pounddan 12/2=<<12/2=6>>6 oyuncak çıkarabilir.
#### 6`
- **doc 26 (`reasoning_or_arithmetic_failure`)** | Gold: `2` | Q: John tüm oyuncaklarını satmayı ve parayı video oyunları almak için kullanmayı planlıyor. 13 adet lego seti var ve bunları her biri $15'a satıyor. Sonuçta her biri $20'den 8 video oyunu alıyor ve geriye $5'ı kalıyor. Hâlâ kaç lego seti var?
  - Model output: ` 13 lego seti her biri $15'a satılırsa, 13*15 = $<<13*15=195>>195 kazanır
8 video oyunu her biri $20'ye satın alınırsa, 8*20 = $<<8*20=160>>160 harcar
$195 - $160 = $<<195-160=35>>35'i kalır
Bu nedenle, 13 lego seti + 8 video oyunu = 21, ve 21 - 35 = <<21-35= -14>>-14, bu da 14 lego seti daha olduğu anlamına gelir
#### 14`
- **doc 29 (`reasoning_or_arithmetic_failure`)** | Gold: `14` | Q: Raymond ve Samantha kuzenlerdir. Raymond, Samantha'dan 6 yaş büyüktür. Raymond'un 23 yaşında bir oğlu oldu. Samantha şimdi 31 yaşındaysa, Raymond'un oğlu kaç yıl önce doğmuştur?
  - Model output: ` Raymond, Samantha'dan 6 yaş büyük olduğu için, 23 - 6 = <<23-6=17>>17 yıl önce 17 yaşındaydı.
Bu nedenle, 17 yıl önce, Raymond'un oğlu 17 - 23 = <<17-23=-6>>-6 yıl önce doğdu.
Bu, oğlunun 6 yıl önce doğduğu anlamına gelir.
#### 6`
- **doc 30 (`reasoning_or_arithmetic_failure`)** | Gold: `13` | Q: Carlos bir limon ağacı dikiyor. Ağacı dikmek 90$ tutacak. Her yıl 7 limon verecek ve bunları her biri 1.5$'dan satabilecek. Ağacı sulamak ve beslemek yılda 3$ tutuyor. Limon ağacından para kazanmaya başlaması kaç yıl sürer?
  - Model output: ` Carlos, ağacı dikmek için 90$ ve her yıl 3$ bakım masrafı olmak üzere toplamda 93$ harcayacak.
Carlos, 7 limonu 1.5$'dan satarsa, 7*1.5=<<7*1.5=10.5>>10.5$ kazanır.
Bu nedenle, Carlos'un başabaş noktasına gelmesi 93$ - 10.5$ = <<93-10.5=82.5>>82.5 yıl sürer.
#### 82.5`
- **doc 32 (`reasoning_or_arithmetic_failure`)** | Gold: `48` | Q: Besin değeri bilgisine göre, bir paket cipsin porsiyon başına 250 kalorisi vardır. 300g'lık bir pakette 5 porsiyon varsa, günlük kalori hedefiniz 2000 ise ve zaten 1800 kalori tükettiyseniz kaç gram yiyebilirsiniz?
  - Model output: ` 5 porsiyon 5*250=<<5*250=1250>>1250 kalori içerir.
300g'lık bir pakette 1250 kalori vardır, bu yüzden 300/1250=<<300/1250=0.24>>0.24 gram yiyebilirsiniz.
#### 0.24`
- **doc 33 (`reasoning_or_arithmetic_failure`)** | Gold: `104` | Q: Gloria ayakkabı alışverişi yaparken ayakkabı bütçesine uyan bir çift bot bulur. Ancak bot ile birlikte toplam fiyatı bottan beş dolar daha az olan iki çift topuklu ayakkabı arasında seçim yapmak zorundadır. Bir çift topuklu ayakkabı 33 dolar ve diğeri bunun iki katı fiyatındaysa, bot kaç dolardır?
  - Model output: ` Bir çift topuklu ayakkabı 33 dolar ve diğeri bunun iki katı fiyatındadır, bu yüzden 33 dolar * 2 = <<33*2=66>>66 dolar.
İki çift topuklu ayakkabının toplam fiyatı 33 dolar + 66 dolar = <<33+66=99>>99 dolardır.
Botun fiyatı, iki çift topuklu ayakkabının toplam fiyatından 5 dolar daha azdır, bu yüzden 99 dolar - 5 dolar = <<99-5=94>>94 dolar.
#### 94`
- **doc 35 (`reasoning_or_arithmetic_failure`)** | Gold: `16` | Q: Cynthia her gece bir porsiyon dondurma yer. Kutu başına 15 porsiyon dondurma içeren ve kutu maliyeti 4,00 $ olan dondurma kutuları satın alır. 60 gün sonra dondurma için ne kadar harcama yapmış olacaktır?
  - Model output: ` 15*60=<<15*60=900>>900 porsiyon dondurma tüketir.
Bu nedenle, 900/15=<<900/15=60>>60 kutu satın alır.
Bu da 60*4=<<60*4=240>>240 $ harcama yaptığı anlamına gelir.
#### 240`

## 3. Multiple-Choice Error Margin & Rank Analysis

### ARC-Challenge-TR (n=1172, acc=43.77%, acc_norm=46.25%, errors=630)

| Margin Bucket | Count |
| :--- | ---: |
| `clear_miss (>=0.25)` | 237 |
| `close (<0.25)` | 262 |
| `near_miss (<0.05)` | 131 |

- Gold choice ranks on errors: rank_2: 298, rank_3: 193, rank_4: 139
- Top high-confidence mistakes:
  - doc 501 (margin=5.3125, gold_rank=4): Soru: Bir ebeveyn kahverengi gözlüdür (BB) ve mavi gözlü (bb) olan başka bir ebeveynle çocukları olur. Çocuklarından birinin mavi gözlü olma olasılığı nedir?
Cevap: | Pred: `100%` vs Gold: `0%`
  - doc 205 (margin=3.3125, gold_rank=2): Soru: Genç bir okyanus hayvanının iki ebeveyni var. Ebeveynlerin her birinin sekiz kolu var. Genç hayvanın büyük olasılıkla kaç kolu vardır?
Cevap: | Pred: `16` vs Gold: `8`
  - doc 579 (margin=2.4236, gold_rank=4): Soru: Hangi kaynak yenilenebilir?
Cevap: | Pred: `doğal gaz` vs Gold: `su`
  - doc 45 (margin=2.3714, gold_rank=3): Soru: Tuzu sudan ayırmanın en iyi yolu şunun kullanılmasıdır:
Cevap: | Pred: `bir mıknatıs.` vs Gold: `ısı.`
  - doc 1078 (margin=2.3438, gold_rank=4): Soru: Dünya yüzeyinin yaklaşık %71'i suyla kaplıdır. Bunun büyük kısmı tuzlu sudur ve okyanuslarda bulunur. Dünyadaki tatlı suyun büyük kısmı nerede bulunur?
Cevap: | Pred: `nehirler` vs Gold: `buz`

## 4. Phase 2 Actionable Recommendations

- GSM8K-TR has 6.7% format/extraction failures: lightweight Chat/Instruct SFT with strict '#### <answer>' supervision can unlock immediate points without altering core reasoning.
- GSM8K-TR has 33.0% reasoning/arithmetic failures: apply Google Sleep Consolidation (frozen base + math LoRA expert) combined with verified Dreaming (ReST-EM / GRPO on BILGE math training data).
