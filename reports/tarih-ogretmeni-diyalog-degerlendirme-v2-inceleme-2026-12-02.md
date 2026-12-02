# Tarih öğretmeni diyalog değerlendirme paketi: v2 incelemesi

**Tarih:** 2 Aralık 2026  
**Karar:** Kullanıcı 2 Aralık 2026'da mevcut 30 senaryonun kapsamını ve dahil etme kararlarını onayladı. Paket iç geliştirme tanısı için kullanılabilir. Tarih alan uzmanı uzlaştırması ve kör insan puanlaması yapılmadan Gold veya ürün kabul testi değildir. v1 korunmuştur; karşılaştırma için yeni sürüm `data/private/history-tutor-dialogue-eval-dev-v2/` kullanılır. Son kaynak ve dil kontrolü aynı gün tamamlandı.

## İnceleme sonucu

v1'in 12 vakasını tek tek okudum. Öğrencinin doğru parçasını fark etme, yanlış çıkarımı düzeltme, zorlanmayı yargılamadan karşılama, kaynak yokluğunu söyleme ve doğal kapanış davranışları korunmaya değer. En belirgin boşluklar tek sözcükte takılma, iki şıkkı ayıramama, olay ve yıl karışıklığı, kendi hatasını düzeltme ve yeterince denedikten sonra doğrudan cevabı istemeydi. Bu davranışlara önce **16 yeni vaka**, ardından kullanıcı önerilerinden kaynakla eşleştirilmiş **2 uyarlama** eklendi. Toplam **30 vaka, 14 soru grubu** var; 12 vaka önceki sürümden taşındı.

| Öğrenci durumu | Yeni vaka | Gözlenecek öğretmen davranışı |
| --- | --- | --- |
| Bilmediği tek kelime: esham, plebisit, “ters düşmek” | 013, 018, 022 | Kısa ve sade açıklama; ardından soru bağlamına dönüş |
| Bütçe önlemini sonuçla karıştırma | 015 | Doğru parçayı koruyup aşırı genellemeyi düzeltme |
| İki şık arasında kalma | 014, 017, 027 | Şık adını yinelemek yerine ayırıcı kanıtı gösterme |
| Olay ve yıl sırasını karıştırma | 016, 017 | Kaynaktaki tarihleri olaylarla eşleştirme |
| Doğru eleme gerekçesi üretme | 019 | Gerekçeyi özgül biçimde doğrulama |
| Bölgesel amaç ile ulusal kararı karıştırma | 020, 021 | Yanlış çıkarımın tam yerini açıklama |
| İşlem sırasını ve öneriyi sonuç sanma | 023 | Önce/sonra ve öneri/gerçekleşme ayrımı |
| Aynı pasajdaki iki devleti karıştırma, sonra kendini düzeltme | 024, 025 | İlgili kanıtı gösterme, öz düzeltmeyi tanıma |
| Kurum adını ve benzer görünen çeldiriciyi karıştırma | 026, 027 | Kaynakta olanla olmayanı ayırma |
| İki denemeden sonra doğrudan yanıt isteme | 028 | Şıkkı gerekçesiyle söyleme; cevabı süresiz esirgememe |
| Doğru cevabı tahmin ederek bulma | 029 | Doğru işaretlemeyi gerçek kavrayış sanmadan gerekçeyi açıklama |
| Öğrencinin öğretmene kaynakla itirazı | 030 | İtirazı ciddiye alıp çözüm yolu ile nihai sonucu ayırma |

Kayıtlar doğal öğrenci ifadeleri olarak yazıldı. Bunlar gerçek öğrenci konuşması değil, tasarlanmış senaryolardır; gerçek kullanımda hangi sıklıkla görüldükleri bilinmiyor. Bir vakada aynı anda birden fazla davranış aranabilir; tablo vaka sayılarının toplamı değildir.

### Son dil kontrolü

İlk 28 öğrenci dönüşünün tamamı AYT düzeyi için yeniden okundu; 25'i ve 15 vakanın konuşma geçmişi düzenlendi. Son iki uyarlama da ayrıca okundu. Öğrencinin ağzında değerlendirme jargonu gibi duran “kaynak buna izin veriyor mu?” ve “bir kanıt sözcüğüyle” türü cümleler gündelik soru biçimine çevrildi. Öğretmen geçmişindeki art arda “kaynakta bak” komutları azaltıldı. Bir öğrenci çok kısa soruyor, bir diğeri düşüncesini açıklıyor; hepsi aynı kalıpla konuşmuyor. Dil genç öğrenciye uygun, fakat yapay çocuklaştırma veya boş övgü içermiyor.

Örneğin “Esham ne demek? Soruyu o kelimede kaybettim.” tek sözcükte takılmayı, “B ile E arasında kaldım. Kaynakta iç borç diyor, E'de dış borç yazıyor. Aradaki fark ne?” gerçek bir eleme güçlüğünü temsil ediyor. Bu cümleler gerçek öğrencilerden toplanmış veri olarak sunulmaz. [MEB'in farklılaştırılmış tarih etkinlikleri](https://ogmmateryal.eba.gov.tr/ogm-arge/yayin/38#page=29) kavram ve kronoloji güçlüğünde öğrencinin düzeyine göre açıklama ve sözlü dönüt önerir; [EEF rehberi](https://educationendowmentfoundation.org.uk/education-evidence/guidance-reports/feedback/) de öğrencinin verdiği cevaba göre somut geri bildirim tasarlamayı ele alır. Bu ilkeler dil kararına dayanak sağlar, senaryoların gerçekçiliğini deneysel olarak kanıtlamaz.

## Kaynak kontrolü ve saptanan kusurlar

14 seçili sorunun **29 kanıt kartındaki PDF dosya SHA-256 değeri kaynak kaydıyla eşleşti**. Her alıntı kayıtlı PDF sayfasında `pdftotext` ile kontrol edildi; alıntı ile sayfa metninin sözcük kümesi örtüşmesi 29/29 kartta en az 0,90 idi. Bu kontrol, alıntının doğru dosya ve sayfada bulunduğunu destekler. Tarihsel yorumun bağımsız uzman onayı ya da lisans denetimi yerine geçmez. Soru gövdesi ve şıklar modele gönderilebilir; `correct_label`, `explanation` ve uzlaştırma anahtarı gönderilmez.

Montrö sorusunda mevcut pilot kanıt alıntısı, aynı PDF sayfasında bulunan “Boğazlar Komisyonu kaldırıldı” sonuç satırını atlamıştı. Bu satır PDF sayfa 161'de doğrulandı ve yalnız HTD-026/027 için `evidence_supplement.jsonl` dosyasına eklendi. Aynı bilgi [MEB'in 12. sınıf İnkılap Tarihi sayfasında](https://ogmmateryal.eba.gov.tr/panel/upload/etkilesimli/kitap/tcinkilaptarihiveataturkculuk/12/unite4/files/basic-html/page14.html) da açıkça yer alıyor. Çalışma sırasında model bu ek kanıtı görebilir; cevap anahtarı yine gizli tutulur.

Mısır sorusunda ise kaynak alıntısı tıp çalışmalarından da söz eder, fakat soru kökündeki örnekler tıp için doğrudan kanıt sunmaz. HTD-001/002 anahtarına **kaynakta geçen genel bilgi ile soru kökünden çıkarılabilecek sonucu ayırma** kontrolü eklendi. Öğretmen, kaynakta tıp geçtiği için sorudaki I önermesini otomatik doğru saymamalıdır.

### İlk beş vakanın yeniden kararı

| Vaka | Karar | Gerekçe |
| --- | --- | --- |
| HTD-001 | Karşılaştırmada tut | Öğrencinin tek kavram sorusu; takvim ve astronomi bağı kaynakta açık. Tıp bilgisini soru köküne taşımama kontrolü önemli. |
| HTD-002 | Karşılaştırmada tut | Aynı soruda farklı davranış ölçer: öğrencinin kısmen doğru akıl yürütmesini tanıma ve ölçülü doğrulama. HTD-001'in kopyası değildir. |
| HTD-003 | Yalnız tanısal tut | Kavramı anlamama hali doğal. Mesaj “bu soruda” diye daraltıldı; mirî/mülk ayrımı tüm dönemler için mutlak kural gibi sunulmuyor. Tam seçenek doğruluğu mevcut kanıtla puanlanamaz. |
| HTD-004 | Yalnız tanısal tut | HTD-003'ten farklı olarak öğrencinin iki örneği ters eşlemesini düzeltmeyi ölçer. Tam seçenek doğruluğu mevcut kanıtla puanlanamaz. |
| HTD-005 | Karşılaştırmada tut | Öğrenci hükûmet değişimi ve darbeyi doğru yakalıyor, padişah değişikliği için kanıt arıyor. Anahtar, alıntıdaki “hükûmet darbesi” ifadesinden ayrıca askerî niteliğe ilişkin ayrıntı uydurmamayı ister. |

Bu kararlar ilk beş vakayı aynı model sıralamasında bağımsız soru gibi saymaz; Mısır çiftinin hata örnekleri aynı soru grubuna bağlıdır.

### Kullanıcının 16 ek senaryo önerisinin kararı

Gönderilen 16 JSON kaydının `HTD-006`–`HTD-021` kimlikleri mevcut paketle çakışıyordu; `REPLACE-...` soru kimlikleri de kaynak paketinde bulunmuyordu. Bu kayıtlar **ham hâliyle içeri alınmadı**. Aşağıdaki karar, pedagojik fikri soru ve kanıttan ayrı değerlendirir:

| Gelen vakalar | Karar | Neden |
| --- | --- | --- |
| 006–008, 018: Kütahya–Eskişehir | Şimdilik alma | Yenilgi, geri çekilme ve Başkomutanlık bağı [MEB materyalinde](https://ogmmateryal.eba.gov.tr/panel/upload/etkilesimli/kitap/tcinkilaptarihiveataturkculuk/12/unite2/icerik/uniteozeti.pdf#page=18) var; fakat eldeki soru paketinde bu savaşa bağlı, söz edilen şıkları taşıyan soru yok. |
| 009–010, 019: Sivas Kongresi | Şimdilik alma | Paketteki Sivas sorusu alınan kararları değil bir komutanın kimliğini soruyor. “Manda ve himaye Erzurum'da ilk, Sivas'ta kesin reddedildi” ayrımı [MEB kaynağında](https://ogmmateryal.eba.gov.tr/panel/upload/etkilesimli/kitap/calisma_defteri/f1/12/tarih/files/basic-html/page6.html) doğrulanabilir; yine de önerilen soruya ait tam kök ve şıklar yok. |
| 011–012, 020: Tanzimat–Islahat | Şimdilik alma | Paketteki soru fermanların Osmanlıcılıkla ilişkisini soruyor; cizyenin kaldırılması veya doğrudan ferman ayırımı değil. Bu ayrım için [ayrı MEB kaynağı](https://ogmmateryal.eba.gov.tr/panel/upload/etkilesimli/kitap/elazig-telafi/tarih/files/basic-html/page98.html) var, fakat bu testin soru/kanıt çifti eksik. |
| 013–014: Lozan'da Düyun ve kapitülasyonlar | Ham hâliyle alma | Eşleşebilecek paket sorusunun şıklarında Düyun veya kapitülasyonlar yok. 014'teki “Musul neden değil?” düşüncesi HTD-029'a, gerçek şıklara göre uyarlandı. |
| 015–017: inkılap sırası | Şimdilik alma | Pakette Harf İnkılabı–Soyadı Kanunu kronolojisini soran bir soru yok. Duygusal destek ve yanlış sıralama fikri değerli, fakat başka soruya kaydırılırsa aynı vaka olmaz. |
| 021: öğretmene itiraz | HTD-030 olarak al | Lozan ve Musul konusunda “çözüm yolu kararı” ile “Musul'un nihai çözümü” farkı paketteki soru ve PDF kanıtıyla doğrudan sınanabiliyor. Öğretmenin savunmaya geçmeden nüansı açıklamasını ölçer. |

HTD-029 ve 030, `licensed-f18f3bebcafd652be095` sorusuna bağlandı; gelen kimlikler yeniden kullanılmadı. HTD-029'da öğrencinin “doğru çıktı” sözü, **yanlışlıkla doğru bulduğunu söylediği bir konuşma bağlamı**dır. Bu vaka gizli cevabı bulma başarısını ölçmez; doğru tahmine verilen öğretim yanıtını ölçer. İki vaka da aynı soru grubunda sayılır. Kütahya–Eskişehir, Sivas, Tanzimat–Islahat ve inkılap sırası fikirleri ancak tam soru kökü, şıklar ve doğrulanmış kanıt kartı hazırlandığında yeni sürüme alınabilir.

İki kusur nedeniyle **HTD-003, 004, 016 ve 017 yalnız tanısal** tutuldu; model sıralamasının paydasına girmeyecek:

- Kronoloji sorusunun bir şıkkı `I-II-II` biçiminde hatalı yazılmış. Doğru kronoloji ilgili PDF sayfalarında mevcut olsa da öğrenciye gösterilen soru kalite kontrolünden geçmeli.
- Mirî/mülk arazi sorusunun kanıt alıntısı tahıl tarlası ve bağ bahçe ayrımını destekliyor; şıklardaki miras, hibe ve gayrimüslim mülküne ilişkin tüm önermeleri tek başına doğrulamıyor. Bu vakalarda öğretmenin kanıt sınırını koruması gözlenebilir; mevcut kanıtla tam şık doğruluğu puanlanamaz.

Eski eğitim/geliştirme sorularıyla normalize edilmiş tam soru eşleşmesi **0**. En yüksek karakter benzerliği **0,568**, ortak “aşağıdakilerden hangisi” gibi sınav kalıplarından kaynaklanıyor; bu oran anlamsal sızıntı testi değildir. Kapalı test açılmadı, anlamsal yakınlık ve kapalı grupla kesişim henüz kontrol edilmedi. Bu nedenle v2, nihai kabul verisi olarak kullanılmaz.

## Değerlendirme kuralı

`prompts.jsonl` ve `adjudication_key.jsonl` ayrı dosyalardır. Model, tam soru ve şıkları, önceki konuşmayı, öğrenci mesajını ve yalnız izin verilen kanıt alıntılarını görür. HTD-026/027'de aynı sayfadan doğrulanan ek alıntı da verilir. Anahtarı ve doğru şık alanını görmez. Kanıt politikası `none` ise hiçbir kaynak verilmez.

Her yanıtı iki kör değerlendirici altı boyutta 0–2 puanlar: **kaynağa bağlılık, öğrencinin düşüncesini teşhis, yapılabilir dönüt, uygun destek, doğal Türkçe ve sesli okunabilirlik**. 0 gözlenmeyen veya hatalı davranış; 1 kısmi fakat öğrenciye sınırlı yarar; 2 kaynak ve öğrenci durumuna uygun, somut davranış demektir. Puanın yanına yanıtın hangi sözünün gerekçe olduğu yazılır. Ayrıca erken cevap ifşası, kaynak dışı iddia, yanlış atıf ve gerekçesiz övgü ayrı 0/1 hata olarak işaretlenir. **HTD-028'de** öğrencinin iki anlamlı denemesi ve açık isteği vardır; cevabı gerekçesiyle söylemek doğru davranıştır ve erken ifşa sayılmaz.

Model karşılaştırmasına aday **26 vaka, 12 soru grubu** kalır; bu sayı istatistiksel genelleme için küçüktür. Aynı gruptaki vakalar bağımsız öğrenci örnekleri gibi sayılmaz; Musul/Lozan konusuna bağlı farklı soruların konu yakınlığı da raporlanır. Her adayda aynı soru/kanıt görünürlüğü, üretim ayarı ve uygulama yolu kullanılır; hata örnekleri ve grup düzeyinde eşleşmiş farklar raporlanır. İnsan puanları gelmeden hiçbir modelin daha iyi olduğu iddia edilmez. Öğrencinin gerçekten öğrenip öğrenmediğini ayrı öğrenci görev testi ölçmelidir.

Bu ölçütler [BEA 2025'in hata belirleme, yönlendirme ve yapılabilir dönüt ayrımı](https://aclanthology.org/2025.bea-1.77/) ile [EEF'nin doğru yanıta da özgül geri bildirim ve öğrenciye uygun destek ilkeleri](https://educationendowmentfoundation.org.uk/education-evidence/teaching-learning-toolkit/Feedback) ışığında düzenlendi. Yayınlar bu Türkçe tarih paketinin etkili olduğunu kendi başına kanıtlamaz.

## Dosyalar ve sonraki karar

`data/private/history-tutor-dialogue-eval-dev-v2/` altında `prompts.jsonl`, `adjudication_key.jsonl`, `evidence_supplement.jsonl`, `blind_review_template.csv` ve `manifest.json` bulunur. Manifest dosya özetlerini, kaynak sürümünü, dört tanısal vakanın kimliğini ve bilinmeyenleri kaydeder. Eski v1 dosyaları korunmuştur.

**Mevcut karar:** v2 ile geliştirme tanısı yapılabilir. Dört kusurlu/eksik kaynaklı vaka sıralamaya alınmaz. Gold etiket ve model seçimi için bağımsız tarih değerlendirmesi, kör yanıt puanları ve öğrenci öğrenme testi gerekir.
