# BILGEM-AI Turkish Benchmark Diagnostics Report

## 1. Score Comparison vs Published `Bilge-9B-base`

| Benchmark | Metric | Reproduced | Bilge-9B-base (Official) | Delta |
| :--- | :--- | ---: | ---: | ---: |
| ARC-Challenge-TR | `acc_norm,none` | 52.82 | 54.35 | -1.53 |
| GSM8K-TR | `exact_match,strict-match` | 57.92 | 51.48 | +6.44 |
| Hellaswag-TR | `acc_norm,none` | 66.60 | 58.40 | +8.20 |
| PIQA-TR | `acc_norm,none` | 73.39 | 72.91 | +0.48 |
| **Average (4 tasks)** | - | **62.68** | **59.29** | **+3.39** |

## 2. GSM8K-TR Error Anatomy

Total evaluated samples: **1319**

| Error Bucket | Count | Share (%) |
| :--- | ---: | ---: |
| `correct_strict` | 764 | 57.92% |
| `reasoning_or_arithmetic_failure` | 453 | 34.34% |
| `format_or_extraction_failure` | 78 | 5.91% |
| `truncation_or_empty_failure` | 24 | 1.82% |

### Accuracy by Solution Step Count

| Step Bucket | Correct / Total | Accuracy (%) |
| :--- | ---: | ---: |
| `6plus_steps` | 47 / 150 | 31.33% |
| `1_3_steps` | 488 / 697 | 70.01% |
| `4_5_steps` | 229 / 472 | 48.52% |

### Accuracy by Question Length

| Length Bucket | Correct / Total | Accuracy (%) |
| :--- | ---: | ---: |
| `<30_words` | 348 / 494 | 70.45% |
| `30_60_words` | 395 / 745 | 53.02% |
| `>60_words` | 21 / 80 | 26.25% |

### Sample Failures (up to 15)

- **doc 5 (`reasoning_or_arithmetic_failure`)** | Gold: `294` | Q: Lloyd'un bir yumurta çiftliği var. Tavukları günde 252 yumurta üretiyor ve o bu yumurtaları düzinesini 2 dolardan satıyor. Lloyd yumurtalardan haftada ne kadar kazanır?
  - Model output: ` 252 yumurta / 12 = <<252/12=21>>21 düzine yumurta
21 düzine * $2 = $<<21*2=42>>42
Bu nedenle Lloyd haftada 42 dolar kazanır.
#### 42`
- **doc 6 (`reasoning_or_arithmetic_failure`)** | Gold: `243` | Q: Mishka 3 çift şort, 3 çift pantolon ve 3 çift ayakkabı satın aldı. Bir çift şortun maliyeti $16.50. Bir çift pantolonun maliyeti $22.50 ve bir çift ayakkabının maliyeti $42. Mishka tüm giyim eşyaları için toplam kaç dolar harcadı?
  - Model output: ` 3 çift şortun maliyeti: 3 * $16.50 = <<3*16.50=49.50>>$49.50
3 çift pantolonun maliyeti: 3 * $22.50 = <<3*22.50=67.50>>$67.50
3 çift ayakkabının maliyeti: 3 * $42 = <<3*42=126>>$126
Tüm giyim eşyaları için toplam maliyet: $49.50 + $67.50 + $126 = <<$49.50+$67.50+$126=255.00>>$255.00
#### 255`
- **doc 19 (`format_or_extraction_failure`)** | Gold: `15` | Q: Üçte ikisi su olan 10 litre portakal içeceğim var ve bunu beşte üçü su olan 15 litre ananas içeceğine eklemek istiyorum. Ancak dökerken, portakal içeceğinin bir litresini döküyorum. Kalan 24 litrenin içinde ne kadar su vardır?
  - Model output: ` 10 litre portakal içeceğinin üçte ikisi su, yani 10 * 2/3 = <<10*2/3=6.666666666666666>>6.666666666666666 litre su var.
Döküldükten sonra, 6.666666666666666 - 1 = <<6.666666666666666-1=5.666666666666666>>5.666666666666666 litre su var.
15 litre ananas içeceğinin beşte üçü su, yani 15 * 3/5 = <<15*3/5=9>>9 litre su var.
Bu nedenle, 5.666666666666666 + 9 = <<5.666666666666666+9=14.666666666666666>>`
- **doc 20 (`truncation_or_empty_failure`)** | Gold: `18` | Q: Melanie kapı kapı dolaşan bir satış temsilcisidir. Elektrikli süpürgelerinin üçte birini yeşil evde, 2 tanesini daha kırmızı evde ve geriye kalanın yarısını turuncu evde sattı. Melanie'nin 5 elektrikli süpürgesi kaldıysa, başlangıçta kaç elektrikli süpürgesi vardı?
  - Model output: ` Yeşil evde satılan elektrikli süpürge sayısı = <<1/3*başlangıçtaki elektrikli süpürge sayısı=1/3*başlangıçtaki elektrikli süpürge sayısı>>başlangıçtaki elektrikli süpürge sayısı/3
Kırmızı evde satılan elektrikli süpürge sayısı = 2
Geriye kalan elektrikli süpürge sayısı = <<başlangıçtaki elektrikli süpürge sayısı - (başlangıçtaki elektrikli süpürge sayısı/3) - 2=2/3*başlangıçtaki elektrikli süpürg`
- **doc 26 (`reasoning_or_arithmetic_failure`)** | Gold: `2` | Q: John tüm oyuncaklarını satmayı ve parayı video oyunları almak için kullanmayı planlıyor. 13 adet lego seti var ve bunları her biri $15'a satıyor. Sonuçta her biri $20'den 8 video oyunu alıyor ve geriye $5'ı kalıyor. Hâlâ kaç lego seti var?
  - Model output: ` 13 lego seti her biri $15'a satılırsa, 13*15 = $<<13*15=195>>195 elde eder
8 video oyunu her biri $20'ye satın alınırsa, 8*20 = $<<8*20=160>>160 harcar
$195 - $160 = $<<195-160=35>>35'i kalır
Bu nedenle, 13 lego seti ve 8 video oyunu aldıktan sonra 13+8 = <<13+8=21>>21 oyuncağı var
Bu nedenle, 21-35 = <<21-35= -14>>-14 lego seti var
#### -14`
- **doc 27 (`format_or_extraction_failure`)** | Gold: `20` | Q: Charlie balmumu mumlar satmak istiyor. Her bir pound balmumu için 10 adet konik mum yapabiliyor. Bir pound balmumu ve fitillerin malzeme maliyeti $10.00. Her bir mumu $2.00'a satarsa, 20 mum yapıp sattığında net kârı ne kadar olur?
  - Model output: ` 20 mum yapmak için 2 pound balmumu gerekir, bu da 2 * $10.00 = $20.00 malzeme maliyeti demektir.
20 mumun her biri $2.00'a satılırsa, 20 * $2.00 = $40.00 gelir elde edilir.
Bu nedenle, 20 mum yapıp sattığında net kârı $40.00 - $20.00 = $20.00 olur.
#### $20.00`
- **doc 30 (`reasoning_or_arithmetic_failure`)** | Gold: `13` | Q: Carlos bir limon ağacı dikiyor. Ağacı dikmek 90$ tutacak. Her yıl 7 limon verecek ve bunları her biri 1.5$'dan satabilecek. Ağacı sulamak ve beslemek yılda 3$ tutuyor. Limon ağacından para kazanmaya başlaması kaç yıl sürer?
  - Model output: ` Carlos'un ağacı dikmek için 90$ ödemesi gerekiyor, bu yüzden ilk yıl 90$ - 3$ = $<<90-3=87>>87$ kar elde ediyor.
Carlos her yıl 7 limon satıyor, bu yüzden 7*1.5$ = $<<7*1.5=10.5>>10.5$ kazanıyor.
Bu nedenle, Carlos'un her yıl 87$ + 10.5$ = $<<87+10.5=97.5>>97.5$ kar elde etmesi gerekiyor.
97.5$ kar elde etmek için 1 yıl daha gerekiyor, bu yüzden Carlos'un limon ağacından para kazanmaya başlaması `
- **doc 32 (`reasoning_or_arithmetic_failure`)** | Gold: `48` | Q: Besin değeri bilgisine göre, bir paket cipsin porsiyon başına 250 kalorisi vardır. 300g'lık bir pakette 5 porsiyon varsa, günlük kalori hedefiniz 2000 ise ve zaten 1800 kalori tükettiyseniz kaç gram yiyebilirsiniz?
  - Model output: ` 5 porsiyon 5*250=<<5*250=1250>>1250 kalori eder
300g'lık bir pakette 1250 kalori vardır, bu yüzden 300-1250=<<300-1250= -950>>-950 kalori yiyebilirsiniz
-950/250=<<-950/250= -3.8>>-3.8 porsiyon
-3.8*300=<<-3.8*300= -1140>>-1140g yiyebilirsiniz
-1140+1800=<<-1140+1800=660>>660 kalori yiyebilirsiniz
660/250=<<660/250=2.64>>2.64 porsiyon
2.64*300=<<2.64*300= 792>>792g yiyebilirsiniz
#### 792`
- **doc 33 (`reasoning_or_arithmetic_failure`)** | Gold: `104` | Q: Gloria ayakkabı alışverişi yaparken ayakkabı bütçesine uyan bir çift bot bulur. Ancak bot ile birlikte toplam fiyatı bottan beş dolar daha az olan iki çift topuklu ayakkabı arasında seçim yapmak zorundadır. Bir çift topuklu ayakkabı 33 dolar ve diğeri bunun iki katı fiyatındaysa, bot kaç dolardır?
  - Model output: ` Bir çift topuklu ayakkabı 33 dolar ise, diğer çift topuklu ayakkabı 33 dolar * 2 = <<33*2=66>>66 dolar tutar.
Botun fiyatı, topuklu ayakkabıların toplam fiyatından 5 dolar daha azdır, bu yüzden bot 66 dolar - 5 dolar = <<66-5=61>>61 dolar tutar.
#### 61`
- **doc 37 (`reasoning_or_arithmetic_failure`)** | Gold: `163` | Q: Candice, kahve dükkanındaki işine gitmeden önce çantasına 80 adet Post-it notu koydu. Yolda mağazaya uğrayıp bir paket Post-it notu satın aldı; İş yerinde, 220 farklı kahve fincanının her birine tek bir Post-it notu yapıştırdı. Eğer genel olarak 23 Post-it notu kaldıysa, satın aldığı pakette kaç ade
  - Model output: ` 80 + 1 + 23 = <<80+1+23=104>>104 adet Post-it notu kullandı
Bu nedenle satın aldığı pakette 104 - 1 = <<104-1=103>>103 adet Post-it notu vardı.
#### 103`
- **doc 39 (`reasoning_or_arithmetic_failure`)** | Gold: `230` | Q: İki tren aynı anda San Rafael'den ayrılır. Batıya doğru seyahat etmeye başlarlar, her ikisi de 80 mil yol gider. Ertesi gün, kuzeye doğru seyahat ederek 150 mil yol kat ederler. İki günde her bir tren tarafından kat edilen mesafe nedir?
  - Model output: ` Her bir tren 80+80=<<80+80=160>>160 mil yol kat etti
#### 160`
- **doc 41 (`reasoning_or_arithmetic_failure`)** | Gold: `2` | Q: Marie, 12$ tutarında bir tavuk yemeği, her biri 3$ tutarında 5 paket süt, her biri 1,50$ tutarında 4 elma ve birkaç kutu pizza sipariş etti. Marie toplam 50$ ödedi. Her bir kutu pizza 8,50$ tutuyorsa, Marie kaç kutu pizza sipariş etmiştir?
  - Model output: ` Marie'nin sipariş ettiği diğer yiyeceklerin maliyeti: 5*3$ = <<5*3=15>>15$ + 4*1,50$ = <<4*1,50=6>>6$ = <<15+6=21>>21$ olacaktır.
Pizza için ödediği miktar: 50$ - 21$ = <<50-21=29>>29$ olacaktır.
Her bir kutu pizza 8,50$ tutuyorsa, Marie'nin sipariş ettiği kutu sayısı: 29$ / 8,50$ = <<29/8,5=3,4>>3,4 olacaktır.
Pizza kutularının kesirli bir kısmı olamayacağından, Marie 3 kutu pizza sipariş etmişt`
- **doc 45 (`reasoning_or_arithmetic_failure`)** | Gold: `18` | Q: Dana, yürüyebildiğinden dört kat daha hızlı koşabilir, ancak koşabildiğinin yarısı kadar hızlı sekebilir. Eğer saatte 3 mil sekebiliyorsa, zamanın üçte birini koşarak ve üçte ikisini yürüyerek geçirirse altı saatte kaç mil yol katedebilir?
  - Model output: ` 3 mil/saat * 1/2 = 1.5 mil/saat koşabilir
3 mil/saat * 4 = 12 mil/saat yürüyebilir
1.5 mil/saat * 1/3 = 0.5 mil/saat koşarak
1.5 mil/saat * 2/3 = 1 mil/saat yürüyerek
0.5 mil/saat * 2 = 1 mil/saat koşarak
1 mil/saat * 1/3 = 0.33 mil/saat yürüyerek
0.5 mil/saat * 2 = 1 mil/saat koşarak
1 mil/saat * 1/3 = 0.33 mil/saat yürüyerek
0.5 mil/saat * 2 = 1 mil/saat koşarak
1 mil/saat * 1/3 = 0.33 mil/saat`
- **doc 46 (`reasoning_or_arithmetic_failure`)** | Gold: `595` | Q: Bir hazine avcısı, değerli taşlarla dolu gömülü bir hazine sandığı buldu. Sandıkta 175 elmas, elmaslardan 35 daha az yakut ve yakutların iki katı kadar zümrüt vardı. Sandıkta toplam kaç değerli taş vardı?
  - Model output: ` Sandıkta 175 elmas vardı
Yakut sayısı, 175 - 35 = <<175-35=140>>140 idi
Zümrüt sayısı, 140 * 2 = <<140*2=280>>280 idi
Toplam değerli taş sayısı, 175 + 140 + 280 = <<175+140+280=585>>585 idi
#### 585`
- **doc 48 (`format_or_extraction_failure`)** | Gold: `125` | Q: Bir tüccar, 2 satın alma planı arasında bir seçim yapmak istiyor: 5.000 $ değerinde mücevherat veya 8.000 $ değerinde elektronik cihazlar. Mali danışmanı, mücevherat piyasasının aynı ay içinde %2,5 artacağını, elektronik cihazlar piyasasının ise %1,2 yükseleceğini tahmin ediyor. Tüccar bu ayın sonun
  - Model output: ` Mücevherat piyasası %2,5 artarsa, 5.000$ * 0,025 = $<<5000*0.025=125>>125$ kâr elde eder.
Elektronik cihazlar piyasası %1,2 artarsa, 8.000$ * 0,012 = $<<8000*0.012=96>>96$ kâr elde eder.
Bu ayki toplam kâr $125+96 = <<125+96=221>>221$ olur.
#### 221`

## 3. Multiple-Choice Error Margin & Rank Analysis

### ARC-Challenge-TR (n=1172, acc=47.61%, acc_norm=52.82%, errors=553)

| Margin Bucket | Count |
| :--- | ---: |
| `clear_miss (>=0.25)` | 166 |
| `close (<0.25)` | 271 |
| `near_miss (<0.05)` | 116 |

- Gold choice ranks on errors: rank_2: 269, rank_3: 164, rank_4: 120
- Top high-confidence mistakes:
  - doc 501 (margin=4.4062, gold_rank=4): Soru: Bir ebeveyn kahverengi gözlüdür (BB) ve mavi gözlü (bb) olan başka bir ebeveynle çocukları olur. Çocuklarından birinin mavi gözlü olma olasılığı nedir?
Cevap: | Pred: `100%` vs Gold: `0%`
  - doc 205 (margin=2.0938, gold_rank=4): Soru: Genç bir okyanus hayvanının iki ebeveyni var. Ebeveynlerin her birinin sekiz kolu var. Genç hayvanın büyük olasılıkla kaç kolu vardır?
Cevap: | Pred: `16` vs Gold: `8`
  - doc 45 (margin=2.0276, gold_rank=3): Soru: Tuzu sudan ayırmanın en iyi yolu şunun kullanılmasıdır:
Cevap: | Pred: `bir mıknatıs.` vs Gold: `ısı.`
  - doc 58 (margin=2.0, gold_rank=4): Soru: Dünya'daki bahçe bitkileri hayatta kalmak için dört kaynağa ihtiyaç duyar: toprak, hava, su ve güneş ışığı. Bu kaynaklardan kaç tanesi Ay'da veya başka bir gezegende yaşamın var olması için gereklidir?
Cevap: | Pred: `3` vs Gold: `4`
  - doc 314 (margin=1.4617, gold_rank=4): Soru: Gabro ve bazalt magmatik kayaçlar olarak sınıflandırılır. İsimleri farklı olsa da, aynı kimyasal bileşime sahiptirler. Jeologlar, bu iki kayaç türünü birbirinden ayırt etmek için tanımlama amacıyla normalde hangi özelliği kullanırlar? | Pred: `doku` vs Gold: `köken`

### Hellaswag-TR (n=1554, acc=59.20%, acc_norm=66.60%, errors=519)

| Margin Bucket | Count |
| :--- | ---: |
| `close (<0.25)` | 256 |
| `near_miss (<0.05)` | 250 |
| `clear_miss (>=0.25)` | 13 |

- Gold choice ranks on errors: rank_2: 313, rank_3: 138, rank_4: 68
- Top high-confidence mistakes:
  - doc 261 (margin=0.5173, gold_rank=4): [başlık] Mac OS X'te RAR Dosyaları Nasıl Açılır?  (Resimlerle) [bölüm] Unarchiver uygulamasını indir. [adım] Unarchiver, Mac bilgisayarında RAR dosyalarını açmanı sağlayan bir uygulamadır. Bunu indirmek için aşağıdakileri uygula:Mac bilgisa | Pred: `App Store penceresinin sol alt tarafındaki arama çubuğuna tıkla. Unarchiver’ı aramadan önce App Store’u kapat, böylece sonuçlar daha hızlı yüklenir.` vs Gold: `Arama çubuğunaunarchiveryazıp⏎Returntuşuna bas. "Unarchiver" başlığının altındakiİndirbutonuna tıkla.`
  - doc 384 (margin=0.5077, gold_rank=4): [başlık] Tinder'da "Selam" Yazan Bir Kıza Cevap Vermenin  En İyi 11 Yolu [bölüm] Sergilediği çabaya ayak uydur ve topu ona pasla. [adım] Hızlı bir selamlama mesajı göndermek güvenli ve arkadaşça bir yaklaşımdır. Aynı zamanda, "Hey, şimdi sı | Pred: `Mesaja biraz kişilik katmak için üç farklı emoji ekle ama güvenli ve arkadaşça olmak adına hemen konumunu ve saatini istemeyi unutma. Bu yöntem “Hey, şimdi sıra sende”yi kibarca im` vs Gold: `Veya ilişki kurmaya başlamak için adını ekle. “Selam, Selin :)”“Selam”“Hey!”“N’aber?”“Sana da selam.”`
  - doc 41 (margin=0.4942, gold_rank=4): [başlık] Bir Arkadaşına Onu Platonik Olarak Sevdiğini Söylemek [bölüm] Sevginin yalnızca platonik olduğunu belirtmek için bir sevgi ifadesi ekle. [adım] Sadece “Seni seviyorum” demek gayet normal olsa da eğer seni rahat hissettirecekse “kız | Pred: `Eğer ona romantik hisler taşıyorsan, konuşmanın ortasında sadece kendi lakabını tekrar edebilirsin. Ardından hiçbir açıklama yapmadan sohbeti değiştirebilirsin.` vs Gold: `“Seni seviyorum be kızım!”“Dostum, seni seviyorum. ”“Hey, Bastıbacak!`
  - doc 618 (margin=0.4648, gold_rank=4): [başlık] 🙌 Bu ne demek? [bölüm]  [adım] 🙌 emojisi kutlamayı ve olumlu hisleri temsil eder. 🙌 emojisi, ellerini başının üzerine kaldıran birini tasvir eder. Bu jest, ev sahibi takımı destekleyen veya birisini öven birini gördüğünde yaygındır | Pred: `Bu gesture, genellikle iki kişinin aynı anda yüksek beş yapmasıyla oluşur. Birlikte başarıyı kutlamak için kullanılır.` vs Gold: `Aslında, bu emoji aslında, "Çak bir onluk!" anlamına gelir, iki tane beşlik çakmak gibi.`
  - doc 173 (margin=0.443, gold_rank=4): [başlık] Google Chroma'da Uygunsuz İçerikler Nasıl Engellenir? [bölüm] Chrome tarayıcınıza BlockSite uzantısını ekleyin. [adım] BlockSite Chrome tarayıcınızda yetişkin sitelerini engellemek için kullanabileceğin ücretsiz bir uzantıdır. Bloc | Pred: `Web Mağazası’na girmeden önce chrome://extensions sayfasını açın ve oradaki arama çubuğuna BlockSite yazın. Çıkan listeden BlockSite’ı sürükleyip tarayıcı araç çubuğuna bırakarak k` vs Gold: `"BlockSite: Block Websites & Stay Focused" başlığına tıkla. Mavi renkliChrome’a Ekledüğmesine tıkla.`

### PIQA-TR (n=1838, acc=72.52%, acc_norm=73.39%, errors=489)

| Margin Bucket | Count |
| :--- | ---: |
| `close (<0.25)` | 214 |
| `near_miss (<0.05)` | 229 |
| `clear_miss (>=0.25)` | 46 |

- Gold choice ranks on errors: rank_2: 489
- Top high-confidence mistakes:
  - doc 1628 (margin=1.7355, gold_rank=2): Soru: Mide bulantısıyla nasıl başa çıkarsınız?
Çözüm: | Pred: `Daha fazla yemek yiyin.` vs Gold: `Kusun.`
  - doc 415 (margin=1.1693, gold_rank=2): Soru: Pofuduk slimede, normal slimede genellikle bulunan hangi malzeme yoktur?
Çözüm: | Pred: `Tereyağı` vs Gold: `Boraks`
  - doc 1319 (margin=0.7081, gold_rank=2): Soru: Spor ayakkabı tabanları nasıl temizlenir?
Çözüm: | Pred: `Çamaşır suyu ve hardala batırılmış bir boya fırçası kullanın.` vs Gold: `Misel su kullanın.`
  - doc 774 (margin=0.6598, gold_rank=2): Soru: keçeli kalem
Çözüm: | Pred: `bir  kara tahtaya çizebilir` vs Gold: `bir  yüze çizebilir`
  - doc 1410 (margin=0.6426, gold_rank=2): Soru: tuvalet
Çözüm: | Pred: `pirinç pişiricisini söndür` vs Gold: `Kindle'ı söndür`

## 4. Phase 2 Actionable Recommendations

- GSM8K-TR has 5.9% format/extraction failures: lightweight Chat/Instruct SFT with strict '#### <answer>' supervision can unlock immediate points without altering core reasoning.
- GSM8K-TR has 34.3% reasoning/arithmetic failures: apply Google Sleep Consolidation (frozen base + math LoRA expert) combined with verified Dreaming (ReST-EM / GRPO on BILGE math training data).
- High near-miss rate (<0.05 norm logprob margin) on Hellaswag-TR, PIQA-TR: prioritize calibration-preserving Sleep Consolidation or DPO/choice-margin tuning while avoiding destructive full-weight updates.
