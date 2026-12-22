# BILGEM-AI Turkish Benchmark Diagnostics Report

## 1. Score Comparison vs Published `Bilge-9B-base`

| Benchmark | Metric | Reproduced | Bilge-9B-base (Official) | Delta |
| :--- | :--- | ---: | ---: | ---: |
| ARC-Challenge-TR | `acc_norm,none` | 56.23 | 54.35 | +1.88 |
| GSM8K-TR | `exact_match,strict-match` | 56.86 | 51.48 | +5.38 |
| Hellaswag-TR | `acc_norm,none` | 67.44 | 58.40 | +9.04 |
| PIQA-TR | `acc_norm,none` | 74.27 | 72.91 | +1.36 |
| **Average (4 tasks)** | - | **63.70** | **59.29** | **+4.41** |

## 2. GSM8K-TR Error Anatomy

Total evaluated samples: **1319**

| Error Bucket | Count | Share (%) |
| :--- | ---: | ---: |
| `correct_strict` | 750 | 56.86% |
| `reasoning_or_arithmetic_failure` | 463 | 35.10% |
| `format_or_extraction_failure` | 76 | 5.76% |
| `truncation_or_empty_failure` | 30 | 2.27% |

### Accuracy by Solution Step Count

| Step Bucket | Correct / Total | Accuracy (%) |
| :--- | ---: | ---: |
| `6plus_steps` | 46 / 150 | 30.67% |
| `1_3_steps` | 477 / 697 | 68.44% |
| `4_5_steps` | 227 / 472 | 48.09% |

### Accuracy by Question Length

| Length Bucket | Correct / Total | Accuracy (%) |
| :--- | ---: | ---: |
| `<30_words` | 349 / 494 | 70.65% |
| `30_60_words` | 378 / 745 | 50.74% |
| `>60_words` | 23 / 80 | 28.75% |

### Sample Failures (up to 15)

- **doc 5 (`reasoning_or_arithmetic_failure`)** | Gold: `294` | Q: Lloyd'un bir yumurta çiftliği var. Tavukları günde 252 yumurta üretiyor ve o bu yumurtaları düzinesini 2 dolardan satıyor. Lloyd yumurtalardan haftada ne kadar kazanır?
  - Model output: ` Önce 252'yi 12'ye bölerek düzine sayısını bulun: 252 / 12 = <<252/12=21>>21 düzine
Sonra 21'i 2 ile çarparak düzine başına fiyatı bulun: 21 * 2 = $<<21*2=42>>42
Bu nedenle, Lloyd yumurtalardan haftada $42 kazanır.
#### 42`
- **doc 6 (`reasoning_or_arithmetic_failure`)** | Gold: `243` | Q: Mishka 3 çift şort, 3 çift pantolon ve 3 çift ayakkabı satın aldı. Bir çift şortun maliyeti $16.50. Bir çift pantolonun maliyeti $22.50 ve bir çift ayakkabının maliyeti $42. Mishka tüm giyim eşyaları için toplam kaç dolar harcadı?
  - Model output: ` 3 çift şortun maliyeti: 3 * $16.50 = <<3*16.50=49.50>>$49.50
3 çift pantolonun maliyeti: 3 * $22.50 = <<3*22.50=67.50>>$67.50
3 çift ayakkabının maliyeti: 3 * $42 = <<3*42=126>>$126
Tüm giyim eşyaları için toplam maliyet: $49.50 + $67.50 + $126 = <<$49.50+$67.50+$126=255.00>>$255.00
#### 255`
- **doc 12 (`format_or_extraction_failure`)** | Gold: `20` | Q: Her gün, Wendi, sağlıklı kalmalarına yardımcı olmak için her bir tavuğuna tohum, un kurdu ve sebze içeren üç bardak karışık tavuk yemi verir. Tavuklara yemlerini üç ayrı öğünde verir. Sabah, tavuk sürüsüne 15 bardak yem verir. Öğleden sonra, tavuklarına 25 bardak daha yem verir. Wendi'nin sürüsünde 
  - Model output: ` Wendi, tavuklarına 15 + 25 = <<15+25=40>>40 bardak yem verir.
Her tavuk, her öğünde 3 bardak yem alır, bu yüzden 40 / 3 = <<40/3=13.333333333333333>>13.33333333333333 tavuk vardır.
Wendi'nin sürüsünde 20 tavuk olduğu için, 20 - 13.33333333333333 = <<20-13.33333333333333=6.66666666666667>>6.66666666666667 tavuk vardır.
Wendi'nin sürüsünde 20 tavuk olduğu için, 20 - 6.66666666666667 = <<20-6.666666`
- **doc 19 (`format_or_extraction_failure`)** | Gold: `15` | Q: Üçte ikisi su olan 10 litre portakal içeceğim var ve bunu beşte üçü su olan 15 litre ananas içeceğine eklemek istiyorum. Ancak dökerken, portakal içeceğinin bir litresini döküyorum. Kalan 24 litrenin içinde ne kadar su vardır?
  - Model output: ` 10 litre portakal içeceğinin 2/3'ü su, yani 10 * 2/3 = <<10*2/3=20/3=6.666666666666666>>6.666666666666666 litre su var.
Döküldükten sonra, 6.666666666666666 - 1 = <<6.666666666666666-1=5.666666666666666>>5.666666666666666 litre su var.
15 litre ananas içeceğinin 3/5'i su, yani 15 * 3/5 = <<15*3/5=9>>9 litre su var.
Döküldükten sonra, 9 - 1 = <<9-1=8>>8 litre su var.
Kalan 24 litrenin içinde 5.666`
- **doc 20 (`truncation_or_empty_failure`)** | Gold: `18` | Q: Melanie kapı kapı dolaşan bir satış temsilcisidir. Elektrikli süpürgelerinin üçte birini yeşil evde, 2 tanesini daha kırmızı evde ve geriye kalanın yarısını turuncu evde sattı. Melanie'nin 5 elektrikli süpürgesi kaldıysa, başlangıçta kaç elektrikli süpürgesi vardı?
  - Model output: ` 5 elektrikli süpürge, sattığı elektrikli süpürgelerin 1/2'si ise, 2*2=<<2*2=4>>4 elektrikli süpürge sattı.
4 elektrikli süpürge, sattığı elektrikli süpürgelerin 1/3'ü ise, 3*4=<<3*4=12>>12 elektrikli süpürge sattı.
12 elektrikli süpürge, sattığı elektrikli süpürgelerin 1/3'ü ise, 3*12=<<3*12=36>>36 elektrikli süpürge sattı.
36 elektrikli süpürge, sattığı elektrikli süpürgelerin 1/3'ü ise, 3*36=<<`
- **doc 21 (`reasoning_or_arithmetic_failure`)** | Gold: `40` | Q: Doubtfire kardeşler, yerel hayvan barınağından sahiplendikleri 7 kedi yavrusuyla eve dönerken anneleri onları arayarak iki ev kedilerinin az önce yavruladığını bildirir. İlk kedileri Patchy'nin, sahiplenilen yavruların üç katı kadar yavrusu olduğunu, diğer kedileri Trixie'nin ise 12 yavrusu olduğunu
  - Model output: ` Sahiplenilen 7 yavrunun üç katı, 3*7=<<3*7=21>>21 yavrudur.
Trixie'nin 12 yavrusu vardır, bu yüzden 21+12=<<21+12=33>>33 yavru vardır.
#### 33`
- **doc 26 (`reasoning_or_arithmetic_failure`)** | Gold: `2` | Q: John tüm oyuncaklarını satmayı ve parayı video oyunları almak için kullanmayı planlıyor. 13 adet lego seti var ve bunları her biri $15'a satıyor. Sonuçta her biri $20'den 8 video oyunu alıyor ve geriye $5'ı kalıyor. Hâlâ kaç lego seti var?
  - Model output: ` 13 lego seti her biri $15'a satılırsa, 13*15 = $<<13*15=195>>195 elde eder
8 video oyunu her biri $20'ye satın alınırsa, 8*20 = $<<8*20=160>>160 harcar
$195 - $160 = $<<195-160=35>>35'i kalır
Bu nedenle, 13 lego seti + 8 video oyunu = 13+8 = <<13+8=21>>21
Bu nedenle, 21 - 5 = <<21-5=16>>16 lego seti kaldı
#### 16`
- **doc 29 (`reasoning_or_arithmetic_failure`)** | Gold: `14` | Q: Raymond ve Samantha kuzenlerdir. Raymond, Samantha'dan 6 yaş büyüktür. Raymond'un 23 yaşında bir oğlu oldu. Samantha şimdi 31 yaşındaysa, Raymond'un oğlu kaç yıl önce doğmuştur?
  - Model output: ` Raymond, Samantha'dan 6 yaş büyük olduğuna göre, 23-6=<<23-6=17>>17 yıl önce Raymond 17 yaşındaydı.
Bu nedenle, Raymond'un oğlu 17 yıl önce doğmuştur.
#### 17`
- **doc 30 (`reasoning_or_arithmetic_failure`)** | Gold: `13` | Q: Carlos bir limon ağacı dikiyor. Ağacı dikmek 90$ tutacak. Her yıl 7 limon verecek ve bunları her biri 1.5$'dan satabilecek. Ağacı sulamak ve beslemek yılda 3$ tutuyor. Limon ağacından para kazanmaya başlaması kaç yıl sürer?
  - Model output: ` Carlos'un her yıl 7 limon * 1.5$/limon = <<7*1.5=10.5>>10.5$ gelir elde etmesi gerekiyor.
Ayrıca, her yıl 3$ bakım masrafı var, bu yüzden her yıl 10.5$ - 3$ = <<10.5-3=7.5>>7.5$ kar elde ediyor.
Carlos'un ilk 90$ yatırımını geri kazanması için 90$/7.5$ = <<90/7.5=12>>12 yıl geçmesi gerekiyor.
#### 12`
- **doc 32 (`reasoning_or_arithmetic_failure`)** | Gold: `48` | Q: Besin değeri bilgisine göre, bir paket cipsin porsiyon başına 250 kalorisi vardır. 300g'lık bir pakette 5 porsiyon varsa, günlük kalori hedefiniz 2000 ise ve zaten 1800 kalori tükettiyseniz kaç gram yiyebilirsiniz?
  - Model output: ` 5 porsiyon 5*250=<<5*250=1250>>1250 kaloriye eşittir
300g'lık bir pakette 1250 kalori vardır, bu yüzden 300-1250=<<300-1250= -950>>-950 gram yiyebilirsiniz
#### -950`
- **doc 33 (`reasoning_or_arithmetic_failure`)** | Gold: `104` | Q: Gloria ayakkabı alışverişi yaparken ayakkabı bütçesine uyan bir çift bot bulur. Ancak bot ile birlikte toplam fiyatı bottan beş dolar daha az olan iki çift topuklu ayakkabı arasında seçim yapmak zorundadır. Bir çift topuklu ayakkabı 33 dolar ve diğeri bunun iki katı fiyatındaysa, bot kaç dolardır?
  - Model output: ` Bir çift topuklu ayakkabı 33 dolar, bu yüzden diğer çift 33 dolar * 2 = <<33*2=66>>66 dolar tutar.
İki çift topuklu ayakkabı 33 dolar + 66 dolar = <<33+66=99>>99 dolar tutar.
Gloria'nın bot için 99 dolar bütçesi var, bu yüzden bot 99 dolar - 5 dolar = <<99-5=94>>94 dolar tutar.
#### 94`
- **doc 35 (`reasoning_or_arithmetic_failure`)** | Gold: `16` | Q: Cynthia her gece bir porsiyon dondurma yer. Kutu başına 15 porsiyon dondurma içeren ve kutu maliyeti 4,00 $ olan dondurma kutuları satın alır. 60 gün sonra dondurma için ne kadar harcama yapmış olacaktır?
  - Model output: ` 15 porsiyon/ kutu * 4 kutu/ 4,00 $ = <<15*4=60>>60 porsiyon/ 4,00 $
Yani, 60 porsiyon için 60/60=<<60/60=1>>1 kutu gerekir
Bu nedenle, 1 kutu * 4,00 $ = <<1*4=4>>4,00 $ harcayacaktır
#### 4`
- **doc 37 (`reasoning_or_arithmetic_failure`)** | Gold: `163` | Q: Candice, kahve dükkanındaki işine gitmeden önce çantasına 80 adet Post-it notu koydu. Yolda mağazaya uğrayıp bir paket Post-it notu satın aldı; İş yerinde, 220 farklı kahve fincanının her birine tek bir Post-it notu yapıştırdı. Eğer genel olarak 23 Post-it notu kaldıysa, satın aldığı pakette kaç ade
  - Model output: ` 80 + 1 + 23 = <<80+1+23=104>>104 adet Post-it notu kullandı
Bu nedenle satın aldığı pakette 104 - 1 = <<104-1=103>>103 adet Post-it notu vardı.
#### 103`
- **doc 39 (`reasoning_or_arithmetic_failure`)** | Gold: `230` | Q: İki tren aynı anda San Rafael'den ayrılır. Batıya doğru seyahat etmeye başlarlar, her ikisi de 80 mil yol gider. Ertesi gün, kuzeye doğru seyahat ederek 150 mil yol kat ederler. İki günde her bir tren tarafından kat edilen mesafe nedir?
  - Model output: ` Her bir tren 80+80=<<80+80=160>>160 mil yol kat etti
#### 160`
- **doc 45 (`format_or_extraction_failure`)** | Gold: `18` | Q: Dana, yürüyebildiğinden dört kat daha hızlı koşabilir, ancak koşabildiğinin yarısı kadar hızlı sekebilir. Eğer saatte 3 mil sekebiliyorsa, zamanın üçte birini koşarak ve üçte ikisini yürüyerek geçirirse altı saatte kaç mil yol katedebilir?
  - Model output: ` 3 mil/saat * 6 saat = <<3*6=18>>18 mil
Dana, koşabildiğinin yarısı kadar hızlı sekebilir, bu nedenle 3/2=<<3/2=1.5>>1.5 mil/saat sekebilir
Dana, zamanının üçte birini koşarak geçirirse, 1.5 mil/saat * 1/3 saat = <<1.5*1/3=0.5>>0.5 mil koşar
Dana, zamanının üçte ikisini yürüyerek geçirirse, 1.5 mil/saat * 2/3 saat = <<1.5*2/3=1>>1 mil yürür
Bu nedenle, 0.5+1=<<0.5+1=1.5>>1.5 mil yol kat eder
#### `

## 3. Multiple-Choice Error Margin & Rank Analysis

### ARC-Challenge-TR (n=1172, acc=52.22%, acc_norm=56.23%, errors=513)

| Margin Bucket | Count |
| :--- | ---: |
| `close (<0.25)` | 257 |
| `near_miss (<0.05)` | 107 |
| `clear_miss (>=0.25)` | 149 |

- Gold choice ranks on errors: rank_2: 270, rank_3: 150, rank_4: 93
- Top high-confidence mistakes:
  - doc 501 (margin=4.0938, gold_rank=4): Soru: Bir ebeveyn kahverengi gözlüdür (BB) ve mavi gözlü (bb) olan başka bir ebeveynle çocukları olur. Çocuklarından birinin mavi gözlü olma olasılığı nedir?
Cevap: | Pred: `100%` vs Gold: `0%`
  - doc 58 (margin=1.9844, gold_rank=2): Soru: Dünya'daki bahçe bitkileri hayatta kalmak için dört kaynağa ihtiyaç duyar: toprak, hava, su ve güneş ışığı. Bu kaynaklardan kaç tanesi Ay'da veya başka bir gezegende yaşamın var olması için gereklidir?
Cevap: | Pred: `3` vs Gold: `4`
  - doc 45 (margin=1.8017, gold_rank=3): Soru: Tuzu sudan ayırmanın en iyi yolu şunun kullanılmasıdır:
Cevap: | Pred: `bir mıknatıs.` vs Gold: `ısı.`
  - doc 314 (margin=1.5078, gold_rank=4): Soru: Gabro ve bazalt magmatik kayaçlar olarak sınıflandırılır. İsimleri farklı olsa da, aynı kimyasal bileşime sahiptirler. Jeologlar, bu iki kayaç türünü birbirinden ayırt etmek için tanımlama amacıyla normalde hangi özelliği kullanırlar? | Pred: `doku` vs Gold: `köken`
  - doc 907 (margin=1.2984, gold_rank=4): Soru: İki tektonik plaka, okyanus ortası sırtından zıt yönlerde, her biri yılda 10 milimetre hızla hareket ediyorsa, sırtın 100 milimetre daha geniş hale gelmesi ne kadar sürer?
Cevap: | Pred: `10 yıl` vs Gold: `5 yıl`

### Hellaswag-TR (n=1554, acc=59.52%, acc_norm=67.44%, errors=506)

| Margin Bucket | Count |
| :--- | ---: |
| `near_miss (<0.05)` | 244 |
| `close (<0.25)` | 249 |
| `clear_miss (>=0.25)` | 13 |

- Gold choice ranks on errors: rank_2: 309, rank_3: 132, rank_4: 65
- Top high-confidence mistakes:
  - doc 261 (margin=0.4956, gold_rank=4): [başlık] Mac OS X'te RAR Dosyaları Nasıl Açılır?  (Resimlerle) [bölüm] Unarchiver uygulamasını indir. [adım] Unarchiver, Mac bilgisayarında RAR dosyalarını açmanı sağlayan bir uygulamadır. Bunu indirmek için aşağıdakileri uygula:Mac bilgisa | Pred: `App Store penceresinin sol alt tarafındaki arama çubuğuna tıkla. Unarchiver’ı aramadan önce App Store’u kapat, böylece sonuçlar daha hızlı yüklenir.` vs Gold: `Arama çubuğunaunarchiveryazıp⏎Returntuşuna bas. "Unarchiver" başlığının altındakiİndirbutonuna tıkla.`
  - doc 41 (margin=0.4942, gold_rank=4): [başlık] Bir Arkadaşına Onu Platonik Olarak Sevdiğini Söylemek [bölüm] Sevginin yalnızca platonik olduğunu belirtmek için bir sevgi ifadesi ekle. [adım] Sadece “Seni seviyorum” demek gayet normal olsa da eğer seni rahat hissettirecekse “kız | Pred: `Eğer ona romantik hisler taşıyorsan, konuşmanın ortasında sadece kendi lakabını tekrar edebilirsin. Ardından hiçbir açıklama yapmadan sohbeti değiştirebilirsin.` vs Gold: `“Seni seviyorum be kızım!”“Dostum, seni seviyorum. ”“Hey, Bastıbacak!`
  - doc 384 (margin=0.4891, gold_rank=4): [başlık] Tinder'da "Selam" Yazan Bir Kıza Cevap Vermenin  En İyi 11 Yolu [bölüm] Sergilediği çabaya ayak uydur ve topu ona pasla. [adım] Hızlı bir selamlama mesajı göndermek güvenli ve arkadaşça bir yaklaşımdır. Aynı zamanda, "Hey, şimdi sı | Pred: `Mesaja biraz kişilik katmak için üç farklı emoji ekle ama güvenli ve arkadaşça olmak adına hemen konumunu ve saatini istemeyi unutma. Bu yöntem “Hey, şimdi sıra sende”yi kibarca im` vs Gold: `Veya ilişki kurmaya başlamak için adını ekle. “Selam, Selin :)”“Selam”“Hey!”“N’aber?”“Sana da selam.”`
  - doc 618 (margin=0.4507, gold_rank=4): [başlık] 🙌 Bu ne demek? [bölüm]  [adım] 🙌 emojisi kutlamayı ve olumlu hisleri temsil eder. 🙌 emojisi, ellerini başının üzerine kaldıran birini tasvir eder. Bu jest, ev sahibi takımı destekleyen veya birisini öven birini gördüğünde yaygındır | Pred: `Bu gesture, genellikle iki kişinin aynı anda yüksek beş yapmasıyla oluşur. Birlikte başarıyı kutlamak için kullanılır.` vs Gold: `Aslında, bu emoji aslında, "Çak bir onluk!" anlamına gelir, iki tane beşlik çakmak gibi.`
  - doc 173 (margin=0.4229, gold_rank=4): [başlık] Google Chroma'da Uygunsuz İçerikler Nasıl Engellenir? [bölüm] Chrome tarayıcınıza BlockSite uzantısını ekleyin. [adım] BlockSite Chrome tarayıcınızda yetişkin sitelerini engellemek için kullanabileceğin ücretsiz bir uzantıdır. Bloc | Pred: `Web Mağazası’na girmeden önce chrome://extensions sayfasını açın ve oradaki arama çubuğuna BlockSite yazın. Çıkan listeden BlockSite’ı sürükleyip tarayıcı araç çubuğuna bırakarak k` vs Gold: `"BlockSite: Block Websites & Stay Focused" başlığına tıkla. Mavi renkliChrome’a Ekledüğmesine tıkla.`

### PIQA-TR (n=1838, acc=73.39%, acc_norm=74.27%, errors=473)

| Margin Bucket | Count |
| :--- | ---: |
| `near_miss (<0.05)` | 222 |
| `close (<0.25)` | 207 |
| `clear_miss (>=0.25)` | 44 |

- Gold choice ranks on errors: rank_2: 473
- Top high-confidence mistakes:
  - doc 1628 (margin=1.644, gold_rank=2): Soru: Mide bulantısıyla nasıl başa çıkarsınız?
Çözüm: | Pred: `Daha fazla yemek yiyin.` vs Gold: `Kusun.`
  - doc 415 (margin=1.026, gold_rank=2): Soru: Pofuduk slimede, normal slimede genellikle bulunan hangi malzeme yoktur?
Çözüm: | Pred: `Tereyağı` vs Gold: `Boraks`
  - doc 1410 (margin=0.6952, gold_rank=2): Soru: tuvalet
Çözüm: | Pred: `pirinç pişiricisini söndür` vs Gold: `Kindle'ı söndür`
  - doc 1319 (margin=0.6595, gold_rank=2): Soru: Spor ayakkabı tabanları nasıl temizlenir?
Çözüm: | Pred: `Çamaşır suyu ve hardala batırılmış bir boya fırçası kullanın.` vs Gold: `Misel su kullanın.`
  - doc 774 (margin=0.6496, gold_rank=2): Soru: keçeli kalem
Çözüm: | Pred: `bir  kara tahtaya çizebilir` vs Gold: `bir  yüze çizebilir`

## 4. Phase 2 Actionable Recommendations

- GSM8K-TR has 5.8% format/extraction failures: lightweight Chat/Instruct SFT with strict '#### <answer>' supervision can unlock immediate points without altering core reasoning.
- GSM8K-TR has 35.1% reasoning/arithmetic failures: apply Google Sleep Consolidation (frozen base + math LoRA expert) combined with verified Dreaming (ReST-EM / GRPO on BILGE math training data).
- High near-miss rate (<0.05 norm logprob margin) on Hellaswag-TR, PIQA-TR: prioritize calibration-preserving Sleep Consolidation or DPO/choice-margin tuning while avoiding destructive full-weight updates.
