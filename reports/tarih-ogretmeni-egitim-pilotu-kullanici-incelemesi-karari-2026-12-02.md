# Tarih öğretmeni eğitim pilotu: kullanıcı incelemesi ve karar

**Tarih:** 2 Aralık 2026  
**Karar:** Pilot v1'in sekiz taslağının tamamı eğitim hedefi olarak **reddedildi**. Düzeltme istenen kayıtlar korunur; hiçbiri 14B hedef üretimine veya 4B Kaggle eğitimine aktarılmaz. Bu, kullanıcı incelemesinin sonucudur; bağımsız tarih uzmanı ya da kör model puanı değildir.

## İnceleme kaydı

- Pilot taslakları: `data/private/history-tutor-training-pilot-review-v1/items.json`, SHA-256 `656ddff439b5dbeac6ed6ef2438e21ed55f36d0552a4a67ddb92348f2d3cc013`.
- Kullanıcı kararları: `data/private/history-tutor-training-pilot-review-v1/decisions.json`, SHA-256 `6f62334ecf94801a394729707e2374da2e5fa6e88ef576f540a72ef26e9c2ff0`.
- Sekiz örneğin sekizinde `revise`; `approved` sıfır. Kullanıcı yanıt metinlerini değiştirmemiş, gerekçelerini not alanına yazmış. Bu kayıtları toplu onay gibi yorumlamıyoruz.

## Bulgular

| Örnek | Kullanıcı notundan çıkan kusur | Karar |
| --- | --- | --- |
| HTP-001 | Öğrenciyi görmediği kaynak cümlesine yönlendiriyor. | Yeniden yazılacak. |
| HTP-002 | Öğrenci konuşması sorunun doğal akışından doğmuyor; robotik hissediliyor. | Senaryo ve yanıt yeniden kurulacak. |
| HTP-003 | Resmî savaş ilanı ile fiilî katılımın açıklaması iyi bir çekirdek; ardından gerçek şıklarla öğretim bağı eksik. | Çekirdek fikir korunabilir; mevcut yanıt onaylı değil. |
| HTP-004 | Önceki öğretmen turu öğrenciden görünmeyen kaynağa bakmasını istemiş. | Konuşma geçmişi ve yanıt birlikte değişecek. |
| HTP-005 | Kongreleri karıştıran öğrenciye yine kaynak başlığını bulduruyor; kısa, akılda kalır kronolojik ayrım vermiyor. | Yeni açıklama ve doğrulanmış karşılaştırma kanıtı gerekli. |
| HTP-006 | Öğrencinin neyi gördüğü belirsiz; yanıt kaynak paragrafı öğrencinin önündeymiş gibi konuşuyor. | Görünür bağlam açık yazılacak; yer ile antlaşma ayrımı öğretmen tarafından anlatılacak. |
| HTP-007 | “Kaynak söylüyor” dili doğal değil; olayın kısa neden-sonuç açıklaması eksik. | Doğrudan, tarihsel bağlamlı yanıt hazırlanacak. |
| HTP-008 | Önceki yöntem başarısız olduğu hâlde öğrenci yine kaynağa yönlendiriliyor. | Öğretmen açıklama biçimini gerçekten değiştirecek. |

## Kök neden ve yeni veri sözleşmesi

Bu yalnız sekiz cümlelik bir üslup düzeltmesi değildir. Pilot, **öğretmenin gördüğü kanıtı öğrencinin de gördüğünü varsaymış**. Gerçek arayüzde öğrenci soru ve şıkları görür veya dinler; koç yanıtının kaynak kanıtı ancak yanıtın altında açılabilir `Kaynak kanıtı` bölümünde gösterilir. Bu nedenle varsayılan ilk turda öğretmen, öğrenciyi görünmeyen bir alıntıya göndermeyecek; gerekli tarih bilgisini kendi sözleriyle, kaynağa dayanarak açıklayacak. Öğrenci kaynak bölümünü açmışsa bu ancak açık bir konuşma durumu olarak veri kaydına girecek.

Yeni her eğitim örneği en az şu alanları ayırmalı: `student_visible` (soru, şıklar ve gerçekten gösterilmiş önceki turlar), `teacher_evidence` (öğretmene verilen doğrulanmış kaynak), `source_opened_by_student`, `attempt_state` ve `response_goal`. Öğrenci mesajı yalnız `student_visible` içeriğinden ve makul ön bilgisinden doğmalı. Öğrenci karıştırdığı iki şıkkı söylüyorsa öğretmen farkı açıkça anlatmalı; anlamıyorsa aynı “bak, düşün, bul” hamlesini yinelememeli. Doğru veya kısmen doğru gerekçeyi özgül biçimde tanımalı. Bilgi sorusunda yol gösterme faydasız kalıyorsa, uygun aşamada cevabı kısa gerekçesiyle vermeli. Açıklama kaynağın izin verdiği sınırı aşmamalı.

Mevcut v2 istek paketinin 3.420 satırda yalnız altı sabit öğrenci söyleyişi kullanması da aynı sorunun ölçeklenmiş hâlidir. Bu paket, kullanıcı onaylı yeni örneklerle ve kör değerlendirme sonuçlarıyla yeniden tasarlanmadan Kaggle'a eğitim girdisi olarak gönderilmeyecek.

## Sonraki uygulanabilir kapı

1. Sekiz örnekten yeni, ayrı sürümlü bir pilot hazırlanır; eski kararlar değişmeden kalır.
2. Önceki öğretmen turları ve öğrenci cümleleri görünür bağlamla uyumlu hâle getirilir. Yanıtlar doğrudan açıklama, özgül şık yardımı ve doğal diyalog açısından yeniden yazılır.
3. Yeni pilot kullanıcı tarafından tekrar incelenir. Yalnız `approved` kayıtları, bağımsız tarih/kaynak kontrolü de geçerse eğitim adayı olur.
4. 26 vakalık bağımsız değerlendirme seti eğitimden ayrı kalır; mevcut 4B/14B aday yanıtları kör puanlanmadan büyük Kaggle koşusu başlatılmaz.

**Durum:** `NO_GO_TRAINING_PILOT_V1`. Kaggle eğitim yeri olarak seçilmiştir; bu karar Kaggle erişimine değil, eğitim verisinin pedagojik kalitesine ilişkindir.

## Sonraki adımın çıktısı: inceleme pilotu v2

Bu kararın ardından `data/private/history-tutor-training-pilot-review-v2/items.json` içinde ayrı bir sekiz örnekli inceleme paketi hazırlandı. V1 kayıtları ve kararları değiştirilmedi. V2'de her örnek deneme sonrası bağlamını açıkça taşır: `exam_state`, `source_opened_by_student`, `original_attempt`, `review_attempt` ve `answer_visible`.

V2 taslakları eğitim verisi değildir; `training_allowed=false` ve `independent_history_expert_approved=false` kalır. Kullanıcı incelemesinde her kaydın onaylanması, ardından bağımsız tarih/kaynak kontrolü, kapalı değerlendirme ve yalnız onaylanan kayıtların ayrı eğitim adayı olarak hazırlanması gerekir. Kaggle koşusu bu kapılardan önce başlatılamaz.

## V2 inceleme sonucu ve v3 düzeltme ölçütleri

V2'nin sekiz kaydının tamamı 2 Aralık 2026'da `revise` olarak işaretlendi. Notlardaki ortak yönler: açıklamadan sonra öğrencinin yapacağı işlem açık söylenmeli; cevap henüz görünür değilse öğretmen şık harfini vermemeli; kaynak kartı açılmışsa karttaki bilgi sadeleştirilmeli; doğru/çözüm aşamasında kısa, kaynakla doğrulanmış bir hatırlatma ve şık eleme ölçütü sunulmalı.

Bu notlarla `data/private/history-tutor-training-pilot-review-v3/items.json` içinde ayrı bir v3 paketi hazırlandı. V3 de eğitime kapalıdır; kullanıcı incelemesinden geçmeden eğitim hedefi olarak kullanılmaz.

## V3 inceleme sonucu ve odaklı v4 turu

V3'te HTP3-001, HTP3-002, HTP3-004, HTP3-005, HTP3-006 ve HTP3-007 kullanıcı tarafından `approved` olarak işaretlendi. HTP3-003'te öğrenci anlamadığında aynı soru biçimine dönmemek, HTP3-008'de ise Darülfünun terimini açıklayıp üniversite bağlantısını sonraki turda kurmak istendi. Bu iki nokta için iki kayıtlı, ayrı bir v4 inceleme paketi oluşturuldu. V4 onayı da eğitim izni vermez.

## Doğal öğretmen dili ölçütü

V4'te Darülfünun kaydı onaylandı. II. Dünya Savaşı kaydında ise kullanılan benzetmenin soyut kaldığı ve cümlelerin öğrenciyi gereksiz zorladığı görüldü. Bu yüzden tek kayıtlı v5 turu hazırlanmıştır. Hedef dil ölçütü: öğrencinin söylediği karışıklığa doğrudan karşılık vermek, kalıp övgü ve ders kitabı anlatımından kaçınmak, bir düşünceyi günlük Türkçeyle söylemek ve öğrencinin ne yapacağını açıkça belirtmektir.

V5'in son kaydı kullanıcı tarafından doğal ve uygun bulunmuştur. Kullanıcının tüm kayıtlar için koyduğu ortak ölçüt `docs/tarih-ogretmeni-dil-sozlesmesi.md` belgesine işlendi: öğretmen konu dışına taşmadan, kelimeleri robotik biçimde sıralamadan ve öğrencinin gerçek cümlesine karşılık vererek konuşmalıdır. Bu onaylar yalnız üslup hedeflerini doğrular; eğitim, bağımsız tarih/kaynak incelemesi ve kapalı değerlendirme kapılarından önce başlatılamaz.

## Onaylı altın başlangıç kümesi

Kullanıcı incelemesinden geçmiş sekiz dönüş, `data/private/history-tutor-gold-seed-v1/approved_examples.jsonl` içinde ayrı ve yeniden üretilebilir bir kümeye alındı. Küme 7 bağımsız soru grubunu kapsar. Her kayıtta öğrencinin gördüğü soru, şıklar, önceki konuşma, deneme durumu, kaynak kartının gerçekten açılıp açılmadığı ve öğretmenin ayrı kaynak kanıtı bulunur.

Bu aşamada cevap anahtarı satırlara alınmadı. Deneme bittikten sonra çözümü açılan yedi doğrudan açıklama örneği `answer_visible: true` olarak, Darülfünun için yönlendirmeli yeniden deneme örneği ise `answer_visible: false` olarak etiketlendi. Böylece modelin aktif deneme ile deneme sonrası açıklama davranışlarını birbirine karıştırması önlenir.

Küme, dosya özeti ve kaynak paketi özeti taşımasına rağmen bilinçli olarak `training_allowed: false` durumundadır. Veri seti sözleşmesindeki 120 bağımsız soru grubu, 84/18/18 grup ayrımı, insan üslup incelemesi, alan uzmanı tarih doğrulaması ve kapalı test tamamlanmadan Kaggle eğitimi başlatılmaz.
