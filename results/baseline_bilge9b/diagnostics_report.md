# BILGEM-AI Turkish Benchmark Diagnostics Report

## 1. Score Comparison vs Published `Bilge-9B-base`

| Benchmark | Metric | Reproduced | Bilge-9B-base (Official) | Delta |
| :--- | :--- | ---: | ---: | ---: |
| ARC-Challenge-TR | `acc_norm,none` | 46.16 | 54.35 | -8.19 |
| GSM8K-TR | `exact_match,strict-match` | 0.00 | 51.48 | -51.48 |
| Hellaswag-TR | `acc_norm,none` | 65.77 | 58.40 | +7.37 |
| PIQA-TR | `acc_norm,none` | 72.20 | 72.91 | -0.71 |
| **Average (4 tasks)** | - | **46.03** | **59.29** | **-13.26** |

## 2. GSM8K-TR Error Anatomy

Total evaluated samples: **1319**

| Error Bucket | Count | Share (%) |
| :--- | ---: | ---: |
| `reasoning_or_arithmetic_failure` | 317 | 24.03% |
| `truncation_or_empty_failure` | 901 | 68.31% |
| `format_or_extraction_failure` | 101 | 7.66% |

### Accuracy by Solution Step Count

| Step Bucket | Correct / Total | Accuracy (%) |
| :--- | ---: | ---: |
| `6plus_steps` | 0 / 150 | 0.00% |
| `1_3_steps` | 0 / 697 | 0.00% |
| `4_5_steps` | 0 / 472 | 0.00% |

### Accuracy by Question Length

| Length Bucket | Correct / Total | Accuracy (%) |
| :--- | ---: | ---: |
| `<30_words` | 0 / 494 | 0.00% |
| `30_60_words` | 0 / 745 | 0.00% |
| `>60_words` | 0 / 80 | 0.00% |

### Sample Failures (up to 15)

- **doc 0 (`reasoning_or_arithmetic_failure`)** | Gold: `70` | Q: Gretchen'in 110 madeni parası vardır. Gümüş paralardan 30 tane daha fazla altın para vardır. Gretchen'in kaç tane altın parası vardır?
  - Model output: ` Altın paraların sayısı gümüş paranın sayısından fazladır,
bu fark olan 'x' olsun; o zaman;
Altın paralar :Gümüş Paralar ::(Gretchens)100+x::<>50+(gümüş)
=> <>(altın)=((150-x)/25)> => ((1200-gold))/75>
Şimdi denklemleri çözelim:
125=(gold)+20 -> gold==105 ---> Bu yanlış!
126-(silver)==40-- silver ==76--
96=x+y --> y=-26-->y doğru değil!`
- **doc 1 (`truncation_or_empty_failure`)** | Gold: `540` | Q: James, haftada 3 kez 3 sprint koşmaya karar verir. Her sprintte 60 metre koşar. Haftada toplam kaç metre koşar?
  - Model output: ` Haftalık koşu gün sayısının (haftada) haftalık koşulan kilometre sayısıyla çarpımı bize cevabı verecektir:
Haftalar X Sprintler Y Koşu Mesafesi Z Toplam Mesafe <$1x<=$>X</>$Yy><==Z==
Bu durumda,
James'in koştuğu hafta içi sayı çarpı o haftaki yaptığı antrenmanların toplamı eşittir onun toplamda kat ettiği mesafeye eşit olacaktır;
Yani burada cevap şu şekilde hesaplanır:<br>
($7)x(5)=35<br/>
### C`
- **doc 2 (`reasoning_or_arithmetic_failure`)** | Gold: `14` | Q: Jean'in 30 lolipopu var. Jean lolipoplardan 2 tanesini yiyor. Kalan lolipoplarla Jean bir torbaya 2 lolipop koyarak paketlemek istiyor. Jean kaç torba doldurabilir?
  - Model output: ` Lolly sayısı / Torba Başına Düşen Sayı * Paketlenen Toplam Sayısı =
Lollipoplar : Torbalara Bölünen lolliepops:
(28)/(5)
=> <((7)(0))> => <<<((((24)/9)*18)+(((16)-19))/11)>>
<== ((32)*(13))*23 > == >>> (((22)-(21)))/(26))
>>> (<===>(29)**(-27)))
>>>> (-33**37)

### Cebirsel İfadeler:

Cümle Tamamlama Soruları İçin İpuçları.

Bir cümle tamamlama sorusu gördüğünüzde ilk yapmanız gereken şey soruyu `
- **doc 3 (`truncation_or_empty_failure`)** | Gold: `8` | Q: Brandon'ın iPhone'u, Ben'in iPhone'unun dört katı yaşındadır. Ben'in iPhone'u, Suzy'nin iPhone'unun iki katı yaşındadır. Eğer Suzy'nin iPhone'u 1 yaşındaysa, Brandon'ın iPhone'u kaç yaşındadır?
  - Model output: ` Öncelikle verilen bilgileri kullanarak denklemleri kuralım:
B=suzys_iphone_age (Suzey's iphone age)
M=bens_iPhoneAge(Ben’s iPhoNe Age) // M is the same as B in this problem so we can use one variable for both of them and call it b or s to represent either person.

b=m*(s/b)

m*b=(bs)/a+b(s/a)=((ms)+sb)/(ab)=(mb+s^0)(ba/m)^(-t)*c/(d-a)-f(a-b-c-d+a-f(b+c+d))-(gcd(f,g,h,i,j,k,l,m,n,o,p,q,r,s,t,u,v,w`
- **doc 4 (`reasoning_or_arithmetic_failure`)** | Gold: `5` | Q: Tom'un gemisi saatte 10 mil hızla yol alabiliyor. Saat 1'den 4'e kadar yelken açıyor. Daha sonra saatte 6 mil hızla geri dönüyor. Geri dönmesi ne kadar sürer?
  - Model output: ` Geminin ilk yolculuğu (saatte) : <(12 –> )>
Gemiyi A noktasından B noktasına hareket ettirin:
A'dan C'ye gitmek<->B'de durmak<
C'yi D ile birleştirirseniz,
D'deki hızın AC mesafesine oranı :
AC mesafesi =
=> AB hızı > BC süresi >
BC süresini bulun =>
AB hızını kullanarak => t=
t=(d)/(r)
Şimdi geminin dönüş yolculuğunu göz önünde bulundurun;
Dönüş yolculuğunda gemi aynı hızda ancak ters yönde seya`
- **doc 5 (`truncation_or_empty_failure`)** | Gold: `294` | Q: Lloyd'un bir yumurta çiftliği var. Tavukları günde 252 yumurta üretiyor ve o bu yumurtaları düzinesini 2 dolardan satıyor. Lloyd yumurtalardan haftada ne kadar kazanır?
  - Model output: ` İlk adım tavukların ürettiği tüm yumurtayı bulmaktır:
Günde üretilen yumurtalar çarpı hafta içindeki günler eşittir <$24/gün*x7gün=$168> haftalık üretim.

Bir sonraki adımda elde edilen sonucu satış fiyatıyla çarparız:

<$/düzina$x12dozen/$x14günde=x\$42/hafta>

Lloyd bundan dolayı ayda yaklaşık \$500 kazanıyor!
###`
- **doc 6 (`reasoning_or_arithmetic_failure`)** | Gold: `243` | Q: Mishka 3 çift şort, 3 çift pantolon ve 3 çift ayakkabı satın aldı. Bir çift şortun maliyeti $16.50. Bir çift pantolonun maliyeti $22.50 ve bir çift ayakkabının maliyeti $42. Mishka tüm giyim eşyaları için toplam kaç dolar harcadı?
  - Model output: ` Şortlar$1x=$<\$12> \$36'ya mal oldu ($13-$9)
Pantolonların fiyatı:$y=x+$ <\$\$) \$
Ayakkabıları$x+y+z=\_\_$ $\$$
Mishkan'ın harcadığı para miktarı:
Şörtleri($z+x)+pantalonlara(x) =
$$(\_+\_) (\__)\_
((\_)) ((____))
### Cevap:

## Soru #7 Cevabı | Cebirsel İfadeler & Denklem Çözümü Öğrenin!

Cümle Tamamlama Soruları Nasıl Çözülür? Bu tür sorular genellikle SAT veya ACT gibi standartlaştırılmış tes`
- **doc 7 (`reasoning_or_arithmetic_failure`)** | Gold: `187` | Q: Bir ahududu çalısının her biri 20 meyveden oluşan 6 salkımı ve çalının geneline dağılmış 67 tekil meyvesi vardır. Toplam kaç tane ahududu vardır?
  - Model output: ` Ahududunun sayısı (her birinde) x <x>60'tır çünkü çalıda altı adet böyle grup bulunmaktadır; yani
<(5)(40)+(7)>70'tir.

Bu problem için doğru cevap şudur:
### Cevap:

Bir "ahudutu"nu tanımlayın - tekili de dahil olmak üzere tüm meyveler olsun;
O halde,
Ahudutları Sayısı =
Salkımlardaki Meyveler +
Tekillerdeki Meyvelere eşittir;

Yani,

Toplam Meyve Sayısını Bulmak İçin Şimdi Sadece Şunu Yapmamız `
- **doc 8 (`truncation_or_empty_failure`)** | Gold: `260` | Q: Toulouse'un, Charleston'ın iki katı kadar koyunu vardır. Charleston'ın, Seattle'ın 4 katı kadar koyunu vardır. Seattle'ın 20 koyunu varsa, Toulouse, Charleston ve Seattle'ın toplam kaç koyunu vardır?
  - Model output: ` İlk olarak her birinin koyunlarını hesaplayın:
Toulouse - (Charleston) * <(Seattle)*<1> => <<<((8)*(9))*(19)=1520>>>19200;
İkinci adımdaki sonucu alın; yani,
Toplamda üç şehrin hayvan sayısının toplamı şudur:

### İlgili Sorular`
- **doc 9 (`truncation_or_empty_failure`)** | Gold: `35` | Q: John 10 köpeğe bakıyor. Her bir köpeğin gezdirilmesi ve ihtiyaçlarının giderilmesi günde .5 saat sürüyor. Köpeklere bakmak için haftada kaç saat harcıyor?
  - Model output: ` Öncelikle köpeklerle ilgilenmek ne zaman bitiyor? Günde yarım gün veya <0.1><bir günün yarısı>. Haftada ise bu (haftanın günleri) çarpı (<günde harcanan süre>) yani ((günler)*(<saat/gün>)) şeklinde ifade edilir; burada günler haftanın günlerini temsil eder.

Haftadaki Gün Sayısı:
Bir hafta içinde yedi tam sayı vardır:

Pazartesi Salı Çarşamba Perşembe Cuma Cumartesi Pazar Toplam Günler =
Toplam S`
- **doc 10 (`truncation_or_empty_failure`)** | Gold: `30` | Q: Richard, 15 katlı bir apartmanda yaşıyor. Her katta 8 daire var ve binanın 3/4'ü dolu. Binadaki toplam boş daire sayısı nedir?
  - Model output: ` Öncelikle binasındaki dairelerin sayısını bulalım:
Katlar x Daireler/Kat =
=> Kat Sayısı (x) Daire Başına Düşen Sayı ((y)) Toplam Birim Sayısını Bulmak İçin Çarpın =>
(katların toplamı)(dairelerin/katların çarpımı)
Şimdi bunu çözelim:

Öncelikle apartmanının tüm dairelerini bulmamız gerekiyor.

Apartmanında y sayıda birim olsun,
O halde apartmanın birimleri şu şekilde olacaktır;
Toplam birimler =`
- **doc 11 (`truncation_or_empty_failure`)** | Gold: `26` | Q: Büyükanne Jones, itfaiyecilerin öğle yemeği için 5 elmalı turta pişirdi. Her turtayı 8 dilime kesti ve beş turtayı, misafirlerin kendi kendilerine servis yapmaları için açık büfe masasına koydu. Akşamın sonunda, misafirler turta dilimlerini alıp yedikten sonra, geriye 14 dilim turta kalmıştı. Misafi
  - Model output: ` Beş bütün pastayı sekiz parçaya kesmek (her biri) bize <(3×6)+(7x0)=21>toplam<24 parça verir>.
Misafirler daha az yedi çünkü sadece dört kişi vardı; bu da onların yediği miktarın şu şekilde olduğu anlamına gelir:
Toplam parçalar
– Kalanlar =
Misafirin aldığı miktar;
Yani,
23 —— >>
22 misafir aldı.

### İlgili Sorular:

• ### Matematikte "of" ne anlama geliyor?

Matematikteki ““ of ”” ifadesi çarp`
- **doc 12 (`truncation_or_empty_failure`)** | Gold: `20` | Q: Her gün, Wendi, sağlıklı kalmalarına yardımcı olmak için her bir tavuğuna tohum, un kurdu ve sebze içeren üç bardak karışık tavuk yemi verir. Tavuklara yemlerini üç ayrı öğünde verir. Sabah, tavuk sürüsüne 15 bardak yem verir. Öğleden sonra, tavuklarına 25 bardak daha yem verir. Wendi'nin sürüsünde 
  - Model output: ` İlk önce sabahki ilk beslemede verilen miktarı (yani tüm sürü) ile ikinci beslemedeki miktar arasındaki farkı hesaplayın:
Sabah : <1>Öğlen :
<12>
Akşam =
<
13>

Şimdi de öğleden sonraki beslenmedeki miktardan önceki akşamdaki beslenme miktarının farkını alın:

Son adımımız şu şekilde olacaktır.

Wikipediadan alınan resim`
- **doc 13 (`truncation_or_empty_failure`)** | Gold: `7` | Q: Claire her sabah kahvaltıda 3 yumurtalı bir omlet yapar. 4 haftada kaç düzine yumurta yiyecek?
  - Model output: ` Bir hafta içinde (haftada yedi kez), o <$6x(14)=84>$<42> yumurtayı yer çünkü:
Bir yılda yaklaşık on ay veya dört haftalık üç setten oluşan altı yılımız olduğuna göre,
O zaman bunu şöyle yazabiliriz;
Claire'in yediği yumurtalar =
Her biri beş buçuk dolar değerinde sekiz yüz yirmi dolarlık yumurtaları vardı; yani,

### İlgili Sorular:

• ### Matematikte "of" kelimesi çarpma mı yoksa bölme mi ifade `
- **doc 14 (`truncation_or_empty_failure`)** | Gold: `3` | Q: Peter bu hafta sinemaya gitmeyi planlıyor. Her zaman 7$'a bir bilet ve 7$'a patlamış mısır alır. Hafta için 42 doları varsa, sinemaya kaç kez gidebilir?
  - Model output: ` Biletlere harcanan para (her biri) : Patlamış Mısırlara Harcanan Para(1): Toplam Harcama:
$<\$21>($\$) <$\$$(\)$ $\$$\$(6)
Toplam harcama \$ \$, o halde gidebileceği sayı :
# of times he can go to the movies =
###`

## 3. Multiple-Choice Error Margin & Rank Analysis

### ARC-Challenge-TR (n=1172, acc=43.77%, acc_norm=46.16%, errors=631)

| Margin Bucket | Count |
| :--- | ---: |
| `clear_miss (>=0.25)` | 236 |
| `close (<0.25)` | 263 |
| `near_miss (<0.05)` | 132 |

- Gold choice ranks on errors: rank_2: 299, rank_3: 192, rank_4: 140
- Top high-confidence mistakes:
  - doc 501 (margin=5.3125, gold_rank=4): Soru: Bir ebeveyn kahverengi gözlüdür (BB) ve mavi gözlü (bb) olan başka bir ebeveynle çocukları olur. Çocuklarından birinin mavi gözlü olma olasılığı nedir?
Cevap: | Pred: `100%` vs Gold: `0%`
  - doc 205 (margin=3.3125, gold_rank=2): Soru: Genç bir okyanus hayvanının iki ebeveyni var. Ebeveynlerin her birinin sekiz kolu var. Genç hayvanın büyük olasılıkla kaç kolu vardır?
Cevap: | Pred: `16` vs Gold: `8`
  - doc 579 (margin=2.4149, gold_rank=4): Soru: Hangi kaynak yenilenebilir?
Cevap: | Pred: `doğal gaz` vs Gold: `su`
  - doc 45 (margin=2.3714, gold_rank=3): Soru: Tuzu sudan ayırmanın en iyi yolu şunun kullanılmasıdır:
Cevap: | Pred: `bir mıknatıs.` vs Gold: `ısı.`
  - doc 1078 (margin=2.3438, gold_rank=4): Soru: Dünya yüzeyinin yaklaşık %71'i suyla kaplıdır. Bunun büyük kısmı tuzlu sudur ve okyanuslarda bulunur. Dünyadaki tatlı suyun büyük kısmı nerede bulunur?
Cevap: | Pred: `nehirler` vs Gold: `buz`

### Hellaswag-TR (n=1554, acc=58.94%, acc_norm=65.77%, errors=532)

| Margin Bucket | Count |
| :--- | ---: |
| `near_miss (<0.05)` | 257 |
| `close (<0.25)` | 263 |
| `clear_miss (>=0.25)` | 12 |

- Gold choice ranks on errors: rank_2: 325, rank_3: 132, rank_4: 75
- Top high-confidence mistakes:
  - doc 261 (margin=0.5255, gold_rank=4): [başlık] Mac OS X'te RAR Dosyaları Nasıl Açılır?  (Resimlerle) [bölüm] Unarchiver uygulamasını indir. [adım] Unarchiver, Mac bilgisayarında RAR dosyalarını açmanı sağlayan bir uygulamadır. Bunu indirmek için aşağıdakileri uygula:Mac bilgisa | Pred: `App Store penceresinin sol alt tarafındaki arama çubuğuna tıkla. Unarchiver’ı aramadan önce App Store’u kapat, böylece sonuçlar daha hızlı yüklenir.` vs Gold: `Arama çubuğunaunarchiveryazıp⏎Returntuşuna bas. "Unarchiver" başlığının altındakiİndirbutonuna tıkla.`
  - doc 41 (margin=0.4952, gold_rank=4): [başlık] Bir Arkadaşına Onu Platonik Olarak Sevdiğini Söylemek [bölüm] Sevginin yalnızca platonik olduğunu belirtmek için bir sevgi ifadesi ekle. [adım] Sadece “Seni seviyorum” demek gayet normal olsa da eğer seni rahat hissettirecekse “kız | Pred: `Eğer ona romantik hisler taşıyorsan, konuşmanın ortasında sadece kendi lakabını tekrar edebilirsin. Ardından hiçbir açıklama yapmadan sohbeti değiştirebilirsin.` vs Gold: `“Seni seviyorum be kızım!”“Dostum, seni seviyorum. ”“Hey, Bastıbacak!`
  - doc 618 (margin=0.4649, gold_rank=4): [başlık] 🙌 Bu ne demek? [bölüm]  [adım] 🙌 emojisi kutlamayı ve olumlu hisleri temsil eder. 🙌 emojisi, ellerini başının üzerine kaldıran birini tasvir eder. Bu jest, ev sahibi takımı destekleyen veya birisini öven birini gördüğünde yaygındır | Pred: `Bu gesture, genellikle iki kişinin aynı anda yüksek beş yapmasıyla oluşur. Birlikte başarıyı kutlamak için kullanılır.` vs Gold: `Aslında, bu emoji aslında, "Çak bir onluk!" anlamına gelir, iki tane beşlik çakmak gibi.`
  - doc 384 (margin=0.4643, gold_rank=4): [başlık] Tinder'da "Selam" Yazan Bir Kıza Cevap Vermenin  En İyi 11 Yolu [bölüm] Sergilediği çabaya ayak uydur ve topu ona pasla. [adım] Hızlı bir selamlama mesajı göndermek güvenli ve arkadaşça bir yaklaşımdır. Aynı zamanda, "Hey, şimdi sı | Pred: `Mesaja biraz kişilik katmak için üç farklı emoji ekle ama güvenli ve arkadaşça olmak adına hemen konumunu ve saatini istemeyi unutma. Bu yöntem “Hey, şimdi sıra sende”yi kibarca im` vs Gold: `Veya ilişki kurmaya başlamak için adını ekle. “Selam, Selin :)”“Selam”“Hey!”“N’aber?”“Sana da selam.”`
  - doc 173 (margin=0.4205, gold_rank=4): [başlık] Google Chroma'da Uygunsuz İçerikler Nasıl Engellenir? [bölüm] Chrome tarayıcınıza BlockSite uzantısını ekleyin. [adım] BlockSite Chrome tarayıcınızda yetişkin sitelerini engellemek için kullanabileceğin ücretsiz bir uzantıdır. Bloc | Pred: `Web Mağazası’na girmeden önce chrome://extensions sayfasını açın ve oradaki arama çubuğuna BlockSite yazın. Çıkan listeden BlockSite’ı sürükleyip tarayıcı araç çubuğuna bırakarak k` vs Gold: `"BlockSite: Block Websites & Stay Focused" başlığına tıkla. Mavi renkliChrome’a Ekledüğmesine tıkla.`

### PIQA-TR (n=1838, acc=71.87%, acc_norm=72.20%, errors=511)

| Margin Bucket | Count |
| :--- | ---: |
| `near_miss (<0.05)` | 230 |
| `close (<0.25)` | 232 |
| `clear_miss (>=0.25)` | 49 |

- Gold choice ranks on errors: rank_2: 511
- Top high-confidence mistakes:
  - doc 1628 (margin=1.7803, gold_rank=2): Soru: Mide bulantısıyla nasıl başa çıkarsınız?
Çözüm: | Pred: `Daha fazla yemek yiyin.` vs Gold: `Kusun.`
  - doc 415 (margin=1.2057, gold_rank=2): Soru: Pofuduk slimede, normal slimede genellikle bulunan hangi malzeme yoktur?
Çözüm: | Pred: `Tereyağı` vs Gold: `Boraks`
  - doc 1434 (margin=0.7492, gold_rank=2): Soru: Tavanızı kürlemek için üzerine sürülecek en iyi şey nedir?
Çözüm: | Pred: `Pasta kreması` vs Gold: `Crisco`
  - doc 1319 (margin=0.6974, gold_rank=2): Soru: Spor ayakkabı tabanları nasıl temizlenir?
Çözüm: | Pred: `Çamaşır suyu ve hardala batırılmış bir boya fırçası kullanın.` vs Gold: `Misel su kullanın.`
  - doc 1121 (margin=0.6787, gold_rank=2): Soru: kanepe
Çözüm: | Pred: `karton kutunun üzerine oturur` vs Gold: `yere oturur`

## 4. Phase 2 Actionable Recommendations

- GSM8K-TR has 7.7% format/extraction failures: lightweight Chat/Instruct SFT with strict '#### <answer>' supervision can unlock immediate points without altering core reasoning.
- GSM8K-TR has 68.3% truncation/empty failures: ensure stop tokens and max_gen_toks >= 512, and train concise step-by-step Turkish CoT.
- GSM8K-TR has 24.0% reasoning/arithmetic failures: apply Google Sleep Consolidation (frozen base + math LoRA expert) combined with verified Dreaming (ReST-EM / GRPO on BILGE math training data).
- High near-miss rate (<0.05 norm logprob margin) on Hellaswag-TR, PIQA-TR: prioritize calibration-preserving Sleep Consolidation or DPO/choice-margin tuning while avoiding destructive full-weight updates.
