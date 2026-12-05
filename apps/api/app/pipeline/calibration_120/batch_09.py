"""Hand-crafted 6-turn calibration scenarios for Batch 9 (questions B9.1..B9.12)."""
from __future__ import annotations

from typing import Any

from . import sc

BATCH_09: dict[str, list[dict[str, Any]]] = {
    "authoring-041": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Emperyalizm kelimesi sömürgecilikten farklı bir şey mi, tam ne anlama geliyor?",
            "Emperyalizm (yayılmacılık), güçlü bir devletin kendi çıkarları uğruna başka devletleri veya halkları siyasal, askerî ya da ekonomik baskıyla nüfuzu altına alıp özellikle yeraltı ve yerüstü zenginliklerinden yararlanma düzenidir. Seçenekler arasında bu tek yönlü çıkar ve etki altına alma ilişkisini hangi tanım veriyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Büyük devletler ticaret yaptığı için karşılıklı ticaret anlaşmaları imzalamak da emperyalizmdir deyip A şıkkını işaretledim."},
                {"role": "assistant", "content": "Karşılıklı ticaret anlaşmaları iki bağımsız tarafın rızasına dayanır; oysa emperyalizmde eşitlik yoktur, bir tarafın başka ülkelerin zenginliklerine el koyarak onları kendi çıkarları yönünde bağımlı kılması esastır. Bu tek taraflı tahakküm ve çıkar ilişkisini hangisi anlatıyor?"},
            ],
            "Karşılıklı rıza ticareti oluyormuş, emperyalizmde tek taraflı sömürü ve baskı varmış.",
            "Eşit tarafların rızasına dayanan ticaret ile tek taraflı bağımlılık kuran tahakküm ilişkisini net biçimde ayırdın. Başka toplumların zenginliklerine el koyup nüfuz kuran anlayışı anlatan tanıma bakabilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Ulusların bağımsızlığı (B), sınırların karşılıklı değişimi (C) ve kültürel alışveriş (E) barışçıl kavramlar olduğu için onları eledim."},
                {"role": "assistant", "content": "Karşılıklı rızaya ve bağımsızlığa dayanan barışçıl seçenekleri kusursuz ayıklamışsın. Kalan iki seçenekten ilki eşit taraflı ticari sözleşmeden söz ederken diğeri güçlü bir devletin başka toplumları kendi çıkarları uğruna bağımlı kılmasını anlatıyor; emperyalizm kavramının özü hangisidir?"},
            ],
            "Diğeri eşit ticaretse emperyalizm kesinlikle çıkar amaçlı nüfuz altına alma ve sömürüdür.",
            "Karşılıklı ticarette eşitlik ilkesi geçerliyken, emperyalizm güçlü devletin başka toplumları siyasal ve ekonomik çıkarları doğrultusunda bağımlı kılmasına dayanır. Bu tek yönlü sömürü ilişkisini açıklayan ifadeyi öne çıkarabilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "C seçeneğindeki sınır değiştirme ile D seçeneği arasında kaldım; büyük devletler sömürge kurarken sınırları da değiştirmiyor mu?"},
                {"role": "assistant", "content": "Sınırları kendi lehlerine değiştirdikleri olsa da 'sınırlarını karşılıklı olarak değiştirmesi' ifadesi eşit bir mübadele izlenimi veriyor; oysa emperyalizmin ayırt edici özelliği sınır pazarlığı değil, başka ulusların kaynaklarını sömürerek onları kendi egemenliği veya etkisi altına sokmaktır. Hangisi bu kavramı tanımlar?"},
            ],
            "'Karşılıklı' sınır değiştirmek değil, zenginliklerini sömürerek baskı altına almakmış ayırt edici özelliği.",
            "\"Karşılıklı\" ifadesi eşit bir mübadele izlenimi verdiği için emperyalizmin tek taraflı tahakküm yapısıyla örtüşmez; başka ülkelerin kaynaklarından yararlanarak nüfuz kurmayı anlatan tanıma yönelebilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Milliyetçilik ve emperyalizm aynı dönemde çıktığı için ulusların kendi kaderini belirlemesidir deyip B'yi seçtim."},
                {"role": "assistant", "content": "'Ulusların kendi kaderini bağımsızca belirlemesi' Wilson İlkeleri'ndeki self-determinasyon ilkesidir ve doğrudan emperyalizme karşı bağımsızlık savunur; yani emperyalizmin kendisi değil, tam zıddıdır. Bunun tersine başka toplumların kaynaklarından yararlanıp onları etki altına alma düzenini hangi tanım açıklıyor?"},
            ],
            "Kendi kaderini tayin etmek emperyalizmin zıddıymış hakikaten, sömürgeciliğe karşı çıkan bir ilkeymiş.",
            "Ulusların kendi kaderini bağımsızca belirlemesinin emperyalizmle taban tabana zıt olduğunu görmen yerinde; güçlü devletin başka toplumların kaynaklarını sömürerek etki kurmasını anlatan tanım hangisi oluyor?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm D çıktı. Diğer dördünün hep eşitlikçi ve karşılıklı ilişkileri anlatması çok açıklayıcı olmuş."},
                {"role": "assistant", "content": "Emperyalizm, bir devletin kendi çıkarları doğrultusunda başka devlet veya ulusları özellikle kaynaklarını sömürme yoluna giderek etki altına almasını ifade eder. Ticaret anlaşması, self-determinasyon, karşılıklı sınır değişimi ve kültürel alışveriş eşit ilişkiler içerdiğinden doğru cevap D şıkkıdır."},
            ],
            "I. Dünya Savaşı'nın temel nedenlerinden biri olan yayılmacılığı doğrudan özetliyor zaten.",
            "Emperyalizm, eşitlikçi anlaşmaların veya self-determinasyon ilkesinin aksine bir devletin kendi çıkarları uğruna başka devlet ya da ulusları kaynaklarını sömürerek etki altına almasını ifade ettiği için doğru cevap D şıkkıdır.",
        ),
    ],
    "authoring-046": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Kazım Karabekir'in 1919 öncesindeki görevleri ve siyasal parti kuruluş tarihi nasıldı?",
            "1882 doğumlu Kazım Karabekir Balkan Savaşları ve I. Dünya Savaşı'nda cephede görev aldı; Mart 1919'da Erzurum'daki 15. Kolordu Komutanlığına atanıp Millî Mücadele hareketinin en erken safhalarında yer alan öncü komutanlardan oldu, Doğu Cephesi'ni yönetti ve 1924'te Terakkiperver Cumhuriyet Fırkasını kurdu. Görev aldığı savaşları, atama tarihini ve parti kuruluş yılını çarpıtmayan tek doğru yargı sence hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Terakkiperver Cumhuriyet Fırkası Cumhuriyet'in ilan edildiği yıl olan 1923'te kuruldu sanıp B şıkkını işaretledim."},
                {"role": "assistant", "content": "İlk muhalefet partisi olan Terakkiperver Cumhuriyet Fırkası'nı Kazım Karabekir'in kurduğu bilgisi doğru ancak yılı 1923 değil, bir yıl sonra Kasım 1924'tür; 1923'te yalnızca Cumhuriyet ve Halk Fırkası kurulmuştu. Bir yıllık tarih hatasını düzeltince hangi seçenek doğru kalıyor?"},
            ],
            "1923'te sadece Halk Fırkası vardı, Terakkiperver 1924 Kasım'ında kurulmuştu!",
            "1923 Halk Fırkası ile 1924'te kurulan Terakkiperver Cumhuriyet Fırkası'nı doğru yıllara yerleştirdin. Bu kronolojik karışıklığı aştığına göre Karabekir'in Kurtuluş Savaşı'nın başındaki öncü rolünü anlatan ifadeye odaklanabilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Doğu Cephesi komutanıydı (A yanlış), Terakkiperver 1924'teydi (B yanlış), Balkan ve I. Dünya Savaşları'nda ise bizzat savaştı (D yanlış)."},
                {"role": "assistant", "content": "Cephe, parti yılı ve eski savaş görevleriyle üç şıkkı hatasız elemişsin. Kalan iki şıktan biri Erzurum'daki 15. Kolordu atanmasının '1919'dan önce' yapıldığını iddia ediyor; Karabekir o göreve Mart 1919'da atandığına göre elinde hangi doğru bilgi kalır?"},
            ],
            "Mart 1919 yılın içindeymiş, 1919'dan önce değilmiş; o zaman ulusal direnişe en başta omuz veren öncü komutanlar şıkkı kalıyor.",
            "Mart 1919'daki atama tarihini netleştirince önceki döneme çekilen ifade de elenmiş oluyor. Anadolu'daki direniş hareketinin en başında Mustafa Kemal'in yanında saf tutan komutanlar arasındaki yerini belirten yargıya yönelebilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "C seçeneğindeki 15. Kolordu tarihiyle E seçeneği arasında kaldım; atanması 1918 sonu muydu 1919 başı mıydı?"},
                {"role": "assistant", "content": "Kazım Karabekir 1918 sonunda Kafkasya'dan İstanbul'a çağrılmıştı; ancak Erzurum'daki 15. Kolordu Komutanlığına atanması tam olarak 1919 yılının Mart ayında gerçekleşti ve Mayıs'ta Mustafa Kemal'i Samsun-Havza-Erzurum hattında 'Emrinizdeyim Paşam' diyerek karşılayan ilk komutanlardan oldu. Buna göre hangisi kesin doğrudur?"},
            ],
            "Atanması 1919'un Mart ayıymış, öncesi değilmiş; Mustafa Kemal'le hareket eden öncülerden olduğu ise kesin.",
            "1918 sonunda Kafkasya'dan dönüşü ile Mart 1919'daki Erzurum ataması ayrı aşamalardır; atamanın 1919 içinde kalması o yıl öncesi iddiasını çürüttüğüne göre öncü katılımı anlatan ifadeyi tercih edebilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Sadece Kurtuluş Savaşı'yla bilindiği için Balkan Savaşları ve I. Dünya Savaşı'nda henüz öğrenciydi veya görev almadı diye D'yi seçtim."},
                {"role": "assistant", "content": "Kazım Karabekir 1882 doğumludur; dolayısıyla 1912-1913 Balkan Savaşları'nda Edirne savunmasında, I. Dünya Savaşı'nda ise Çanakkale, Kut'ül-Amâre yakınları ve Kafkas cephelerinde üst düzey komutan olarak görev yapmıştır. 'Görev almamıştır' ifadesini eleyip görev aldığı cepheleri ve kronolojiyi hatasız veren yargı hangisi oluyor?"},
            ],
            "Edirne savunmasından beri cephelerdeymiş, I. Dünya Savaşı'nda da görev almış.",
            "1882 doğumlu Kazım Karabekir hem Balkan Savaşları'nda hem de I. Dünya Savaşı'nın çeşitli cephelerinde komutanlık yapmıştı; bu görevleri yok sayan ifadeyi bırakıp kronolojiyle uyuşan yargıya bakabilirsin.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıktı. Erzurum'da 'Ben ve kolordum emrinizdeyim Paşam' sözü de bu ilk katılımı simgeliyordu."},
                {"role": "assistant", "content": "Kazım Karabekir Balkan Savaşları ve I. Dünya Savaşı'nda görev aldıktan sonra Mart 1919'da Erzurum'daki 15. Kolordu Komutanlığına atanmış, Doğu Cephesi komutanı olarak başarı kazanmış ve Millî Mücadele'ye katılan ilk komutanlardan biri olmuştur; Terakkiperver Cumhuriyet Fırkasını ise 1924'te kurmuştur. Bu nedenle doğru yanıt E şıkkıdır."},
            ],
            "Mart 1919 ve 1924 tarihleri çeldiricileri çok ince elemiş oldu.",
            "Balkan Savaşları ve I. Dünya Savaşı'nda görev alıp Doğu Cephesi'ni yöneten Kazım Karabekir, Mart 1919'da Erzurum'daki 15. Kolordu Komutanlığına atanarak Millî Mücadele'ye katılan ilk komutanlardan biri olduğu ve Terakkiperver Cumhuriyet Fırkasını 1924'te kurduğu için doğru cevap E şıkkıdır.",
        ),
    ],
    "authoring-047": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Kuvây-ı Milliye birliklerinin halk üzerinde olumsuz tepki doğuran davranışları tam olarak neydi?",
            "Kuvây-ı Milliye birlikleri başlangıçta Yunan ilerleyişini yavaşlatıp millî bilinci uyandırsa da düzenli bir devlet maaş ve ikmal düzenine bağlı olmadıklarından bazı gruplar zorla para ve erzak topluyor, direnenleri kendi başlarına cezalandırıyordu. Bu olumsuz davranışların sıradan vatandaşlarda yarattığı güven sarsıntısını hangi seçenek doğrudan yansıtıyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Halktan zorla mal alınca Yunan ilerleyişi hızlanmıştır diye C seçeneğini işaretledim."},
                {"role": "assistant", "content": "Aslında tarihî sonuçlar incelendiğinde Kuvây-ı Milliye birliklerinin düzenli ordu kuruluncaya kadar Yunan ilerleyişini yavaşlattığı görülür; yani Yunan ilerleyişini hızlandıran bir tutum değildi. Halkla zaman zaman çatışmaya girilmesinin doğrudan 'halk üzerinde' doğurduğu psikolojik ve siyasal tepki neydi?"},
            ],
            "Yunan ilerleyişini yine yavaşlatmışlar ama halka kötü davranan gruplar yüzünden halk soğumuş.",
            "Kuvây-ı Milliye'nin Yunan ilerleyişini yavaşlatan askerî işleviyle halktan zorla para ve erzak toplanmasının yarattığı tepkiyi ayırdın; bu davranışların toplumda yol açtığı sonuç hangisinde veriliyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Düzenli ordu tam tersine bu sorun yüzünden kuruldu (B yanlış), İtilaf işgallerini bitirmedi (D yanlış), İstanbul Hükûmeti de desteklemedi (E yanlış)."},
                {"role": "assistant", "content": "Düzenli orduya geçiş nedenini, İtilaf tutumunu ve İstanbul Hükûmetinin muhalefetini doğru kurarak üç seçeneği elemişsin. Halktan zorla erzak alınıp çatışma çıkınca sıradan insanların milis güçlere karşı tutumunda nasıl bir değişim yaşandı?"},
            ],
            "Böylece halkın bir kısmı bu güçlerden soğuyup desteğini çekmeye başlamış.",
            "Bazı birliklerin zorla para ve erzak toplaması askerî direnişi tümüyle bitirmese de vatandaşta güven sarsıntısı yaratmıştır; halkın bir kesiminin bu güçlerden uzaklaşmasını anlatan ifadeye yönelebilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneği ile C seçeneği arasında kaldım; halk destekten çekilince Yunan ordusu da bundan faydalanıp hızlanmadı mı?"},
                {"role": "assistant", "content": "İlerleyen aylarda düzensiz birliklerin yetersiz kaldığı Gediz taarruzu gibi olaylar yaşandıysa da soru doğrudan 'bazı olumsuz davranışların halk üzerinde yol açtığı sonucu' soruyor ve genel değerlendirmede Kuvây-ı Milliye Yunan ilerleyişini yavaşlatan güç olarak nitelenir. Halkın kendi içindeki doğrudan tepki hangisidir?"},
            ],
            "Soru doğrudan halkın milis birliklere bakışındaki kırılmayı soruyormuş, askerî hızı değil.",
            "Soru kökündeki 'halk üzerinde' vurgusunu merkeze alınca askerî hızla ilgili tereddüt ortadan kalkıyor. Milis birliklerin olumsuz davranışlarının toplumda yol açtığı kırılmayı anlatan ifadeye bak.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Kuvây-ı Milliye milis gücü olduğu ve düzenli orduya karşı çıktıkları için düzenli ordunun kurulması tamamen durmuştur diye B'yi seçtim."},
                {"role": "assistant", "content": "Çerkez Ethem ve Demirci Mehmet Efe gibi birkaç liderin direnmesine rağmen düzenli ordunun kurulması durdurulmadı; aksine Kuvây-ı Milliye içindeki keyfî vergi, zorla alma ve disiplinsizlik sorunları TBMM'yi düzenli ordu kurmaya daha da zorladı. Bu keyfî uygulamaların doğrudan halkın bakış açısında yarattığı sonuç sence hangisidir?"},
            ],
            "Tam tersine bu disiplinsizlik düzenli ordunun kurulmasını hızlandırmış ve halkta soğukluk yaratmış.",
            "Disiplinsizliklerin düzenli orduya geçişi engellemediğini, aksine hızlandırdığını gördüğünde o iddia kendiliğinden düştü. Şimdi bu olumsuz davranışların sivil toplum desteğinde yarattığı kırılmayı dile getiren ifadeyi değerlendirebilirsin.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A çıktı. İstanbul Hükûmeti de bu şikâyetleri Kuvây-ı Milliye aleyhine propaganda yapmakta kullanmış değil mi?"},
                {"role": "assistant", "content": "Bazı Kuvây-ı Milliye gruplarının halktan zorla para ve erzak toplaması, direnenleri kendi başına cezalandırması halkın bir kısmının Kuvây-ı Milliye'den uzaklaşmasına yol açarken İstanbul Hükûmetine de yıkıcı propaganda fırsatı vermiş ve düzenli orduya geçişi zorunlu kılmıştır. Doğru yanıt A şıkkıdır."},
            ],
            "Hem düzenli ordu ihtiyacını hem halkın tepkisini aynı anda açıklıyor bu durum.",
            "Bazı Kuvây-ı Milliye birliklerinin halktan zorla para ve erzak toplayıp direnenleri cezalandırması halkla çatışmalara yol açmış ve halkın bir kısmının Kuvây-ı Milliye'den uzaklaşmasına neden olduğu için doğru cevap A şıkkıdır.",
        ),
    ],
    "authoring-048": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Büyük Taarruz'dan sonra İngiltere'nin tek başına savaşa devam edemeyip ateşkes istemesinde sömürge/dominyonları nasıl bir rol oynadı?",
            "Batı Anadolu kurtarılıp Türk kuvvetleri İstanbul, Boğazlar ve Trakya yönünde ilerleyince İngilizlerin karşısında Fransa ve İtalya yeni bir savaşa yanaşmadı; üstelik Kanada, Avustralya, Yeni Zelanda ve Güney Afrika gibi dominyonları da yeniden asker göndermek istemedi. İtilaf Devletlerini ateşkes istemeye iten bu etken hangisinde veriliyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "İstanbul ve Boğazlar henüz işgalden kurtarılmamıştı ve saldırı yapılmamıştı diye E seçeneğindeki Boğazlar maddesini seçtim."},
                {"role": "assistant", "content": "Türk kuvvetleri tam tersine Büyük Taarruz'dan sonra hızla İstanbul, Çanakkale ve Boğazlar yönünde ilerlemeye başlamıştı ve Çanakkale Krizi (Chanak) patlak vermişti; zaten bu ileri yürüyüş İngiltere'yi acilen ateşkes aramaya itti. Yani Boğazlar tehdit altında olduğu için İngiltere kimden askerî destek bulamamıştı?"},
            ],
            "Türk ordusu zaten Boğazlara yönelmişti, asıl sorun İngiltere'nin kendi ortaklarından ve dominyonlarından asker bulamamasıymış.",
            "Türk kuvvetlerinin Çanakkale ve Boğazlar yönüne ilerlemesi İngiltere'yi yeni bir çatışma eşiğine getirdi. Bu kritik anda ortaklarının yanı sıra kendi dominyonlarından da askerî destek alamamasını vurgulayan yargıya bakabilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Türk ordusu Trakya'ya yürümekten vazgeçmedi (B yanlış), Fransa ile İtalya da yeni savaşı desteklemedi (C, D yanlış)."},
                {"role": "assistant", "content": "Türk ordusunun kararlılığını ve Fransa ile İtalya'nın savaş karşıtı tutumunu çok doğru biçimde elemişsin. İngiltere kendi müttefiklerinden de umudu kesince Kanada ve Avustralya gibi deniz aşırı topraklarının tutumu ateşkeste nasıl belirleyici oldu?"},
            ],
            "Dominyonlar yeni bir savaşa asker göndermeyi kabul etmeyince İngiltere yapayalnız kalmış.",
            "Fransa ve İtalya'nın yeni savaşa yanaşmadığı ortamda Kanada ve Avustralya gibi dominyonların da asker göndermek istememesi İngiltere'yi yalnız bıraktı; ateşkes talebini doğuran bu gerekçe hangi seçenekte yer alıyor?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneği ile E seçeneği arasında kaldım; Türk kuvvetleri ateşkes öncesi Boğazlara ateş açmadığı için değil miydi?"},
                {"role": "assistant", "content": "Türk ordusunun henüz sıcak çatışmaya girmeden diplomatik görüşme sürecini kolladığı anlar olsa da Türk birlikleri doğrudan Boğazlar ve Çanakkale tarafsız bölgesini fiilen hedef alarak yürüyüşe geçmişti; dolayısıyla 'henüz hedef alınmaması' ateşkes isteme sebebi değil aksine Türk ilerleyişinin hedefi Boğazlardı. İngiltere'yi durduran şeyse kendi dominyonlarının hangi kararıydı?"},
            ],
            "Boğazlar ve Trakya doğrudan ilerleme hedefiymiş; İngiltere'yi mecbur bırakan dominyonların asker vermemesiymiş.",
            "Boğazlar tarafsız bölgesinin hedef alınmaması değil, tam tersine Türk ordusunun o yöne ilerlerken İngiltere'nin Kanada ve Avustralya gibi dominyonlarından asker desteği bulamaması ateşkesi getirdi; bu nedeni anlatan yargı öne çıkıyor.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Fransa'nın Boğazlarda hakkı olduğu için Türk ordusuna karşı saldırı başlattığını düşündüm."},
                {"role": "assistant", "content": "Fransa zaten 1921 Ankara Antlaşması ile TBMM'yle barışmıştı; Eylül 1922'de Çanakkale'de İngilizlerin yanında savaşmayı reddederek birliklerini geri çekti ve hatta Mudanya Ateşkesi için arabuluculuk teklifini iletti. Yani yeni savaşa kesinlikle karşıydı; peki Londra'yı çaresiz bırakan başka hangi direniş vardı?"},
            ],
            "Fransa 1921'den beri barışçıymış zaten, Çanakkale'de İngilizleri yalnız bırakıp üstüne dominyonlar da ret verince ateşkes istenmiş.",
            "Fransa'nın yeni bir savaşa olumlu yaklaşmadığı ve ateşkes görüşmelerine aracılık ettiği görülünce o seçenek eleniyor; İngiltere'yi yalnız bırakıp ateşkes istemeye yönelten dominyon tutumu hangisidir?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A çıktı. Kanada, Avustralya, Yeni Zelanda ve Güney Afrika Çanakkale'den sonra bir daha Anadolu'ya asker yollamak istememiş demek."},
                {"role": "assistant", "content": "Batı Anadolu'nun kurtarılmasının ardından Türk kuvvetlerinin İstanbul, Boğazlar ve Trakya'ya ilerlemesi karşısında yalnız kalan İngiltere; Fransa ve İtalya'nın desteğini alamadığı gibi dominyonlarının (Kanada, Güney Afrika, Avustralya, Yeni Zelanda) da savaşa asker göndermek istememesi üzerine ateşkes talebinde bulunmuştur. Doğru yanıt A şıkkıdır."},
            ],
            "Hem müttefiklerin geri durması hem dominyonların reddi Mudanya masasını getirmiş oldu.",
            "Batı Anadolu'nun kurtarılışının ardından Türk kuvvetleri İstanbul ve Boğazlara ilerlerken Fransa ile İtalya yeni savaşa yanaşmamış, İngiliz dominyonları da savaşa asker göndermek istemediğinden İtilaf Devletleri ateşkes talep etmiştir; bu nedenle doğru cevap A şıkkıdır.",
        ),
    ],
    "authoring-050": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "23 Nisan 1920'de BMM açılınca hemen Cumhuriyet veya yeni devlet adı ilan edilmiş miydi, yoksa nasıl bir düzen kuruldu?",
            "23 Nisan 1920'de Büyük Millet Meclisi açıldığında işgal altında birlik ve beraberliği korumak adına yönetim adı hemen açıkça Cumhuriyet olarak konmadı; ancak meclis kararlarında egemenliğin kayıtsız şartsız millete ait olduğu esas alınarak fiilen yeni bir Türk devletinin temelleri atıldı. Seçenekler arasında 23 Nisan 1920'deki açılışın bu kurucu anlamını yansıtan ifade sence hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Birinci Mecliste muhafazakârlar da bulunduğu ve saltanatı kurtarma söylemi kullanıldığı için saltanat yönetimi yeniden güçlendirilmiştir diye A'yı seçtim."},
                {"role": "assistant", "content": "Meclisin ilk döneminde birlik sağlamak için padişah ve halifeyi esaretten kurtarma vurgusu yapıldıysa da BMM'nin üstünde hiçbir güç tanımaması ve egemenliği doğrudan halka dayandırması saltanatı güçlendirdi mi yoksa fiilen yeni bir halk egemenliği devleti mi kurdu?"},
            ],
            "TBMM üstünde güç yok demek zaten egemenliği saltanattan alıp millete geçirmek oluyormuş.",
            "O günün koşullarındaki birlik söylemi ile Meclisin temsil ettiği köklü egemenlik değişimini birbirinden ayırdın. Hâkimiyetin kaynağını değiştiren bu kurucu adımı doğrudan anlatan ifadeye yönelebilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Misak-ı Millî'den vazgeçilmedi (B yanlış), Meclis tek düşünce grubundan oluşmadı (C yanlış), savaş yıllarında birlik gerekliydi (E yanlış)."},
                {"role": "assistant", "content": "Birinci TBMM'nin çok sesli yapısını, Misak-ı Millî kararlılığını ve birlik ihtiyacını görerek üç şıkkı güzelce elemişsin. Saltanatı güçlendirme iddiası da halk iradesine ters olduğuna göre 23 Nisan 1920'de açılan bu meclis Anadolu'da neyi başlatmış oldu?"},
            ],
            "Yeni anayasa ve halk egemenliği temelinde yeni Türk devletini kurmuş oldu.",
            "Misak-ı Millî, çok sesli meclis yapısı ve saltanatın güçlendirilmemesi gibi olgular diğer ifadeleri boşa çıkarıyor; millet egemenliğine dayanan yeni Türk devletinin fiilen kuruluşunu anlatan yargıya odaklanabilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Saltanat 1922'de kaldırıldığı için 1920'de millet egemenliğine dayanan yeni devlet kurulmuştur demek erken olmaz mı diye A ile D arasında kaldım."},
                {"role": "assistant", "content": "Çok derin bir soru sordun: hukuken saltanatın kaldırılması 1922'ye ve Cumhuriyetin ilanı 1923'e kalsa da 23 Nisan 1920'de TBMM açıldığı gün 'TBMM'nin üstünde hiçbir güç yoktur' ve 'hâkimiyet kayıtsız şartsız milletindir' anlayışıyla fiilen ve esasen yeni bir Türk devleti doğmuştur. Buna göre 1920 açılışının gerçek anlamı hangisidir?"},
            ],
            "Adı 1923'te konsa da fiilen millet iradesine dayanan yeni Türk devleti 23 Nisan 1920'de doğmuş.",
            "Savaş ortamında birlik korunurken yönetim biçimi henüz adlandırılmasa da ulusal egemenlik ilkesiyle fiilen yeni bir devlet ortaya çıkmıştır. 23 Nisan 1920'nin bu kurucu anlamını yansıtan ifadeye odaklan.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Tüm mebuslar vatanı kurtarma amacı taşıdığı için Meclis yalnızca tek bir düşünce grubundan oluşmuştur deyip C'yi işaretledim."},
                {"role": "assistant", "content": "Vatanı kurtarma ortak paydası vardı ama Birinci TBMM içinde Halk Zümresi, Tesanüt Grubu, Islahat Grubu, Müdâfaa-i Hukuk 1. Grup ve muhalif 2. Grup gibi pek çok farklı siyasi eğilim yer alıyordu; yani kesinlikle tek grup değildi. Bu çoğulcu yapıyı göz önünde bulundurunca, 23 Nisan 1920'de Meclisin açılmasıyla atılan asıl kurucu adım hangi seçenekte veriliyor?"},
            ],
            "Tam tersine Birinci Meclis en çok farklı grubun bulunduğu meclismiş; asıl olay yeni egemenlik temeliymiş.",
            "Birinci Meclis içindeki farklı siyasi eğilimleri hatırladığında tek düşünce grubu iddiası geçerliliğini yitiriyor. 23 Nisan 1920'de millet iradesine dayanan yeni devletin kuruluşunu vurgulayan yargıyı şimdi ayırt edebilirsin.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm D çıktı. Savaş yıllarında birlik bozulmasın diye rejim adı açık söylenmemiş ama fiilen yeni devlet kurulmuş."},
                {"role": "assistant", "content": "23 Nisan 1920'de BMM'nin açılmasıyla Anadolu'da 'Hâkimiyet kayıtsız şartsız milletindir.' ilkesini esas alan, millet egemenliğine dayalı yeni bir Türk devleti fiilen kurulmuştur; ancak savaş yıllarında birlik ve beraberliği korumak amacıyla bu düşünce açıkça rejim adıyla dile getirilmemiştir. Doğru cevap D şıkkıdır."},
            ],
            "Saltanatın kaldırılması 1922'de bu gerçeğin hukuki teyidi olmuş demek ki.",
            "23 Nisan 1920'de BMM'nin açılmasıyla savaş yıllarında birlik gereği açıkça rejim adı konmasa da egemenliğin millete ait olduğu esas alınarak Anadolu'da millet egemenliği ilkesine dayanan yeni bir Türk devleti kurulduğu için doğru cevap D şıkkıdır.",
        ),
    ],
    "authoring-053": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Halet Çambel'in spor ve akademi yaşamıyla 1936 Olimpiyatları arasındaki ilgisi neydi?",
            "Aslında Sorbonne Üniversitesi'nde arkeoloji eğitimi alan Prof. Dr. Halet Çambel, gençliğinde eskrim ve binicilikle ilgilenmiş; 1936'da bizzat Atatürk'ün isteğiyle eskrim branşında Berlin Olimpiyatları'na katılarak olimpiyatlarda yarışan ilk Türk kadın sporcusu olarak tarihe geçmiştir. Seçenekler arasında Halet Çambel'in eğitim ve spor geçmişiyle örtüşen doğru bilgi hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Olimpiyatlara eskrimle gittiğine göre Sorbonne Üniversitesi'nde eskrim eğitimi almıştır deyip B şıkkını seçtim."},
                {"role": "assistant", "content": "Eskrim onun olimpiyatlarda yarıştığı spor branşıydı ama Paris'teki Sorbonne Üniversitesi'ne spor eğitimi almak için değil, hayatı boyunca büyük kazılara imza atacağı hangi bilim dalının eğitimini almak için gitmişti?"},
            ],
            "Sorbonne'da arkeoloji okumuştu hakikaten, eskrim hobisi ve spor branşıymış.",
            "Sorbonne'da aldığı arkeoloji eğitimi ile olimpiyat oyunlarındaki eskrim sporculuğunu ayrı alanlar olarak yerli yerine koydun. Bu ayrım ışığında Türk spor tarihinde gerçekleştirdiği o tarihî öncülüğe bakabilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Binicilik değil eskrimle katıldı (A yanlış), Sorbonne'da arkeoloji okudu (B yanlış), arkeoloji de olimpiyat dalı değil (E yanlış) diye üçünü eledim."},
                {"role": "assistant", "content": "Branşı ve akademik alanını bilerek üç seçeneği hemen temizlemişsin. Kalan iki şıktan C olimpiyata tamamen kendi başvurusuyla gittiğini söylüyor; oysa 1936 Berlin'e bizzat Atatürk'ün isteği üzerine katıldığına göre Halet Çambel Türk spor tarihinde hangi ilki başarmıştır?"},
            ],
            "Atatürk'ün isteğiyle Suat Fetgeri Aşeni ile birlikte ilk kadın sporculardan olmuştu; yani ilk Türk kadın olimpiyat sporcusu şıkkı doğru.",
            "Oyunlara kişisel başvuruyla değil Atatürk'ün yönlendirmesiyle katılması son çeldiriciyi de ortadan kaldırıyor. Suat Fetgeri Aşeni ile birlikte Türk kadın sporcuların olimpiyat sahnesindeki başlangıcını anlatan yargıyı değerlendirebilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "C seçeneği ile D seçeneği arasında kaldım; Atatürk istemeden önce kendisi spor yaptığı için kendi başvurusu sayılmaz mı?"},
                {"role": "assistant", "content": "Eskrim ve binicilikle kendi merakıyla ilgilenmiş olsa da 1936 Berlin Olimpiyatları'na katılımı doğrudan kendi bireysel başvurusuyla değil, Atatürk'ün Türk kadınının uluslararası alanda temsil edilmesini isteyen özel teşviki ve talimatıyla gerçekleşmiştir. Bu durumda tarihî unvanını anlatan seçenek hangisi olur?"},
            ],
            "Atatürk'ün isteğiyle gittiği için 'kendi başvurusuyla' ifadesi yanlış kalıyor; ilk kadın sporcu unvanı kesin doğruymuş.",
            "1936 Berlin Olimpiyatları'na kendi başvurusuyla değil doğrudan Atatürk'ün isteği üzerine katıldığını netleştirmen belirleyici oldu; bu katılımla Türk spor tarihinde kazandığı öncü konum hangi seçenekte yer alıyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Arkeolojide Karatepe kazılarıyla dünya çapında ünlendiği için olimpiyatta da o alanda ödül almış olabilir mi deyip E'yi seçtim."},
                {"role": "assistant", "content": "Karatepe-Aslantaş kazıları Halet Çambel'in önemli bir bilim başarısıdır; fakat olimpiyat oyunları kazı alanında değil spor branşlarında düzenlenir. Berlin 1936'ya eskrimci olarak katıldığına göre buradaki tarihî öncülüğü sence neydi?"},
            ],
            "Olimpiyat spor organizasyonu olduğuna göre arkeoloji madalyası diye bir şey zaten olamazmış.",
            "Sorbonne'da arkeoloji öğrenimi görüp önemli kazılara imza atması bilim hayatını, 1936 Berlin'deki eskrim müsabakaları ise spor tarihindeki öncülüğünü oluşturur; bu spor başarısını anlatan cümle soruyu yanıtlar.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm D çıktı. Hem değerli bir arkeolog hem de 1936 Berlin Olimpiyatları'nda ilk Türk kadın sporcularımızdan biriymiş."},
                {"role": "assistant", "content": "Sorbonne Üniversitesi'nde arkeoloji öğrenimi gören Halet Çambel, 1936 yılında Atatürk'ün isteği üzerine eskrim dalında Berlin Olimpiyatları'na katılarak olimpiyatlara katılan ilk Türk kadın sporcu unvanını aldı (Suat Fetgeri Aşeni ile birlikte). Diğer şıklar branşı, okuduğu bölümü veya davet sebebini çarpıttığı için doğru cevap D şıkkıdır."},
            ],
            "Branşının eskrim, bölümünün arkeoloji ve 1936 yılının Berlin olduğunu iyice öğrendim.",
            "Sorbonne Üniversitesinde arkeoloji eğitimi alan Halet Çambel, 1936'da Atatürk'ün isteği üzerine eskrim dalında Berlin Olimpiyatları'na katılarak olimpiyatlara katılan ilk Türk kadın sporcu unvanını aldığı için doğru cevap D şıkkıdır.",
        ),
    ],
    "authoring-055": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Büyük Millet Meclisi açıldıktan sadece on gün sonra 3 Mayıs 1920'de neden hemen Sağlık Bakanlığını kurdu?",
            "Büyük Millet Meclisi 23 Nisan 1920'de açılır açılmaz savaş koşullarında salgın hastalıkların ve yüksek ölümlerin önünü kesmek, sadece şehirlerle kalmayıp köylere kadar sağlık hizmeti götürmek için merkezî bir örgütlenmeye ihtiyaç duydu; bu nedenle 3 Mayıs 1920'de Sağlık (Sıhhiye) Bakanlığı kurularak dağınık sağlık işleri birleştirildi. Köylere kadar uzanan bu sağlık örgütlenmesinin temel amacını hangi seçenek ifade ediyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Belediyeler ve il özel idareleri halka yakın olduğu için sağlık hizmetlerini yerel yönetimlere bırakmak amacıyla kurulmuştur deyip D'yi seçtim."},
                {"role": "assistant", "content": "Bir bakanlığın merkezî düzeyde kurulmasının amacı yetkiyi yerel yönetimlere dağıtmak değil, tam tersine yurt genelinde dağınık yürüten sağlık çabalarını tek bir merkezî yönetim altında toparlamaktır. Üstelik yalnız şehirlerle sınırlı kalmayıp köylere kadar yayılmak için nasıl bir örgütlenme kuruldu?"},
            ],
            "Bakanlık kurmak yetkiyi dağıtmak değil, tam aksine merkezden tek çatı altında toplamakmış.",
            "Hizmeti yerel yönetimlere bırakmakla merkezî bir bakanlık kurmak arasındaki kurumsal farkı netleştirdin. 3 Mayıs 1920'de sağlık çalışmalarını tek elde toplayarak halk sağlığını koruma amacını anlatan yargıya odaklan.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Yalnızca şehirler değil köyler de hedeflendi (A yanlış), bulaşıcı hastalıklarla mücadele sınırlandırılmak değil artırılmak istendi (B yanlış), Cumhuriyet 1923'teydi (E yanlış)."},
                {"role": "assistant", "content": "Kırsal kapsamı, salgın mücadelesini ve 1920-1923 kronolojisini doğru kurarak üç seçeneği elemişsin. Kalan yerel yönetimlere bırakma seçeneği de bakanlık kurma mantığına ters düştüğüne göre geriye kalan merkezî amaç hangisidir?"},
            ],
            "Köyler dahil tüm halkın sağlığı için hizmetleri merkezî bir çatıda toplamak kalıyor.",
            "Savaş şartlarında salgın hastalıkları durdurmak ve sağlık hizmetini köylere dek yaygınlaştırmak için dağınık çabaların merkezî bir bakanlık çatısında birleştirilmesi gerekiyordu; bu kapsayıcı amacı belirten ifadeye yönelebilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A ile C arasında kaldım; ilk kurulan bakanlık kısıtlı bütçeyle önce şehir hastanelerinden başlamamış mıdır?"},
                {"role": "assistant", "content": "Elbette fiilî imkânlar zamanla gelişmiştir ama devletin 3 Mayıs 1920'deki kuruluş programındaki temel ilkesi 'yalnızca şehirlere değil köylere kadar sağlık hizmeti götürebilmek' ve halkın tamamını bulaşıcı hastalıklara karşı korumaktı. Bu nedenle yalnızca şehirlerle sınırlayan ifade yerine, köylere kadar tüm halkın sağlığını hedefleyen bu merkezî amaç hangi seçenekte veriliyor?"},
            ],
            "'Yalnızca şehirlerde' değil, köylere kadar hizmeti yaygınlaştırma ilkesi varmış başından beri.",
            "Kuruluş döneminde imkânlar sınırlı kalsa da temel program şehirlerin yanında kırsalı da kapsıyordu. Bu daraltıcı yaklaşımı eleyerek toplumun bütününe yönelik sağlık hizmetini öne çıkaran ifadeye yönelebilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Mustafa Kemal Cumhuriyeti kuran cumhurun sağlıklı olmasını istediği için Sağlık Bakanlığı Cumhuriyetin ilanını hızlandırmak amacıyla açıldı deyip E'yi seçtim."},
                {"role": "assistant", "content": "Atatürk'ün Cumhuriyet'i kuran yurttaşların sağlıklı olmasına verdiği önem doğrudur ama 3 Mayıs 1920 tarihi Cumhuriyet'in ilanından üç buçuk yıl öncedir ve yeni kurulan meclis ilk kabinesinde (İcra Vekilleri Heyeti) doğrudan halkın salgınlardan ölmesini azaltmak gibi acil bir sağlık hedefiyle hareket etmiştir. Siyasi rejimi hızlandırma gibi ilgisiz bir iddiayı bırakınca, bulaşıcı hastalıklarla mücadele ve sağlık hizmetini yaygınlaştırma amacı hangisinde öne çıkıyor?"},
            ],
            "Sağlık kurumunun kuruluş sebebi siyasi rejim ilanını hızlandırmak değil, acil salgın ve toplum sağlığı ihtiyacıymış.",
            "Cumhuriyetin ilanından üç yıl önce atılan bu adım doğrudan savaş koşullarındaki salgınlara ve hekim ihtiyacına yanıt veriyordu; siyasi takvimi ilgilendirmeyen bu sağlık gerekçesini veren yargıya bakabilirsin.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm C çıktı. 1920 gibi erken bir savaş yılında bile Sağlık Bakanlığının kurulması çok dikkat çekiciymiş."},
                {"role": "assistant", "content": "23 Nisan 1920'de TBMM'nin açılmasından hemen sonra 3 Mayıs 1920'de Sağlık Bakanlığı kurularak bulaşıcı hastalıklarla savaşmak, köylere kadar ulaşmak ve dağınık sağlık hizmetlerini tek çatı altında toplayıp halkın sağlığını korumak amaçlanmıştır. Diğer şıklar hizmeti daraltan veya ilgisiz iddialar taşıdığından doğru cevap C şıkkıdır."},
            ],
            "İcra Vekilleri Heyeti kurulur kurulmaz bu bakanlığa yer verilmesi halk sağlığına verilen önemi gösteriyormuş.",
            "3 Mayıs 1920'de Sağlık Bakanlığı, bulaşıcı hastalıklarla mücadele ederek ölümleri azaltmak ve köylere kadar ulaşmak üzere sağlık hizmetlerini tek çatı altında toplayarak halkın sağlığını korumak amacıyla kurulduğu için doğru cevap C şıkkıdır.",
        ),
    ],
    "authoring-060": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "İki dünya savaşı arasındaki dönemde Milletler Cemiyeti dünya barışını koruyabildi mi?",
            "I. Dünya Savaşı sonunda barışı korumak üzere kurulan Milletler Cemiyeti, büyük devletlerin çıkarlarına sıkıştığı için 1930'larda Japonya'nın Mançurya işgali, İtalya'nın Habeşistan saldırısı ve Almanya'nın silahlanması karşısında somut hiçbir yaptırım uygulayamadı; ortak güvenlik ve silahsızlanma girişimleri çöktü ve II. Dünya Savaşı önlenemedi. Cemiyetin barışı koruma ve saldırganları durdurma konusundaki bu başarısızlığını en doğru özetleyen yargı hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Avrupa devletleri kurup yönettiği için yalnızca Avrupa devletleri arasındaki sorunlarla ilgilenmiştir deyip B'yi düşündüm."},
                {"role": "assistant", "content": "Cemiyetin merkezinin İsviçre'nin Cenevre kentinde olması ve Avrupalı galiplerin ağır basması öyle düşündürse de Milletler Cemiyeti Asya'daki Mançurya krizinden Afrika'daki Habeşistan saldırısına, Orta Doğu'daki Musul Sorunu'ndan Hatay'a kadar Avrupa dışı pek çok meseleye baktı. Sorunun ölçtüğü şey ilgi alanı değil, krizleri durdurup durduramadığıdır; başarısını nasıl niteleyebiliriz?"},
            ],
            "Asya, Afrika ve Türkiye sınırlarıyla da ilgilenmiş ama saldırganları durdurmakta başarılı olamamış.",
            "Cemiyetin Avrupa dışındaki bunalımlara da el attığını görüp meseleyi coğrafi sınırların ötesine taşıdın. Asıl belirleyici nokta saldırgan adımlar karşısındaki yaptırım gücü olduğundan bu etki düzeyini değerlendiren ifadeye bak.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "II. Dünya Savaşı çıktığına göre silahsızlanmayı gerçekleştiremedi (A yanlış); Locarno ve Briand-Kellogg da sonrasındaydı, onları iptal etmek için kurulmadı (D, E yanlış)."},
                {"role": "assistant", "content": "II. Dünya Savaşı sonucundan giderek A'yı ve kronolojiyle 1925 Locarno ile 1928 Briand-Kellogg seçeneklerini çok iyi elemişsin. Kalan iki şık arasında Milletler Cemiyeti'nin saldırgan ülkelere karşı yaptırım gücünü doğrudan değerlendiren cümle hangisidir?"},
            ],
            "Yalnızca Avrupa'yla ilgilenmediğine göre yaptırımlarda ve kriz çözümünde etkisiz kalması doğru yargıymış.",
            "Musul'dan Mançurya ve Habeşistan'a kadar Avrupa dışı dosyalara da bakan Cemiyet, büyük devletlerin çıkarları nedeniyle saldırganlara yaptırım uygulayamadı; bu etkisizliği özetleyen yargı aradığımız cevaptır.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B seçeneği ile C seçeneği arasında kaldım; zaten Avrupa dışı sömürgelere karışmıyor gibi görünmüyor muydu?"},
                {"role": "assistant", "content": "Hatırlarsan Musul Sorunu'na (Irak) baktı, Türkiye 1932'de üye oldu, ayrıca Japonya'nın Çin'deki Mançurya'yı ve İtalya'nın Afrika'daki Habeşistan'ı işgalini görüştü; yani yalnızca Avrupa ile sınırlı kalmadı. Asıl belirleyici özelliği ise Japonya, İtalya ve Almanya saldırganlığı karşısında ne yapabildiği değil mi?"},
            ],
            "Musul'a, Mançurya'ya, Habeşistan'a bakmışsa Avrupa'yla sınırlı kalmamış; ama yaptırımlarda yetersiz kalmış.",
            "Avrupa dışındaki gelişmelerle de ilgilendiğini hatırladığında coğrafi sınırlama iddiası eleniyor; Milletler Cemiyetinin saldırgan devletler ve uluslararası krizler karşısındaki gerçek konumunu anlatan değerlendirme hangisi oluyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "1920'lerden itibaren barış dönemi yaşandığı için kuruluş amacına ulaşıp silahsızlanmayı tam gerçekleştirdi diye A'yı işaretledim."},
                {"role": "assistant", "content": "1925 Locarno ve 1928 Briand-Kellogg paktları geçici bir yumuşama havası yarattıysa da 1930'lara gelindiğinde Almanya hızla silahlandı, İtalya Habeşistan'a saldırdı ve 1939'da II. Dünya Savaşı patlak verdi. Bu tablo karşısında silahsızlanmanın tam gerçekleştiği söylenebilir mi?"},
            ],
            "II. Dünya Savaşı'nın çıkması zaten silahsızlanma ve ortak güvenliğin tamamen başarısız olduğunu kanıtlıyor.",
            "1925 Locarno ve 1928 Briand-Kellogg paktlarıyla oluşturulan barış ortamının 1930'larda bozulmasıyla silahsızlanma iddiası geçersiz kalıyor; Cemiyetin krizler karşısındaki durumunu özetleyen yargı sence hangisidir?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm C çıktı. 1930'larda Almanya, İtalya ve Japonya'yı durduramaması Cemiyetin sonunu hazırlamış demek ki."},
                {"role": "assistant", "content": "I. Dünya Savaşı'nın galip devletlerince kurulan Milletler Cemiyeti ortak güvenlik ve silahsızlanma girişimlerinde başarı sağlayamamış, özellikle 1930'larda uluslararası sorunların çözümünde ve saldırgan ülkelere karşı yaptırımlarda etkisiz kalmıştır. Diğer şıklar tarihî verilerle çeliştiğinden doğru cevap C şıkkıdır."},
            ],
            "Locarno ve Briand-Kellogg paktlarının barışı da 1930'larda bozulup yerini savaşa bırakmış.",
            "Milletler Cemiyetinin ortak güvenlik ve silahsızlanma çabaları başarısız olmuş, 1930'larda barış ortamı bozulurken cemiyet uluslararası sorunların çözümünde ve saldırgan ülkelere karşı yaptırımlarda etkisiz kaldığı için doğru cevap C şıkkıdır.",
        ),
    ],
    "authoring-063": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "II. Dünya Savaşı bitince Türkiye neden hemen ABD öncülüğündeki Batı Bloku'na yakınlaştı?",
            "II. Dünya Savaşı'nın bitiminde Sovyetler Birliği, Türkiye'den Kars ve Ardahan bölgesiyle birlikte Boğazlarda askerî üs talebinde bulunarak ciddi bir güvenlik tehdidi oluşturdu. Bu doğrudan baskı karşısında Türkiye'nin Batı Bloku'na yönelmesine yol açan somut etken hangi seçenekte veriliyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Soğuk Savaş döneminde bloklara girmeyen Bağlantısızlar Hareketi olduğu için Türkiye de o yüzden Batı Bloku'na yönelmiştir diye A'yı düşündüm."},
                {"role": "assistant", "content": "Bağlantısızlar Hareketi 1955 Bandung sonrası iki blokun da dışında kalmak isteyen ülkelerin hareketidir ve Türkiye buna katılmadığı gibi Batı'ya yönelişini bundan çok önce, 1945-1947 arasında yaşamıştır. Türkiye'yi ABD eksenine iten doğrudan komşu ülke tehdidi neydi?"},
            ],
            "Bağlantısızlar sonraymış ve zaten Batı Bloku dışındaymış; 1945 hemen sonrası komşu tehdidiymiş.",
            "Bağlantısızlar Hareketi hem blokların dışında kalmayı hedefliyordu hem de 1945 sonrasındaki bunalımdan yıllar sonra ortaya çıktı. Türkiye'yi Batı ittifakına yönelten o dönemki Sovyet toprak ve üs baskısına odaklanabilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Marshall Planı Türkiye'yi dışarıda bırakmadı tam tersine destek verdi (B yanlış), BM'den çekilmedik kurucu üyeydik (C yanlış), Locarno da 1925'teydi (E yanlış)."},
                {"role": "assistant", "content": "Marshall yardımını, BM kurucu üyeliğimizi ve Locarno yılını kusursuz hatırlayarak üç çeldiriciyi elemişsin. Bağlantısızlar da iki blok dışı bir hareket olduğuna göre Türkiye'yi güvenlik için ABD eksenine yaklaştıran somut tehdit kalan hangi seçenekte yazılı?"},
            ],
            "Sovyetlerin Kars, Ardahan ve Boğazlarda üs istemesi Türkiye için birincil güvenlik tehdidiymiş.",
            "Marshall yardımları, BM kurucu üyeliği ve Bağlantısızlar çizgisi kronolojik olarak diğer iddiaları çürütüyor; Türkiye'nin güvenlik arayışını tetikleyen bu somut sınır ve Boğazlar tehdidini veren ifadeye yönelebilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B seçeneği ile D seçeneği arasında kaldım; Marshall Planı'nda ilk başta Türkiye'nin yardım alıp almadığı tartışılmamış mıydı?"},
                {"role": "assistant", "content": "1947 Truman Doktrini ve ardından 1948 Marshall Planı kapsamına Türkiye de dâhil edilip yardım aldı; kaldı ki yardımdan dışlanmak bir ülkeyi o ülkenin blokuna yaklaştıran değil uzaklaştıran bir neden olurdu! Tersine Türkiye'yi ABD'den ve Batı Bloku'ndan güvenlik arayışına iten ağır sovyet talebi hangisidir?"},
            ],
            "Dışarida kalmak yaklaştırmazdı zaten, ayrıca Türkiye de Marshall yardımına dahil edilmiş; yaklaştıran sebep kuzeydeki üs talebiymiş.",
            "Hem yardım programına katılım bilgisini hem de neden-sonuç ilişkisini düzeltince aradaki belirsizlik ortadan kalkıyor. Güvenlik arayışını tetikleyen doğu sınırımız ve Boğazlar üzerindeki o talebi anlatan ifadeye yönelebilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Birleşmiş Milletler kurulduktan sonra işe yaramadığı için Türkiye BM'den çekilip ABD ile ittifaka girdi sanıp C'yi seçtim."},
                {"role": "assistant", "content": "Türkiye 1945'te kurucu üyesi olduğu Birleşmiş Milletlerden hiçbir zaman çekilmedi; aksine BM içinde aktif kalarak Kore'ye bile asker gönderdi ve paralel biçimde NATO/Batı güvenliğine yöneldi. Türkiye'yi bu yönelişe zorlayan asıl dış tehdit doğu sınırlarımız ve Boğazlarla ilgili hangi talepti?"},
            ],
            "BM'den hiç çekilmemişiz; doğu sınırından ve Boğazlardan gelen toprak-üs talebi bizi NATO ve Batı'ya itmiş.",
            "Türkiye 1945'te kurucu üyeleri arasında yer aldığı Birleşmiş Milletlerden ayrılmadı; aksine doğu illeri ve Boğazlar üzerindeki baskı karşısında Batı güvenliğine yöneldi. Bu doğrudan tehdidi dile getiren yargı üzerinde durabilirsin.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm D çıktı. Truman Doktrini ve Marshall Planı da tam bu Sovyet baskısının ardından Türkiye'ye gelmiş değil mi?"},
                {"role": "assistant", "content": "II. Dünya Savaşı sonrasında SSCB'nin Kars ve Ardahan bölgesi ile Boğazlarda üs talebinde bulunması Türkiye için en ciddi güvenlik tehdidini oluşturdu ve Türkiye ABD eksenli Batı Bloku'na yönelerek Truman Doktrini ile Marshall Planı yardımlarına katıldı. Diğer şıklar tarihî gerçeğin tersini söylediği için doğru cevap D şıkkıdır."},
            ],
            "1945 tehdidinin 1947 Truman Doktrini ve NATO yolunu açması çok net bağlanıyor.",
            "II. Dünya Savaşı sonrasında SSCB'nin Kars ve Ardahan bölgesi ile Boğazlarda üs talebinde bulunması Türkiye için en önemli güvenlik tehdidini oluşturmuş ve Türkiye'yi ABD eksenli Batı Bloku'na yönelttiği için doğru cevap D şıkkıdır.",
        ),
    ],
    "authoring-074": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "1918 İspanyol gribinin yayılma genişliği ve ölümcüllüğü nasıldı?",
            "Mayıs 1918'de ortaya çıkıp 1920'ye kadar süren İspanyol gribi yalnızca tek bir kıtada kalmadı; I. Dünya Savaşı asker hareketleriyle bütün dünyaya yayılıp o dönemin küresel nüfusunun yaklaşık üçte birini (yaklaşık 500 milyon insanı) etkiledi ve diğer grip salgınlarından çok daha yüksek bir vaka-ölüm oranına yol açtı. Seçenekler arasında bu salgının küresel yayılımını ve ölçeğini hatasız veren bilgi hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Dünyada çok yaygın olan mevsimsel griplere benzediği için ölüm oranı diğerlerinden düşüktür sanıp B şıkkını işaretledim."},
                {"role": "assistant", "content": "İspanyol gribini tarihin en ölümcül salgınlarından biri yapan özellik tam tersidir: vaka-ölüm oranı sıradan grip salgınlarından yüzde 2,5'ten fazla daha yüksekti ve 50 ila 100 milyon insanın ölümüne yol açtı. Bu ölüm oranıyla birlikte düşündüğünde küresel yayılımı doğru anlatan şık hangisidir?"},
            ],
            "50-100 milyon ölüme yol açtıysa ölüm oranı elbette düşüktü denemez; küresel yayılımı çok genişmiş.",
            "Vaka-ölüm oranının diğer grip salgınlarından yüksek olması ve 50 ila 100 milyon kişinin ölümü o çeldiriciyi geçersiz kılıyor; salgının dünya nüfusundaki gerçek yayılma boyutunu veren yargı hangisi oluyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Kansas'tan Avrupa'ya her kıtaya yayıldığı için yalnızca Avrupa kıtasında değil (A yanlış), ilk vaka 1918'deydi (C yanlış), ölüm oranı yüksekti (B yanlış)."},
                {"role": "assistant", "content": "Yayılım coğrafyasını, başlangıç yılını ve ağır ölüm oranını hatırlayarak üç çeldiriciyi elemişsin. Kalan iki şık içinde salgın sonrası virüsün gen yapısının kuş gribi genleriyle güncellendiği saptandığına göre virüs sabit kalmamış demektir; o hâlde küresel bulaşma oranı hangisinde veriliyor?"},
            ],
            "Gen yapısı güncellendiyse sabit kalmamış; küresel nüfusun üçte birine (500 milyon kişiye) bulaşması doğruymuş.",
            "Virüs genlerinin sonraki kuşaklarda kuş gribi genleriyle değişmesi sabitlik iddiasını boşa çıkarıyor; başlangıç yılı ve ölüm oranı da elendiğinde küresel bulaşma oranını veren yargı öne çıkıyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "C seçeneği ile E seçeneği arasında kaldım; I. Dünya Savaşı 1914'te başladığı için grip de 1918'den önce başlamış değil miydi?"},
                {"role": "assistant", "content": "Savaşın erken yılıyla salgının başlangıç tarihi karışabiliyor: tarih kitaplarındaki verilere göre İspanyol gribinin bilinen ilk vakası 4 Mayıs 1918'de, son vakası ise Mayıs 1920'de görüldü; yani 1918'den önce başlamış değildir. Buna karşılık yaklaşık 500 milyon insana bulaşmasını söyleyen oran hangisidir?"},
            ],
            "İlk vaka Mayıs 1918'deymiş, 1914'te değil; yaklaşık 500 milyon kişi de o dönemki nüfusun üçte biri oluyor.",
            "Bilinen ilk vakanın 4 Mayıs 1918'de görülmesiyle başlangıç tarihine dair şüphe ortadan kalkıyor; salgının o dönemki dünya nüfusunun ne kadarına ulaştığını doğru belirten seçenek hangisidir?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Aynı salgın kendi adıyla anıldığına göre virüsün gen yapısı hiç değişmeden kalmıştır deyip D'yi seçtim."},
                {"role": "assistant", "content": "Salgın sonrası yapılan modern bilimsel araştırmalar, İspanyol gribi virüsündeki kilit genlerin daha sonraki kuş gribi virüsü genleriyle güncellenip değiştiğini ortaya koymuştur; yani 'hiç değişmemiştir' yargısı yanlıştır. Bunun yerine salgının o dönemdeki dünya nüfusunda ulaştığı büyüklüğü hangi ifade doğru aktarıyor?"},
            ],
            "Virüsün genetik yapısı da değişiyormuş demek ki; sabit kaldığını söylemek bilimsel olarak yanlışmış.",
            "Virüsün genetik olarak değişim geçirdiğini görünce sabit kaldığı yönündeki yanlış varsayımı eledin. Şimdi salgının küresel ölçekte ne kadar geniş bir nüfusa yayıldığını veren orana odaklanabilirsin.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıktı. O dönem dünya nüfusu yaklaşık 1,5 milyar civarında olduğundan 500 milyon gerçekten üçte birine denk geliyormuş."},
                {"role": "assistant", "content": "4 Mayıs 1918'den Mayıs 1920'ye kadar süren İspanyol gribi tüm dünyaya yayılarak o dönemki dünya nüfusunun yaklaşık üçte birine (yaklaşık 500 milyon kişiye) bulaşmış ve 50-100 milyon ölüme yol açmıştır; ayrıca virüs genleri sonraki kuşaklarda güncellenmiştir. Bu nedenle doğru yanıt E şıkkıdır."},
            ],
            "Salgının büyüklüğünü rakamla düşününce hiç unutulmayacak gibi.",
            "4 Mayıs 1918 ile Mayıs 1920 arasında etkili olan ve virüs genleri sonradan güncellenen İspanyol gribi, yüksek vaka-ölüm oranıyla birlikte o dönemki dünya nüfusunun yaklaşık üçte birine (yaklaşık 500 milyon kişiye) bulaştığı için doğru cevap E şıkkıdır.",
        ),
    ],
    "authoring-077": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Eski Mısır hukukundan günümüze yazılı kanun metinleri kaldı mı, neleri kapsıyordu?",
            "Eski Mısır'da firavunlar adaleti sağlamakla yükümlüydü ve hukuk kuralları önemsenirdi; ancak bu kuralların yazılı olduğu özgün kanun derlemeleri günümüze tam hâliyle ulaşamadı. Buna rağmen geç dönem sözleşmelerinden Mısır hukukunun mülkiyet, miras, aile hukuku konularını düzenlediği ve ağır suçlara idam-hapis, hafiflere bedensel cezalar verdiği tespit edilmiştir. Geç dönem sözleşmelerinden ulaşılan bu bilgilere uygun düşen doğru yargı seçeneklerden hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Mısır'dan çok fazla papirüs ve hiyeroglif kaldığı için kanun metinleri eksiksiz biçimde günümüze ulaşmıştır sanıp A şıkkını işaretledim."},
                {"role": "assistant", "content": "Mezopotamya'dan Hammurabi steli ve Hitit tabletleri gibi derli toplu kanun metinleri günümüze kalmış olsa da Eski Mısır'ın toplu kanun kodları günümüze eksiksiz ulaşmamıştır; hukukun ilkelerini ancak geç dönemlere ait bireysel sözleşme belgelerinden çıkarabiliyoruz. Buna göre Mısır hukukuyla ilgili doğru bilgi hangi şıktadır?"},
            ],
            "Demek ki Mezopotamya ve Hititler gibi eksiksiz kanun metni kalmamış Mısır'dan, sözleşmelerden çıkarılmış ilkeler!",
            "Mısır'dan derlenmiş yazılı kanun metinlerinin günümüze ulaşmadığını fark etmenle o iddia düşüyor; buna karşılık geç dönem sözleşmelerinden tespit edilen hukuk alanlarını sıralayan ifade hangisi oluyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Hukuk önemsendiği için B yanlış, ağır suçlar hapis ve idam olduğu için C yanlış, firavunlar da adalet sağladığından E yanlış."},
                {"role": "assistant", "content": "Ceza türlerini ve firavunun adalet görevini bilerek üç yanlış seçeneği başarıyla ayıklamışsın. Kalan iki şık içinde eksiksiz kanun metinleri günümüze ulaşamadığına göre, sözleşmelerden tespit edilen temel hukuk alanları hangisidir?"},
            ],
            "Özel sözleşmelerden de anlaşılacağı üzere mülkiyet, miras ve aile hukuku varmış.",
            "Derlenmiş kanun metinleri eksiksiz ulaşmasa da geç dönem sözleşmeleri Mısır toplumunda özel hukuk ilişkilerinin işlediğini kanıtlıyor. Mülkiyet, miras ve aile alanlarını birlikte sıralayan yargıyı değerlendirebilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "C seçeneğindeki cezalandırmayla D seçeneği arasında kaldım; Eski Mısır'da ağır cezalarda da kırbaçlama yok muydu?"},
                {"role": "assistant", "content": "Kırbaçlama ve sakatlama Eski Mısır hukukunda elbette vardı ama kaynakların ayrımına göre bunlar 'hafif suçlara' verilen cezalardı; adam öldürme veya tapınak soygunu gibi 'ağır suçlar' ise hapis ve idamla cezalandırılıyordu. 'Yalnızca kırbaçlamayla' daraltması hatalı olduğuna göre doğru şık hangisi kalır?"},
            ],
            "Ağır suçlarda hapis ve idam, hafif suçlarda kırbaçlama uygulanıyormuş demek.",
            "Suçların ağırlığına göre uygulanan ceza türlerini ayırmanla yalnızca kırbaçlama iddiası geçersiz kaldı. Geriye dönüp sözleşmelerden izlenebilen özel hukuk alanlarını belirten ifadeyi inceleyebilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Firavun tanrı-kral olduğu için yargı işini yalnızca rahiplere bırakmıştır, kendisinin adalet görevi yoktur diye E'yi seçtim."},
                {"role": "assistant", "content": "Eski Mısır'da firavunun en temel sorumluluğu evrensel adalet olan Maat düzenini sağlamak ve kanunları koymaktı; görevliler ancak onun adına hareket ederdi. Bu adalet görevi göz önüne alındığında hukukun hangi alanları kapsadığı söylenebilir?"},
            ],
            "Maat düzeni ve adaleti bizzat firavunun sorumluluğundaymış hakikaten.",
            "Kanun yapmak ve adaleti sağlamak bizzat firavunun görevi olduğu için o olumsuz yargı geçersiz kalıyor; Eski Mısır hukukunda düzenlendiği bilinen özel hukuk alanları hangi seçenekte yer alıyor?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm D çıktı. Demek yazılı kodları tam kalmasa da geç dönem sözleşmeleri sayesinde mülkiyet, miras ve aile hukuku kurallarını biliyormuşuz."},
                {"role": "assistant", "content": "Eski Mısır'da firavunların adalet sağlama görevi olmasına ve hukukun önemsenmesine karşın kanun metinleri günümüze ulaşmamış, ilkeler geç dönem sözleşmelerinden anlaşılmıştır. Ağır suçlara hapis ve idam verilirken hukukta mülkiyet, miras ve aile hukukuna ilişkin hükümler yer aldığı için doğru cevap D şıkkıdır."},
            ],
            "Hem sözleşme kanıtı hem de kapsadığı üç alan bir arada akılda kalıcıymış.",
            "Eski Mısır'da yazılı kanun metinleri günümüze ulaşmasa da geç dönem sözleşmeleri hukuk kurallarının önemsendiğini göstermiş ve bu kanunlarda mülkiyet, miras ve aile hukukuna ilişkin hükümlerin yer aldığı tespit edildiği için doğru cevap D şıkkıdır.",
        ),
    ],
    "authoring-080": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Kavimler Göçü öncesindeki Germen kavimleri nasıl bir yaşam tarzına sahipti, şehirleşmişler miydi?",
            "Roma İmparatorluğu'nun kuzeyindeki topraklarda yaşayan Ostrogot, Frank, Vizigot, Vandal ve Burgund gibi Germen boyları şehir uygarlığından uzakta, ormanları temizleyerek tarım yapan ya da ovalarda sürü güdüp avlanan çiftçi ve çoban topluluklarıydı. Seçenekler arasında Germen kavimlerinin bu kırsal yaşam biçimini anlatan ifade sence hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Avrupa'nın ortasında yaşadıkları için büyük ticaret şehirleri kurmuşlardır sanıp A şıkkını seçtim."},
                {"role": "assistant", "content": "Şehir ve ticaret uygarlığı o çağda Akdeniz dünyasında yani Roma İmparatorluğu'nda gelişmişti; kuzeydeki Germen boyları ise şehir yaşamından uzak kalıp ormanları açarak çiftçilik ve çobanlıkla geçiniyordu. Romalıların onlara küçümseyici bir gözle bakmasının nedeni de bu şehirleşmemiş kırsal yaşamlarıydı; bu toplulukların asıl geçim biçimi hangi seçenekte doğru anlatılıyor?"},
            ],
            "Şehir yaşamı Romalılara aitmiş, Germenler kırsalda tarım ve hayvancılıkla yaşıyormuş.",
            "Akdeniz havzasındaki kent ve ticaret düzeni Roma dünyasına özgüydü; kuzeydeki Germen boyları ise ormanları açarak çiftçilik, çobanlık ve avcılıkla geçiniyordu, bu kırsal yaşam biçimini veren yargıyı tercih edebilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Şehir yaşamından uzak oldukları için A yanlış, Roma'yla çatıştıklarından Roma kültürünü tamamen benimsemediler (E yanlış), gelişmiş denizcilik ve yazılı kanun kodları da yoktu."},
                {"role": "assistant", "content": "Roma kültüründen ve kent ticaretinden uzak yaşamlarını çok iyi yakalamışsın. Çiftçilerden, çobanlardan ve avcılardan oluşan, ormanları açıp ovalarda yaşayan bu toplulukların temel ekonomik dayanağı kalan hangi seçenekte veriliyor?"},
            ],
            "Çiftçiler ve çobanlar deniyorsa tarım ve hayvancılığa dayalı yaşadıkları açıkça ortaya çıkıyor.",
            "Roma kültürünü tamamen benimseme, denizcilik veya büyük ticaret şehirleri bu toplulukların yapısına uymuyor; orman ve ovalardaki çiftçilik ile hayvancılığa dayalı yaşam tarzını anlatan ifadeye yönelebilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B seçeneği ile E seçeneği arasında kaldım; sonradan Roma topraklarına girip Hristiyanlaşınca Roma kültürünü benimsemiş olmadılar mı?"},
                {"role": "assistant", "content": "Kavimler Göçü sonrasında yüzyıllar içinde Roma mirasıyla karıştıkları olduysa da soru ilk aşamadaki Germen kavimlerinin yaşam biçimini soruyor; kaldı ki o seçenek 'tamamen benimsemişlerdir' diyerek kendi örf ve kavim yapılarını tamamen yok sayıyor. Oysa daha baştan şehirlerden uzak yaşayan bu topluluklar nasıl geçiniyordu?"},
            ],
            "'Tamamen benimsemişlerdir' abartılıymış; esas yaşam biçimleri orman ve ovalarda tarım-hayvancılıkmış.",
            "Roma kültürünü tamamen benimseme gibi kesin bir abartıyı dışarıda bıraktığında çeldirici düşüyor; ormanları temizleyip ovalarda yaşayan çiftçi ve çobanların geçim biçimini anlatan ifade hangisi oluyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Kuzey Avrupa deniz kıyılarına yakın yaşadıkları için Vikingler gibi ileri denizcilik geliştirmişlerdir deyip C'yi seçtim."},
                {"role": "assistant", "content": "İlerleyen dönemlerdeki İskandinav denizcileriyle Kavimler Göçü çağındaki kara içi Germen boylarını birbirine karıştırmamak gerekir; Roma sınırının kuzeyindeki bu topluluklar ormanları açıp ovalarda çiftçilik, çobanlık ve avcılıkla geçiniyordu. Bu tablo onların yaşam tarzını nasıl açıklar?"},
            ],
            "O dönemki Germen boyları denizci değil, kara içindeki orman ve ova çiftçileriymiş.",
            "Germen boylarının ileri bir denizcilik topluluğu olmadığını, aksine çiftçilerden, çobanlardan ve avcılardan oluştuğunu görmen yerinde; bu kırsal geçim düzenini veren seçenek hangisinde yer alıyor?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B çıktı. Romalıların uygar, onları ise şehir dışındaki insanlar olarak görmesi de bu kır-kent farkındanmış."},
                {"role": "assistant", "content": "Ostrogot, Frank, Burgund, Vizigot, Vandal ve Süev gibi Germen kavimleri şehir yaşamından uzakta, ormanları temizleyerek tarım ve hayvancılık (çiftçilik, çobanlık, avcılık) yaparak yaşamıştır; bu yüzden ileri denizcilik, şehir ticareti veya yazılı Roma kültürüyle özdeşleştirilemezler. Doğru cevap B şıkkıdır."},
            ],
            "Kavimler Göçü'nden hemen önceki sosyal yapıları böylece çok net görülüyor.",
            "Roma İmparatorluğu'nun kuzeyindeki Germen kavimleri şehir yaşamından uzakta, ormanları temizleyip ovalarda çiftçilik, çobanlık ve avcılıkla geçinen topluluklar olduğundan tarım ve hayvancılığa dayalı yaşam sürdüklerini belirten B şıkkı doğrudur.",
        ),
    ],
}
