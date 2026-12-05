# ADR 0015: Deneme sonrası kaynakla öğrenme ve koçluk

**Tarih:** 2 Aralık 2026  
**Durum:** Uygulandı; deneme sonrası akış için API ve arayüz kontrolleri eklendi. Model kalitesi değerlendirmesi ayrı bir sonraki aşamadır.

## Karar

Süreli denemede öğrenci soruyu ve şıkları bağımsız çözer. Deneme `finished` durumuna geçmeden kaynak kartı, koç, doğru yanıt ve çözüm açılmaz. Deneme bitince yanlış, boş ve istenirse doğru sorular ayrı bir **öğrenme incelemesi** içinde ele alınır. Öğrenci doğrulanmış kısa MEB kaynak kartını isteğe bağlı açabilir veya dinleyebilir; soruyu yeniden düşünebilir, koçtan açıklama isteyebilir ve doğru yanıt ile gerekçesini görebilir. Tam PDF içinde bilgi aramak zorunlu değildir.

Bu ayrımın amacı süreli deneme performansını öğretim yardımından ayırmak ve sonrasında hatayı düzeltme fırsatı sunmaktır. Gecikmiş dönütün her durumda anlık dönütten üstün olduğu iddia edilmez. Çok sınıflı bir deneyde genel bir zamanlama üstünlüğü bulunmadı; daha küçük çoktan seçmeli deneylerde sınav sonrası dönüt ve ilk yanıtı düzeltme yararı görüldü. Bu sonuçlar Türkçe AYT tarih, sesli arayüz ve uygulamamız için doğrudan etki kanıtı değildir.

## Öğrenci akışı

1. **Aktif deneme:** Zamanlayıcı, soru/şık okuma, yanıt seçme, boş bırakma ve işaretleme kullanılabilir. Kaynak, koç, doğru/yanlış bildirimi ve çözüm kapalıdır.
2. **Deneme kapandı:** Yanıtlar ve süre sabitlenir. Sonuçlarda yanlış ve boş sorular önceliklendirilir; doğru soruların gerekçesine erişim de açık kalır.
3. **İsteğe bağlı kaynaklı yeniden deneme:** Öğrenci aynı soru ve şıkları görür. “Kısa kaynak kartını aç/dinle” seçeneği, soru için önceden doğrulanmış alıntıyı kaynak adı ve sayfayla sunar. Öğrenci ikinci bir seçim veya kısa gerekçe yazabilir/söyleyebilir. Kaynak kartı cevap harfini vermek zorunda değildir; tarihsel bilgiyi doğrudan içeriyorsa bunu sırf cevabı gizlemek için bozmayız, çünkü deneme bitmiştir.
4. **Koç:** Öğrenci isterse, seçimini ve gerçekten açtığı kaynağı dikkate alan doğal bir açıklama alır. Kaynak açılmadıysa koç “kaynağa bak” diye öğrenciyi görünmeyen metne göndermez; gerekli bilgiyi kendi cümlesiyle aktarır. Öğrenci kavramı karıştırmışsa farkı açıklar, kısmen doğruysa doğru kısmı adlandırır, çok zorlanıyorsa yöntemi değiştirir. Kaynak yetersizse kesin bilgi uydurmaz.
5. **Çözümü gör:** Deneme tamamlandıktan sonra doğru yanıt ve kısa gerekçe öğrenci tarafından doğrudan açılabilir. Yeniden deneme önerilir, fakat iki koç turu veya zorunlu soru-cevapla çözüm kilitlenmez. Doğru seçilmiş soruda da gerekçe istenebilir.

## Eğitim ve değerlendirme sözleşmesi

Her konuşma örneği `exam_state=finished`, `student_visible_question_and_choices`, `source_card_opened`, `original_attempt`, `review_attempt`, `answer_visible`, `conversation_history` ve `teacher_only_evidence` alanlarını açıkça ayırır. Model, öğrenci kaynak kartını açmadıkça onu görmüş gibi konuşmaz. Kaynak yalnız öğretmene verilmişse tarih bilgisini erişilebilir, kısa Türkçe ile öğrenciye aktarır. Cevap gösterme davranışı deneme sonrası bağlama göre öğretilir; “her durumda cevabı sakla” kuralı kullanılmaz. 30 vakalık mevcut bağımsız geliştirme seti eğitime katılmaz; yeni akışa göre ayrı deneme sonrası değerlendirme vakaları eklenir.

Kaynak ve koçun öğrenmeye etkisi, yalnız kartı açma veya sohbet süresiyle ölçülmez. İlk seçimden sonra kaynağı kullanarak gerekçe kurma ve daha sonra **yeni, eşdeğer bir soruda** bağımsız doğruluk ölçülür. Kaynak kartı, açıklama ve koç koşulları eşleştirilmiş soru gruplarında karşılaştırılır; doğru yanıtın kendisini ezberleme başarı sayılmaz.

## Mevcut uygulamayla fark

`apps/api/app/exam_practice.py` ve `apps/web/src/ExamPractice.tsx` deneme sonrası kaynak kartı, tek yeniden deneme ve doğrudan açıklama açma akışını uygular. İlk deneme sonucu sabit kalır; bu üç işlem aktif denemede reddedilir. Doğrulanmış kaynak demeti olmayan soruda kart, kaynaklı koçluk ve gerekçeli açıklama kapalıdır. Deneme bitmeden açılan genel soru bankası koçluğu ayrı çalışma modudur; süreli deneme oturumuna bağlanmaz.

Kaynak yoksa arayüz “Bu soru için doğrulanmış kaynak kartı yok” demeli; kaynaklı koçluk yapmamalı. Cevap anahtarı gösterimi, kaynağın doğruluğunu veya pedagojik açıklamasını kanıtlamaz. Ekran okuyucu ve sesli kullanımda kart, kaynak adı, sayfa, gerekçe ve düğme durumu sırasıyla okunabilir olmalıdır.

## Araştırma dayanağı

- Butler, Karpicke ve Roediger'in çoktan seçmeli test deneyleri, test sonrası doğru yanıt içeren dönütün öğrenmeye katkısını ve zamanlama sonuçlarının bağlama bağlılığını inceler: https://learninglab.psych.purdue.edu/downloads/2007/2007_Butler_Karpicke_Roediger_JEPA.pdf
- Fyfe ve arkadaşlarının 38 sınıf/2.081 öğrenci içeren ManyClasses deneyinde anlık ve gecikmiş dönüt arasında genellenebilir ana etki bulunmadı: https://journals.sagepub.com/doi/10.1177/25152459211027575
