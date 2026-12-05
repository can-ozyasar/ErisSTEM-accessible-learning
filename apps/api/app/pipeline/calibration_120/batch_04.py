"""Hand-crafted 6-turn calibration scenarios for Batch 4 (questions B4.1..B4.12)."""
from __future__ import annotations

from typing import Any

from . import sc

BATCH_04: dict[str, list[dict[str, Any]]] = {
    "licensed-215c83fafc3048ce08e3": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Doğu Cephesi'nde Ermenilere karşı alınan galibiyetin ardından imzalanan ilk antlaşma hangisiydi?",
            "Kazım Karabekir Paşa komutasındaki 15. Kolordu'nun Sarıkamış ve Kars'ı kurtarıp ilerlemesi üzerine Ermeniler barış istedi ve 3 Aralık 1920'de BMM'nin ilk askerî ve siyasi zaferini belgeleyen antlaşma imzalandı. Doğu Cephesi'ndeki muharebeleri doğrudan sona erdiren bu ilk antlaşma hangisiydi?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Doğu sınırımızı kesinleştiren antlaşma olduğu için Kars Antlaşması'dır diye B'yi işaretledim."},
                {"role": "assistant", "content": "Kars Antlaşması gerçekten doğu sınırına son şeklini veren belgedir ama 13 Ekim 1921'de, Sakarya Zaferi'nden sonra Kafkas cumhuriyetleriyle imzalandı. Oysa Doğu Cephesi'ndeki muharebelerin bizzat kendi sonucunda 3 Aralık 1920'de Ermenistan'la imzalanan ilk antlaşma hangisiydi?"},
            ],
            "Kars Antlaşması Sakarya sonrasındaymış; Doğu Cephesi savaşının hemen arkasındaki 1920'de imzalananmış.",
            "İki antlaşma arasındaki zaman farkını kurunca tablo netleşiyor; Kars Antlaşması 1921'de doğu sınırını kesinleştirirken, Doğu Cephesi'ndeki muharebeleri sonlandıran belge 3 Aralık 1920'de Ermenistan'la imzalanmıştı. Bu erken tarihli zafer antlaşmasına odaklanabilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Ankara Fransa'yla Güney Cephesi, Mudanya da Batı Cephesi sonrasında olduğu için C ve D'yi eledim."},
                {"role": "assistant", "content": "Güney ve Batı cephelerinin antlaşmalarını yerli yerine koydun. Kalan üç doğu-kuzey antlaşmasından Moskova (Mart 1921) ve Kars (Ekim 1921) Batı Cephesi zaferlerinden sonra Sovyet tarafıyla imzalandı; 3 Aralık 1920'de Kazım Karabekir'in Ermeni zaferi üzerine imzalanan hangisiydi?"},
            ],
            "I. İnönü sonrası Moskova, Sakarya sonrası Kars olduğuna göre 1920 sonundaki ilk zafer antlaşması kalıyor.",
            "Doğu bağlantılı üç antlaşmayı kendi cephe zaferleriyle sıraya koyunca geriye yalnızca 1920 sonundaki anlaşma kalıyor. Kazım Karabekir'in başarısı ardından Ermenistan'la yapılan bu metin, BMM'nin uluslararası alandaki ilk siyasal başarısını da belgelemişti.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneğindeki antlaşmayla E seçeneğindeki Moskova Antlaşması arasında kararsız kaldım."},
                {"role": "assistant", "content": "İkisi de doğu sınırını ve BMM'nin erken başarılarını ilgilendirir ama cepheleri farklıdır: Moskova Antlaşması I. İnönü Zaferi'nin ardından 16 Mart 1921'de Sovyet Rusya ile imzalandı. Sarıkamış ve Kars'ın kurtarılmasıyla doğrudan Ermenilere karşı kapanan Doğu Cephesi antlaşması ise 3 Aralık 1920'de nerede imzalandı?"},
            ],
            "Moskova Batı'daki I. İnönü'nün diplomatik sonucuydu; Doğu Cephesi'ni kapatan 1920 tarihli olan öbürüydü.",
            "Moskova Antlaşması'nın Batı Cephesi'ndeki I. İnönü Zaferi sonrasında imzalandığını ayırt etmen doğru bir adım. Doğu Cephesi'ndeki askerî başarının hemen ardından 3 Aralık 1920'de Ermenistan ile imzalanan ve cepheyi kapatan antlaşma bu açıdan hangisi oluyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Doğu Cephesi'ndeki askerler sonradan Batı'ya kaydırıldığı için oradaki zaferin sonucunu Mudanya belirledi deyip D'yi seçtim."},
                {"role": "assistant", "content": "Doğu Cephesi kapanınca birlik ve mühimmatın Batı'ya aktarılması doğru bir tarihî bilgidir ama bu aktarımı mümkün kılan şey Doğu Cephesi'nin zaten 1920 sonunda kapanmış olmasıydı; Mudanya ise 1922'de Batı Cephesi'nin sonudur. Doğudaki silahları serbest bırakan o 3 Aralık 1920 antlaşması hangisiydi?"},
            ],
            "Birlikler Batı'ya gidebildiyse Doğu 1920'de zaten bir antlaşmayla kapanmış olmalı.",
            "Neden-sonuç ilişkisi gerçekten bu sırayla işliyor; birliklerin Batı'ya kaydırılabilmesi, Doğu Cephesi'nin 1920 sonunda zaten kapanmış olmasına bağlıydı. Cepheyi sonlandırıp güç aktarımı sağlayan 3 Aralık 1920 barışı sorunun cevabını veriyor.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A çıktı, Gümrü Antlaşması. Bu aynı zamanda Sevr'i reddeden ilk uluslararası metin sayılır mı?"},
                {"role": "assistant", "content": "Kazım Karabekir Paşa komutasındaki Türk ordusunun Sarıkamış ve Kars'ı kurtarıp Gümrü'ye yaklaşması üzerine Ermenistan ile 3 Aralık 1920'de Gümrü Antlaşması imzalandı; böylece Millî Mücadele'nin ilk askerî ve siyasi zaferi kazanıldı ve Doğu Anadolu'da Ermeni devleti hayali ile Sevr darbe aldı. Kars ve Moskova 1921'de, Ankara ve Mudanya ise Güney ile Batı cephelerinde imzalanmıştır."},
            ],
            "Hem ilk zafer hem birliklerin Batı'ya kaydırılması böylece mümkün olmuş.",
            "Doğru yanıt A şıkkındaki Gümrü Antlaşması'dır. Kazım Karabekir Paşa komutasındaki Türk ordusunun Sarıkamış ve Kars'ı kurtarıp ilerlemesi üzerine Ermeniler barış istemiş, 3 Aralık 1920'de imzalanan bu antlaşma Doğu Cephesi'ndeki başarının doğrudan sonucu olarak BMM'nin ilk siyasi zaferini sağlamıştır.",
        ),
    ],
    "ai-reviewed-c4c65ab1f4f8bbf441c4": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Ahmet Cevdet Paşa'nın 'ibret almak' dediği şey tarih biliminin hangi yönüne işaret ediyor?",
            "Burada 'ibret almak', geçmişteki hataları ve başarıları anlamlandırarak bugünü kavramak ve gelecekte atılacak adımlara ders çıkarmak demektir. Sence geçmiş yaşantılardan çıkarılan bu derslerin sonraki kuşaklara ışık tutmasını seçeneklerden hangisi karşılıyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Geçmişi tarafsız incelemek gerektiği için A ya da D şıkkındaki objektif değerlendirme gibi geldi."},
                {"role": "assistant", "content": "Tarihçilikte hem dönemin şartlarına bakmak hem de nesnel kalmak elbette esastır; ama Ahmet Cevdet Paşa'nın cümlesine dikkat et: sadece tarih ezberlemeyip 'olayları değerlendirmek ve bu olaylardan ibret almaktır' derken tarafsızlık kuralını mı yoksa geçmişten ders çıkarıp geleceğe yön vermeyi mi vurguluyor?"},
            ],
            "İbret almak nesnellik yönteminden ziyade geçmişten geleceğe ders aktarmakla ilgiliymiş.",
            "Alıntının sonundaki temel eyleme odaklandığında yönteme ilişkin ifadeler kendiliğinden eleniyor. Buradan hareketle, geçmişten çıkarılan derslerin yarınlara taşınmasını öne çıkaran yargıya yönelebilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Parçada belge adı, yer adı ve objektiflik geçmediği için B, C, D elenir ama A ile son şık arasında kaldım."},
                {"role": "assistant", "content": "Metinde yer almayan yöntemsel kavramları isabetli biçimde dışarıda bıraktın. Kalan iki şık arasında Ahmet Cevdet Paşa geçmişi bugünkü koşullara göre mi yargılıyor, yoksa olaylardan 'ibret alıp' geleceğe bir ders mi çıkarıyor?"},
            ],
            "'İbret almaktır' ifadesi açıkça geleceğe ders ve tecrübe aktarmayı kastediyor.",
            "Parçanın sonundaki ibret alma vurgusunu tarihî deneyim aktarımıyla doğru biçimde birleştirdin. Şıklar arasında bu sürekliliği ve ders çıkarmayı anlatan ifade hangisi oluyor?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneğindeki kendi şartları içinde değerlendirmeyle E seçeneğindeki tecrübe aktarımı arasında kaldım."},
                {"role": "assistant", "content": "Sözde 'geçmişte meydana gelen olayları değerlendirmek' geçse de Paşa'nın bunun kendi şartları içinde nasıl yapılacağını anlattığı bir ayrıntı yok; cümlenin vurgu noktası 've bu olaylardan ibret almaktır' kısmında toplanıyor. Tarihten ibret almak hangi iki zaman arasındaki deneyimi birbirine bağlar?"},
            ],
            "Geçmişten ibret alıyorsak geçmişteki tecrübeyi bugüne ve geleceğe taşıyoruz demektir.",
            "Ahmet Cevdet Paşa'nın 'ibret almak' dediği nokta tam bu bağlantıyı kuruyor: tarihi kuru bir yıl bilgisi olmaktan çıkarıp geçmiş birikimi bugüne ve geleceğe taşıyan bir deneyim rehberine dönüştürmek. Bu vurguyu doğrudan karşılayan yargıya yönelebilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "'Sadece filan tarihte olduğunu bilmek değil' dediği için olayları dönem şartlarıyla incelemeyi kastediyor deyip A'yı seçtim."},
                {"role": "assistant", "content": "'Sadece filan tarihte olduğunu bilmek' sözüyle Ahmet Cevdet Paşa kuru tarih ezberini eleştiriyor; hemen ardından yerine koyduğu amaç ise olaylardan 'ibret almaktır'. İbret almak, yaşananların sonuçlarından gelecek için ders çıkarmak değil midir?"},
            ],
            "Kuru kronoloji eleştirisinin ardından gelen hedef 'ibret almak'sa geleceğe ders çıkarma anlamı taşıyormuş.",
            "Cümlenin ilk yarısındaki kuru bilgi eleştirisini aşarak ikinci yarıdaki asıl amaca ulaştın. Geçmişte yaşananların bugüne ve sonrasına ders sunmasını hangi ifade karşılıyor?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıktı, yani geçmiş tecrübelerin geleceğe aktarılmasıymış."},
                {"role": "assistant", "content": "Tarih, yalnızca yaşanmış tarihleri sıralamak değil, geçmiş yaşantılardan bugünü anlamak ve geleceğe yön vermek amacıyla ders çıkarmaktır. Ahmet Cevdet Paşa da olayları değerlendirip 'ibret almak' vurgusuyla geçmiş tecrübelerin geleceğe aktarılması işlevini öne çıkardığı için doğru yanıt E şıkkıdır."},
            ],
            "Diğer şıklardaki belge, mekân, objektiflik ve dönem şartı bu cümlede vurgulanmamış.",
            "Doğru yanıt E şıkkındaki geçmiş tecrübelerin geleceğe aktarılmasıdır. Ahmet Cevdet Paşa'nın tarihi sadece tarih bilmek değil olayları değerlendirip ibret almak şeklinde tanımlaması, tarih biliminin geçmiş yaşantıları bugünü anlamak ve geleceğe yön vermek amacıyla aktarması işleviyle doğrudan örtüşür.",
        ),
    ],
    "ai-reviewed-e2f0b69980ab9312c9f3": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Feodalitede senyörlerin köylüleri hem koruması hem yönetmesi Avrupa'daki devlet otoritesini nasıl etkiledi?",
            "Roma İmparatorluğu yıkılıp merkezi otorite çökünce güvenlik sağlayamayan krallar yetkilerini yerel derebeyleriyle (senyörlerle) paylaşmak zorunda kaldı. Toprak parçalandıkça egemenlik de bölündüğüne göre, merkezi otoritenin zayıflayıp mahalli güç odaklarının öne çıkmasını anlatan ifade hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Senyörler etraflarındaki köylüleri tek çatı altında koruduğu için siyasi birlik sağlanmıştır sanıp A'yı işaretledim."},
                {"role": "assistant", "content": "Her senyörün kendi şatosu ve malikânesi içinde bir otorite kurduğu doğrudur; fakat Avrupa genelinde yüzlerce ayrı senyörün kendi bölgesini yönetmesi güçlü bir merkezi siyasi birlik mi oluşturur yoksa egemenliğin parçalanmasını mı?"},
            ],
            "Her bölgenin başında ayrı bir derebeyi varsa tek merkezli siyasi birlik parçalanmış oluyor.",
            "Küçük malikâne içi düzenle ülke genelindeki siyasi birliği ayırman yerinde; çünkü her senyörün kendi bölgesini yönetmesi merkezî birliği parçalamıştır. Kralların yetkiyi derebeyleriyle paylaşmak zorunda kaldığı bu düzende siyasal ağırlığın hangi odaklarda toplandığını düşünebilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Feodalite kapalı tarım düzeni olduğu için C ile E'yi eledim, kilise de güçlüydü diye B'yi de eledim; A ile D arasında kaldım."},
                {"role": "assistant", "content": "Kapalı tarım yapısını ve kilisenin güçlü konumunu çok doğru saptamışsın. Kalan iki zıt seçenekten biri bütün ülkeyi tek elde toplamayı, diğeri ise kralın yanında veya yerine senyörlerin yani mahalli beylerin kuvvetlenmesini anlatıyor; feodalite hangisini doğurdu?"},
            ],
            "Siyasi birlik Orta Çağ'da yoktu; aksine toprak sahipleri kendi bölgesinde çok güçlenmişti.",
            "Tek merkezli devletin kurulamadığı Orta Çağ tablosunu yerinde bir çerçeveye oturttun. Toprağı yöneten yerel güçlerin ve senyörlerin öne çıkmasını anlatan yargı hangisi?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "C ile D arasında kaldım; senyörler koruma sağlayınca ticaret ve şehirleşme de canlanmamış mıydı?"},
                {"role": "assistant", "content": "Kavimler Göçü sonrası güvensizlik ve para dolaşımının azalması nedeniyle feodal dönemde asıl ekonomi toprağa dayalı kapalı bir tarım düzenine dönüşmüştü; ticaret ve kentler daha çok Haçlı Seferleri ve geç Orta Çağ'da yeniden canlandı. Buna karşılık her senyörün kendi toprağını yönetmesi idari yapıyı nereye taşıdı?"},
            ],
            "Para dolaşımı azalmış ve kapalı tarım yaşanmışsa ticaret hızlanmamış; sadece yerel derebeylikler güçlenmiş.",
            "Kapalı tarım düzeniyle para dolaşımındaki daralmayı hesaba katınca ticaretin canlanması ihtimali kendiliğinden düşüyor. Feodal sistemde her senyörün kendi bölgesini yönetip koruması, merkezi devletin zayıflamasına ve yerel otoritelerin güçlenmesine yol açmıştı.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Köylüler senyörün eline baktığı ve dışarıdan koruma gerektiği için dışa bağımlı ekonomi vardır deyip E'yi seçtim."},
                {"role": "assistant", "content": "Buradaki koruma dış ülkelerden ekonomik yardım almak değil, saldırılara karşı kaleye sığınmakla ilgili askerî korumadır; ekonomik olarak ise her feodal malikâne kendi tüketeceğini kendi üreten, para dolaşımının bulunmadığı kapalı bir yapıya sahipti. O hâlde dış ticaret değil, senyörlerin köylüleri yönetmesinin doğurduğu idari sonuç hangisidir?"},
            ],
            "Malikâne kendi kendine yetiyorsa dışa bağımlı değil kapalıymış; koruyup yönetme de siyasi-idari güç doğuruyormuş.",
            "Askerî koruma ile dışa bağımlı ekonomi arasındaki farkı yerinde ayırdın. Toprak üzerindeki egemenliğin parçalanmasıyla bölgesel otoritelerin güçlenmesini yansıtan şıkka bakman yeterli.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm D çıktı. Krallar yetkilerini derebeyleriyle paylaşmak zorunda kalınca merkezî otorite de zayıflamış oldu değil mi?"},
                {"role": "assistant", "content": "Feodalizmde toprak ve egemenlik parçalanmış, krallar yönetim yetkisini mutlak sadakat beklentisiyle yerel derebeyleriyle paylaşmak zorunda kalmıştı. Bu yapı Avrupa'da siyasi birliği zayıflatıp kapalı tarım ekonomisini yerleştirirken yerel yönetimlerin ve senyörlerin güç kazanmasına yol açmıştır."},
            ],
            "Kilise de bu dönemde toprağa sahip güçlü kurumlardan biriymiş ayrıca.",
            "Doğru yanıt D şıkkındaki yerel yönetimlerin güç kazanmasıdır. Feodalitede toprak ve üzerindeki egemenlik parçalanmış, krallar güvenlik ve yönetim yetkisini yerel senyörlerle paylaşmak zorunda kalmıştır. Köylülerin senyörler tarafından korunup yönetilmesi merkezi birliği zayıflatırken yerel güç odaklarını belirgin biçimde kuvvetlendirmiştir.",
        ),
    ],
    "ai-reviewed-1e8d155ac17d22395683": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Türkçenin yanında Soğdca ve Çince yazıtların dikilmesi bir devlet hakkında nasıl bir çıkarım yaptırır?",
            "Bir devletin resmî veya anıtsal yazıtlarında kendi dilinin yanında komşu ve tüccar halkların dillerini de kullanması, farklı kültürlerle temas hâlinde olduğunu ve birden fazla kültürü bünyesinde veya ilişkilerinde barındırdığını gösterir. Bu açık etkileşimi seçeneklerden hangisi ifade ediyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Türkler kendi dilini diğer dillerden üstün tutup sadece kendilerini yazdıkları için milliyetçi politikalar gütmüştür deyip E'yi seçtim."},
                {"role": "assistant", "content": "Parçayı bir kez daha okuyalım: yazıtlarda 'sadece Türkçe' yok, Türkçenin yanı sıra 'Çince ve Soğdca metinler' de bulunuyor. Farklı milletlerin dillerine aynı yazıtta yer verilmesi tek tipçi bir milliyetçi kapanma mı yoksa uluslararası kültürel çeşitlilik mi gösterir?"},
            ],
            "Aynı yazıtta başka halkların dilleri de varsa sadece kendi dilini dayatma politikası güdülmemiş demek.",
            "Tek dil dayatması yerine çok dilli bir yazıt olduğunu fark etmen doğru bir çıkarım; zira Türkçe yanında Çince ve Soğdca metinlerin yer alması dışa kapalı bir yaklaşımı dışlar. Bu kültürel çeşitlilik ve etkileşimi anlatan yargı sence hangisidir?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Birden çok dil varsa tek dilli toplum (C) ve dışa kapalı izolasyon (A) olamaz deyip ikisini eledim."},
                {"role": "assistant", "content": "Metindeki açık çelişkileri yakalayıp A ve C'yi hemen elemişsin. Kalan seçeneklerden kapalı ekonomi de ticari ve uluslararası ilişkilere ters düştüğüne göre, farklı dillerin ve kültürel etkileşimin varlığı seni hangi olumlu özelliğe götürür?"},
            ],
            "Tek dilli değil, izole değil, kapalı ekonomi de değilse kalan özellik birden çok kültüre açıklık oluyor.",
            "Türkçenin yanında Çince ve Soğdca metinlerin bulunması içe kapanmayı ve tek dilliliği dışladığına göre, elinde kalan bu açık etkileşim yorumu parçayla birebir örtüşüyor. Çok kültürlü yapıyı yansıtan ifade soruyu karşılıyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B seçeneği ile E seçeneği arasında kaldım; Türkçenin başa yazılması yine de millî politikayı göstermez mi?"},
                {"role": "assistant", "content": "Kendi dillerini koruyup yazıtlarda kullanmaları kendi kimliklerine verdikleri değeri elbette gösterir ama buradaki soru yalnızca Türkçe metinden değil, 'yanı sıra Çince ve Soğdca metinlerin bulunması ve uluslararası ilişkiler ile kültürel etkileşimden' söz ediyor. Üç farklı dilin bir arada bulunması doğrudan hangisinin kanıtıdır?"},
            ],
            "Türkçeye ek olarak Çince ve Soğdca yazılması doğrudan etkileşimi ve çok kültürlü yapıyı gösteriyor.",
            "Yazıtlarda Türkçenin yanında başka dillerin de bulunmasını merkeze aldığında tereddüdün kendiliğinden çözülüyor. Bu çok dilli ve etkileşime açık dokuyu hangi yargı özetliyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Yazıtlar yurt içi sınırlarını korumak için konduğundan ekonomik olarak kapalı kalmışlardır deyip D şıkkını işaretledim."},
                {"role": "assistant", "content": "Soğdca özellikle İpek Yolu ticaretiyle uğraşan Soğdlu tüccarların diliydi; yazıtlarda Çince ve Soğdca metinlerin bulunması ve 'uluslararası ilişkiler' vurgusu tam tersine canlı ticari ve siyasi temaslara işaret eder. Bu açık temasın gösterdiği toplumsal nitelik sence hangisidir?"},
            ],
            "Soğdlar zaten İpek Yolu tüccarlarıysa yazıtlarda dillerinin yer alması ticari ve kültürel açıklık demekmiş.",
            "Soğdlu tüccarların İpek Yolu üzerindeki rolünü hesaba katınca kapalı ekonomi varsayımı geçersiz kalıyor. Yazıtlarda Türkçe yanında farklı dillere yer verilmesi, devletin dış dünyayla kurduğu kültürel ve ticari çeşitliliğin kanıtı olarak öne çıkıyor.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B imiş, çok kültürlü yapı. Kök Türk ve Uygurlar bu yüzden birden fazla alfabe de kullanmışlardı değil mi?"},
                {"role": "assistant", "content": "Tarih boyunca geniş bir coğrafyada farklı toplumlarla ilişki kuran Türk devletleri Kök Türk, Uygur, Soğd ve Çin alfabeleriyle etkileşim hâlinde yaşadı. Yazıtlarda Türkçe yanında Çince ve Soğdca metinlerin bulunması izolasyon veya tek dilliliği değil, çok kültürlü ve açık bir etkileşim yapısını gösterdiği için doğru cevap B şıkkıdır."},
            ],
            "Diğer dört şıkkın hepsi dışa kapanmaya veya tek dilliliğe işaret ediyormuş zaten.",
            "Doğru yanıt B şıkkındaki çok kültürlü yapıya sahip oldukları yargısıdır. Yazıtlarda Türkçenin yanı sıra Çince ve Soğdca metinlerin yer alması, İslamiyet öncesi Türk devletlerinin geniş coğrafyada farklı toplumlarla uluslararası ilişki ve kültürel etkileşim içinde yaşadığını kanıtlar.",
        ),
    ],
    "ai-reviewed-84c5c904924d1b6042f6": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "1921 Ankara Antlaşması'ndan sonra İtilaf Devletleri blokunda ne değişti?",
            "I. Dünya Savaşı sonunda ortak hareket eden İngiltere, Fransa ve İtalya'dan oluşan İtilaf Devletleri grubu içinde Fransa, 20 Ekim 1921 Ankara Antlaşması ile TBMM'yi resmen tanıyan ilk İtilaf devleti oldu ve Anadolu'dan çekildi. Müttefiklerden ayrı atılan bu adım İtilaf cephesinde nasıl bir genel sonuç doğurmuştur?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "İtalya zaten Anadolu'dan çekildiği için Fransa'yla birlikte İtalya'nın da aynı antlaşmayı imzaladığını düşündüm ve B'yi seçtim."},
                {"role": "assistant", "content": "İtalya'nın II. İnönü sonrasında çekilmeye başladığı ve Sakarya Zaferi ile tamamen çekildiği doğrudur ama TBMM ile Fransa arasındaki gibi ayrı bir antlaşma imzalamadı. Ayrıca soru 'İtilaf Devletleri açısından genel sonucu' soruyor; Fransa'nın TBMM'yi tanıyıp Sevr'den vazgeçmesi ittifak grubunu nasıl etkiledi?"},
            ],
            "İtalya'yla ayrıca antlaşma yapılmamış; ama İngiltere yalnız kalmış ve aralarındaki birlik dağılmış.",
            "İki devletin çekilme biçimi arasındaki farkı ayırıp müttefik cephe üzerindeki genel etkiyi netleştirdin. Bu gelişmenin ortak blokta doğurduğu kırılmayı hangi ifade yansıtıyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Parçada Sovyet Rusya ile ABD yok diye C ve D'yi, İngiltere Yunan desteğini sürdürdüğü için de A'yı eledim."},
                {"role": "assistant", "content": "İngiltere'nin Büyük Taarruz sonuna dek Yunanistan'ı desteklemeyi sürdürdüğünü bilerek A'yı elemen çok sağlam. Kalan iki şık arasında İtalya bu antlaşmanın benzerini imzalamadığına göre Fransa'nın ayrı hareket etmesi İtilaf cephesinde neye yol açtı?"},
            ],
            "Fransa tek başına antlaşma yapınca İtilaf bloğundaki ortaklık bozuldu ve çözülme yaşandı.",
            "Antlaşmanın yalnızca Fransa ile sınırlı kaldığını ve İngiltere'nin tutumunun sürdüğünü yerli yerine koydun. İttifak cephesindeki bu dağılma sürecini anlatan yargıyı değerlendirebilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneğindeki İngiltere'nin desteği kesmesi ile E seçeneğindeki çözülme arasında kaldım; Fransa çekilince İngiltere de vazgeçmemiş miydi?"},
                {"role": "assistant", "content": "Fransa'nın çekilmesi İngiltere'yi diplomatik olarak yalnız bıraktıysa da İngiltere Büyük Taarruz'a kadar Yunanistan'a siyaseten ve malzeme açısından arka çıkmaya devam etti. Öte yandan Fransa'nın müttefiklerinden kopup TBMM'yi tanıması İtilaf Devletleri bloğunun genel durumunu nasıl değiştirdi?"},
            ],
            "İngiltere desteğe devam ettiğine göre hemen çekilmemiş; sadece aralarındaki ortak cephe çözülmüş.",
            "İngiltere'nin Yunan desteğini sürdürdüğünü hatırlaman bu soruda belirleyici bir ölçüt sundu. Ortak cephenin bütünlüğünü kaybettiğini dile getiren yargı üzerine kararını verebilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Fransa Güney'den çekilince Sovyet Rusya rahatlayıp Türkiye'ye yardım göndermeye başladı diye C'yi seçtim."},
                {"role": "assistant", "content": "Sovyet Rusya ile ilişkiler ve ilk yardımlar çok daha önce, 1920-1921 Moskova Antlaşması sürecinde başlamıştı; üstelik soruda 'İtilaf Devletleri açısından doğurduğu sonuç' soruluyor, Sovyet Rusya ise İtilaf grubunda değildi. Fransa'nın tek başına anlaşması İtilaf Devletleri arasındaki dayanışmayı nasıl etkilemiştir?"},
            ],
            "Hem Rusya İtilaf grubu değil hem de yardımları zaten 1921 başında başlamıştı; İtilaf açısından sonucu aramalıymışım.",
            "Taraf ayrımıyla kronolojiyi birlikte düşününce Sovyet Rusya'ya dair çıkarım kendiliğinden eleniyor. 1921 Ankara Antlaşması'yla Fransa'nın TBMM'yi resmen tanıyıp Anadolu'dan çekilmesi, İtilaf Devletleri arasındaki ortak cephenin çözüldüğünü gösteriyor.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıktı, İtilaf Devletleri birlikteliğinde çözülme. Yani Fransa TBMM'yi tanıyan ilk İtilaf Devleti oldu değil mi?"},
                {"role": "assistant", "content": "20 Ekim 1921 Ankara Antlaşması ile TBMM'yi resmen tanıyan ilk İtilaf Devleti Fransa oldu ve işgal ettiği Güney topraklarından çekilmeye başladı. Bu gelişme, savaş boyunca ortak hareket eden İtilaf Devletleri grubunun fiilen dağılmasına ve İngiltere'nin yalnızlaşmasına yol açtığı için doğru cevap E şıkkıdır."},
            ],
            "İngiltere desteğini Büyük Taarruz'a kadar kesmemiş, İtalya ayrı antlaşma imzalamamış, Rusya ve ABD de metinde zaten yokmuş.",
            "Doğru yanıt E şıkkındaki İtilaf Devletleri'nin birlikteliğinde çözülme yaşanmasıdır. 20 Ekim 1921 Ankara Antlaşması ile Fransa'nın TBMM'yi resmen tanıyıp Sevr'i fiilen geçersiz sayarak Güney Cephesi'nden çekilmesi, ortak hareket eden İtilaf Devletleri grubunun dağılmasına ve İngiltere'nin yalnız kalmasına yol açmıştır.",
        ),
    ],
    "ai-reviewed-6aa1f5adb8e1fcb4b3c5": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Parçadaki sanayileşme ve Ranke örnekleri tarih biliminin hangi özelliklerini gösteriyor, hangisi eksik kalmış?",
            "Metinde belgelerle çalışma, insan faaliyetleri, geniş coğrafyalardaki dönüşümler ve sanayileşmenin işçi sınıfıyla modern hukuku doğurması yani neden-sonuç bağları tek tek geçiyor. Kronoloji ya da yıl-yüzyıl ölçütüyle ilgili olduğu hâlde parçada hiç anılmayan özellik bunlardan hangisi?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Fabrikalaşma işçi sınıfını doğurduğuna göre süreç kendi içindedir ama neden-sonuç kelimesi metinde geçmiyor diye B şıkkını seçtim."},
                {"role": "assistant", "content": "Parçalarda kavramın bizzat adı yazmasa bile örneği verilir: 'fabrikalaşmanın hızlanması, işçi sınıfının ortaya çıkmasına zemin hazırlamış; bu sınıfın hak arayışları ise modern hukuk sistemlerinin şekillenmesinde etkili olmuştur' cümlesi doğrudan bir neden-sonuç zinciri kurmuyor mu? Bunun aksine metinde hiç tarih, yıl veya çağ adı görüyor musun?"},
            ],
            "Haklısınız, cümlenin kendisi neden-sonuç ilişkisiymiş; parçada ise hiçbir tarih ya da takvim bilgisi yokmuş.",
            "Kavramın adı geçmese de anlatım biçiminin metinde kurulduğunu fark ettin. Parçada yer verilmeyen kronolojik tarih ve takvim boyutunu hangi yargı dile getiriyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "'Belgelerin dili' kaynaklara dayanma, 'insanın faaliyetleri' ve 'dönüşümleri inceler' de A, D, E'yi karşılıyor diye üçünü eledim."},
                {"role": "assistant", "content": "Parçadaki ifadeleri üç seçenekle birebir eşleştirmişsin. Geriye kalan neden-sonuç ilişkisiyle zaman bildirimi arasında, metindeki sanayileşme-işçi sınıfı-modern hukuk bağlantısı hangisini kanıtlar, hangisi metinde tamamen eksiktir?"},
            ],
            "Sanayileşme örneği neden-sonuç zincirini veriyor; ama metinde takvim veya zaman hiç geçmiyor.",
            "Metindeki sanayileşme örneğini neden-sonuç bağlantısıyla eşleştirerek elindeki iki seçeneği ayırdın. Parçada yıl ve takvim ölçütüne rastlanmadığını doğrudan ortaya koyan ifade hangisi?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneğindeki değişim süreçleri ile C seçeneğindeki zaman bildirmesi arasında kaldım; 'modern' kelimesi zaman değil mi?"},
                {"role": "assistant", "content": "'Modern hukuk' ifadesi niteliğe işaret eder ama takvime dayalı belirli bir tarih, yıl veya yüzyıl bildirmez; buna karşılık parçada 'ortaya çıkardığı dönüşümleri inceler' ve sanayileşmeden işçi sınıfına uzanan tarihsel değişim açıkça anlatılır. Bu kıyaslamada hangisine hiç yer verilmemiştir?"},
            ],
            "'Dönüşümleri inceler' zaten değişim süreciymiş; parçada gerçekten takvime bağlı hiçbir tarih yazmıyormuş.",
            "'Modern' gibi nitelik bildiren bir sıfatla belirli bir yıl ya da yüzyıl bilgisini birbirinden ayırınca durum netleşiyor. Parçada tarihsel dönüşüm örneklenmiş olsa da takvime dayalı herhangi bir zaman bilgisi verilmiyor.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Sanayileşme deyince Avrupa'da makineleşme anlatıldığı için insan faktöründen çok ekonomik sistem öne çıkmış, o yüzden E değinilmemiş dedim."},
                {"role": "assistant", "content": "Parçanın hemen ikinci cümlesine dönüp bakalım: 'Bu disiplin; insanın sosyal, siyasi ve kültürel faaliyetlerini... inceler' diye açıkça insan faaliyetlerini özne yapıyor. Dolayısıyla insan unsuru açıkça var; metinde hiç geçmeyen şey takvim ve tarih verisi değil mi?"},
            ],
            "İkinci cümlede doğrudan 'insanın faaliyetlerini' diye yazıyormuş gerçekten, görmemişim.",
            "Parçada 'insanın sosyal, siyasi ve kültürel faaliyetleri' açıkça geçtiği için o seçeneği elemen yerinde. Buna karşılık belgeler, dönüşümler ve neden-sonuç zinciri anlatılırken hiç yer verilmeyen yıl ya da takvim ölçütünü seçenekler arasında nasıl ayırt edebilirsin?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm C çıktı. Diğer dört maddenin her biri parçada birer cümleyle karşılanmış aslında."},
                {"role": "assistant", "content": "Parçada belgelerin diliyle kaynaklara dayanma, 'insanın faaliyetleri' ile insan konusu, 'dönüşümleri inceler' ile değişim süreçleri ve sanayileşmeden modern hukuka uzanan zincirle neden-sonuç ilişkisi açıkça anlatılmıştır. Ancak metinde herhangi bir yıl, yüzyıl veya takvime dayalı zaman ifadesi yer almadığından doğru cevap C şıkkıdır."},
            ],
            "Tarihin beş özelliğinden sadece kronolojik tarih bilgisi eksik bırakılmış.",
            "Doğru yanıt C şıkkındaki takvime dayalı zaman bildirmesi ifadesidir. Parçada Ranke üzerinden kaynaklara dayanma, insan faaliyetleri, dönüşüm süreçleri ve sanayileşmeden modern hukuka uzanan neden-sonuç ilişkisi açıkça anlatılmıştır; ancak olayların geçtiği belirli bir yıl, yüzyıl veya takvim bilgisi verilmemiştir.",
        ),
    ],
    "ai-reviewed-9763f17bd9a77db232c6": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Fatih neden köklü Türk aileleri yerine devşirme sadrazamları seçti ve kardeş katlini kanunlaştırdı?",
            "İstanbul'un fethinden sonra II. Mehmed, devlette söz sahibi olan güçlü Türkmen aristokrasisini dengeleyip otoritesini kimseyle paylaşmamak için veziriazamları kendi yetiştirdiği kullardan seçti; ayrıca taht kavgalarının devleti bölmesini önlemek için kardeş katlini yasallaştırdı. Bu iki adım hangi ortak siyasal amaçta birleşir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Kardeş katli doğrudan tahta geçme usulüyle ilgili olduğu için ortak neden veraset usulünü değiştirmektir deyip B'yi seçtim."},
                {"role": "assistant", "content": "Kardeş katli taht kavgasını kesmek için verasetle ilgili bir düzenlemedir ama soru senden iki olayın 'ortak nedenini' istiyor. Sadrazamları Türk aileler yerine devşirmelerden seçmenin verasetle doğrudan bir ilgisi var mıdır, yoksa ikisi birden padişahın mutlak otoritesini pekiştirmeye mi hizmet eder?"},
            ],
            "Devşirme sadrazam seçmek veraset kuralı değilmiş; ikisinin ortak amacı padişahın otoritesini sağlama almakmış.",
            "Veraset kuralı yalnızca kardeş katlini açıklarken kul kökenli sadrazam atamalarını dışarıda bırakıyordu. İki düzenlemeyi birleştiren asıl amaç, rakip güç odaklarını dengeleyip padişahın devlet içindeki mutlak otoritesini pekiştirmekti.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Taşra yönetimi ve ordu sayısı bu iki adımla doğrudan ilgili değil diye C ve D'yi, veraset de sadrazamla ilgisiz diye B'yi eledim."},
                {"role": "assistant", "content": "Üç seçeneği de çok mantıklı gerekçelerle elemişsin. Kalan seçenekler arasında Yeniçeri Ocağı'nı güçlendirmek mi hem kul kökenli sadrazam atamayı hem kardeş katlini açıklar, yoksa padişahın devlet yönetimindeki mutlak ağırlığını pekiştirmek mi?"},
            ],
            "Kardeş katli Yeniçeri Ocağı'yla ilgili değilmiş; ikisi birden doğrudan padişahın ve merkezin gücünü artırıyor.",
            "Kardeş katlinin Yeniçeri Ocağı ile ilgili olmadığını görüp iki hamleyi de padişah otoritesine bağlaman isabetli. Osmanlı yönetimini taşra aristokrasisine ve hanedan içi bölünmelere karşı mutlakiyetçi bir yapıda toplayan bu ortak hedef hangisidir?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B ve E arasında kaldım; kardeş katli de devşirme bürokrasi de sonuçta devletin başındaki düzeni sağlamıyor mu?"},
                {"role": "assistant", "content": "Elbette ikisi de yönetim tepesini düzenliyor ama veraset yalnızca şehzadelerin tahta çıkış kuralıdır ve veziriazam seçimini açıklamaz; üstelik Fatih kardeş katliyle ekberiyet gibi yeni bir veraset usulü de getirmemişti. Hem bürokrasideki rakip aileleri tasfiye etmenin hem de hanedan içi iktidar yarışını kesmenin ortak kavramı nedir?"},
            ],
            "Veraset sadrazamı kapsamıyorsa ikisini de kapsayan üst amaç merkezî otoriteyi güçlendirmek olur.",
            "Kavramın kapsamına bakarak tek başına kalan unsurları aşan üst başlığa ulaştın. Hem kul sadrazamı hem kardeş katlini ortak çerçevede toplayan amaç hangisi?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Devşirmeler kapıkulu ve Yeniçeri kökenli olduğu için iki olay da Yeniçerilerin elini güçlendirmiştir diye A'yı işaretledim."},
                {"role": "assistant", "content": "Fatih kullardan yararlanarak Yeniçeri ve merkezi bürokrasiyi Türkmen beylerine karşı denge unsuru yaptı ama kardeş katli kanunnamesi Yeniçeri Ocağı'nın çıkarı veya gücü için çıkarılmadı. Bütün karar mekanizmasını ve iktidar tekelini tek elde toplayan bu daha üst hedef hangisi olabilir?"},
            ],
            "Devşirmeleri güçlendirmek kendisi amaç değilmiş, padişahın rakipsiz yönetebilmesi için bir araçmış.",
            "Aracı asıl amaçtan ayırdığında iki uygulamanın da tek bir hedefe bağlandığını gördün. Padişah otoritesini ve merkeziyetçi düzeni sağlamlaştırmayı anlatan yargıya yönelebilirsin.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıktı. Yani Fatih hem Çandarlı gibi güçlü Türk ailelerini dengelemiş hem de taht kavgasını önlemiş oldu."},
                {"role": "assistant", "content": "II. Mehmed, Çandarlı örneğindeki gibi Türkmen aristokrasisinin iktidara ortak olmasını önlemek için sadrazamları devşirme/kul kökenlilerden seçti; aynı şekilde kardeş katlini kanunlaştırarak taht bölünmelerinin önüne geçti. Her iki adım da merkeziyetçi ve mutlakiyetçi bir yönetim kurarak merkezî yönetimi güçlendirmeyi amaçladığından doğru cevap E şıkkıdır."},
            ],
            "Böylece taşra, ordu ve dar veraset şıkları da dışarıda kalıyor.",
            "Doğru yanıt E şıkkındaki merkezî yönetimi güçlendirmektir. Fatih Sultan Mehmet devşirme kökenli sadrazamlarla Türkmen aristokrasisinin iktidara ortak olmasını engellerken, kardeş katlini yasallaştırarak da taht kavgalarını önlemiş ve böylece mutlakiyetçi merkezî otoriteyi pekiştirmiştir.",
        ),
    ],
    "ai-reviewed-b88db065455cbc263d9d": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Seçeneklerdeki kavramlardan Sû ve Falanks ne anlama geliyor hiç bilmiyorum.",
            "Eski Türkçede 'Sû' sözcüğü asker ve ordu anlamına gelir; örneğin 'sübaşı' ordu komutanı demektir. Seçeneklerden biri ise bozkır atlı kültürüne değil, Antik Yunan ve Makedonya ordularının kalkanlarını birbirine dayayıp uzun mızraklarla oluşturduğu ağır piyade saf düzenine aittir; bu terim hangisi?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Sû sözcüğü daha çok yönetim veya şehirle ilgili gibi geldi, askerlikle ilgisizdir deyip C şıkkını işaretledim."},
                {"role": "assistant", "content": "Osmanlı ve Selçuklu'daki 'subaşı' unvanını duymuşsundur; oradaki 'su/sû' su içeceği değil, Eski Türkçede doğrudan 'ordu, asker' anlamındaki sözcüktür ve subaşı da güvenlik-ordu komutanı demektir. Bunu bildiğine göre Türk atlı ordusuna hiç ait olmayan, Antik Yunan piyade düzenini anlatan terim hangisidir?"},
            ],
            "Subaşı kelimesindeki 'su' ordu demekmiş demek! O zaman Antik Yunan piyadesi olan kavram dışarıda kalıyor.",
            "Subaşı unvanından yola çıkarak Sû sözcüğünün ordu anlamına geldiğini fark etmen doğru. Onlu teşkilat, tümen ve Turan taktiği gibi bozkır savaş geleneğine ait kavramların dışında kalan o Antik Yunan piyade düzeni hangisidir?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Onlu Teşkilat Mete Han'dan, Turan Taktiği ve Tümen de bozkır ordusundan olduğu için B, D, E'yi kesin eledim."},
                {"role": "assistant", "content": "Mete Han'ın onlu sistemini, on bin kişilik tümen birliğini ve hilal/kurt kapanı taktiğini eksiksiz ayırmışsın. Kalan iki kelimeden biri Eski Türkçede 'ordu/asker' anlamına gelirken diğeri Antik Yunanların yan yana dizilmiş ağır mızraklı piyade saf düzenidir; hangisi Türk kültürüne ait değildir?"},
            ],
            "Sû 'subaşı'ndan kalma Türkçe ordu sözcüğüyse yabancı piyade düzeni olan ilk şıkmış.",
            "Sû kelimesinin Türkçe ordu anlamını ayırman kalan ikili arasındaki belirsizliği giderdi; ancak konumdan değil içerikten gitmek daha sağlam olur. Antik Yunan ve Makedon ağır piyade saf düzenini ifade eden terim sence hangisi?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneğindeki düzen ile C seçeneğindeki kelime arasında kaldım, ikisini de Türk tarih kitaplarında duymamıştım."},
                {"role": "assistant", "content": "İkisi arasında çok net bir kültür ve taktik farkı vardır: Türk orduları tarihsel olarak hafif ve hızlı atlı birliklere dayanırdı, oysa ağır zırhlı piyadelerin kalkan duvarı oluşturduğu savaş düzeni Antik Yunan şehir devletleri ve Büyük İskender'e aittir. Bu piyade düzenini adlandıran yabancı terim hangisidir?"},
            ],
            "Türk ordusu hep atlıymış, kalkanlı ağır piyade saf düzeni Yunanlara ait olmalı.",
            "Bozkırın hareketli atlı birlikleriyle kalkan duvarına dayalı ağır piyade saf düzeni arasındaki bu ayrım sonucu netleştiriyor. Türk askerî kültürüne yabancı kalan bu Antik Yunan savaş düzeni soruda istenen kavramı karşılıyor.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Tümen sözcüğü bugünkü modern Türk Silahlı Kuvvetleri terimi olduğu için eski Türk askerî kültüründe yoktur deyip E'yi seçtim."},
                {"role": "assistant", "content": "Bugün de kullanılması seni şaşırtmış ama 'tümen' aslında çok eski Türkçe bir askerî terimdir; Göktürkler ve Uygurlar döneminde ordudaki en büyük birlik on bin kişilik 'tümen'di ve komutanına 'tümen başı' denirdi. Asıl Türk kültüründe hiç bulunmayıp Antik Yunan piyade safını anlatan kavram seçeneklerden hangisidir?"},
            ],
            "Bugün kullanılıyor diye yeni sanmışım meğer on bin kişilik en eski birlik adıymış.",
            "Tümen sözcüğünün Göktürk ve Uygurlardaki on bin kişilik en büyük askerî birliği ifade ettiğini görmen önemli. Bozkırın atlı askerî kültüründe yer almayıp Antik Yunan piyade düzenini adlandıran kavram bu durumda hangisidir?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A imiş, Falanks Sistemi. Mete Han'dan gelen onlu teşkilat içinde tümen de yer alıyordu demek."},
                {"role": "assistant", "content": "Mete Han'ın kurduğu onlu teşkilat, on bin kişilik birlik anlamına gelen tümen, kurt kapanı veya hilal taktiği olarak bilinen Turan Taktiği ve Eski Türkçede 'ordu' demek olan sû Türk askerî kültürünün temel kavramlarıdır. Falanks Sistemi ise Antik Yunan ve Makedon ordularına özgü ağır piyade düzeni olduğu için doğru cevap A şıkkıdır."},
            ],
            "Dört terim de doğrudan atlı bozkır ordusu geleneğinden geliyormuş.",
            "Doğru yanıt A şıkkındaki Falanks Sistemidir. Onlu Teşkilat, tümen, Turan Taktiği ve Eski Türkçede ordu anlamına gelen sû Türk askerî kültürünün temel kavramlarıdır; Falanks Sistemi ise Antik Yunan ve Makedon ordularına özgü ağır piyade saf düzenidir.",
        ),
    ],
    "ai-reviewed-a8102ea4e5c476b43b05": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "1926 Türk Medeni Kanunu kadınlara hangi alanlarda hak verdi, hangisi daha sonra geldi?",
            "17 Şubat 1926 tarihli Türk Medeni Kanunu aile hukukunda tek eşli evlilik, resmî nikâh, boşanma ve çocuk velayeti gibi hakları; ayrıca çalışma, miras ve mülkiyet alanlarını düzenledi. Belediye, muhtarlık ve milletvekili seçme-seçilme hakları ise 1930, 1933 ve 1934 yıllarında ayrı düzenlemelerle verildiğine göre 1926'da eksik kalan alan hangisi?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Türk Medeni Kanunu kadın-erkek eşitliğini getirdiği için kadınlara seçme hakkını da 1926'da vermiştir sandım, o yüzden I ve III dışında seçenek aradım veya karıştırdım."},
                {"role": "assistant", "content": "Medeni Kanun'un toplumsal ve ekonomik hayatta eşitlik getirdiği doğrudur; fakat siyasal haklar yani oy kullanma ve seçilme hakkı Medeni Kanun'da değil, 1930 (belediye), 1933 (muhtarlık) ve 1934 (genel seçimler) düzenlemelerinde yer alır. Soru 'hangisiyle ilgili bir düzenleme yer almaz' dediğine göre 1926'da verilmeyen alan hangisidir?"},
            ],
            "1930, 1933, 1934 tarihlerindeymiş oy hakları! 1926 Medeni Kanunu yalnızca aile ve çalışma-miras alanındaymış.",
            "Hak alanlarını yıllara göre ayırınca tablo netleşiyor; 1926 Medeni Kanunu aile ve çalışma-miras eşitliğini düzenlerken seçme-seçilme hakları 1930-1934 yılları arasında ayrıca tanınmıştı. Kanunun dışında kalan bu alanı göz önünde bulundurabilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Resmî nikâh ve boşanma Sosyal, mirasta eşitlik de Ekonomik alana girer ama II bundan hariç galiba; sadece II mi yoksa I de yok mu emin olamadım."},
                {"role": "assistant", "content": "Sosyal aile haklarını çok net kurmuşsun. Medeni Kanun'un kadınlara 'istedikleri alanda çalışma hakkı', eşit miras hakkı ve mahkemede eşit tanıklık-mülkiyet hakkı da tanıdığını hatırlarsak, ekonomik alan kapsam dışında kalır mı yoksa bu kanun içinde düzenlenmiş midir?"},
            ],
            "İstediği meslekte çalışma ve eşit miras hakkı doğrudan ekonomik hak oluyormuş.",
            "Meslek seçme özgürlüğüyle eşit miras payını ekonomik haklar çatısı altında topladığında, 1926 düzenlemesinin kapsamı dışında yalnızca 1930 sonrasında kazanılan seçme-seçilme hakları kalıyor. Olumsuz soru kökü de buna göre karşılık buluyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B şıkkı ile D şıkkı arasında kaldım; ikisinin de kök mantığını yanlış mı okuyorum acaba?"},
                {"role": "assistant", "content": "Soru kökündeki 'yer almaz' vurgusu ayrımı belirler. Türk Medeni Kanunu çalışma gibi ekonomik ve evlilik, velayet gibi sosyal haklar içerirken, 1930-1934 döneminde tanınan seçme ve seçilme hakkı kapsam dışındadır; buna göre hangisi dışarıda kalıyor?"},
            ],
            "Ekonomik ve sosyal olanlar yer aldığı için 'yer almaz' cevabı yalnızca ikincisi oluyor.",
            "Ekonomik ve sosyal hakların 1926 Türk Medeni Kanunu içinde düzenlendiğini görmek soru kökündeki olumsuz ifadeyi netleştiriyor. Çalışma hakkı ile aile düzenlemeleri kanunda yer aldığına göre, 1930-1934 dönemine bırakılan ve kapsam dışında kalan alan tek başına hangisidir?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Kadınların iş hayatıyla ilgili düzenlemeler İş Kanunu ve Devletçilikle sonradan geldiği için 1926 Medeni Kanunu'nda ekonomik hak yoktur diye Yalnız I dedim."},
                {"role": "assistant", "content": "Endüstriyel iş hukuku düzenlemeleri sonradan geliştiyse de 1926 Medeni Kanunu doğrudan 'kadınlara istedikleri alanda çalışma hakkı' ve mirasta erkekle eşit pay alma hakkı tanıyarak kadınların ekonomik yaşamda önünü açmıştır. Buna karşılık 1926'da hiç yer verilmeyip ancak 1930'larda kazanılan hak kategorisi hangisidir?"},
            ],
            "Çalışma özgürlüğü ve miras eşitliği Medeni Kanun'un bizzat maddesindeymiş, siyasal hak ise 1930'dan sonraymış.",
            "Çalışma ve miras eşitliğinin doğrudan 1926 Medeni Kanunu içinde yer alması ekonomik alandaki tereddütü gideriyor. Siyasal katılım hakları 1930'lu yıllara kaldığı için kanunda yer almayan alan açıkça ayrışıyor.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B imiş, Yalnız II. Demek 1926 sosyal ve ekonomik hakları, 1930-34 ise siyasal hakları tamamlamış."},
                {"role": "assistant", "content": "1926 Türk Medeni Kanunu tek eşli evlilik, resmî nikâh, boşanma ve velayet gibi sosyal hakların yanı sıra kadınlara istedikleri alanda çalışma ve eşit miras gibi ekonomik hakları da tanıdı. Seçme ve seçilme gibi siyasi haklar ise 1930 belediye, 1933 muhtarlık ve 1934 genel seçim düzenlemeleriyle verildiğinden doğru yanıt B şıkkıdır."},
            ],
            "Tarihleri ve hak alanlarını bu şekilde iki döneme bölünce hiç karışmıyor.",
            "Doğru yanıt B şıkkındaki Yalnız II'dir. 1926 Türk Medeni Kanunu kadınlara tek eşlilik, resmî nikâh, boşanma ve velayet gibi sosyal haklarla çalışma gibi ekonomik hakları tanımıştır; seçme ve seçilme gibi siyasi haklar ise 1930-1934 yıllarında ayrıca verilmiştir.",
        ),
    ],
    "ai-reviewed-8020d9f6338344b6bd48": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "1930'lu yıllarda İtalya ve Almanya tehlikesine karşı Türkiye hangi bölgesel paktları ve örgütlere katılım adımlarını attı?",
            "İtalya'nın Akdeniz'deki ve 1935'te Habeşistan'daki yayılmacılığı ile Almanya'nın silahlanması üzerine Türkiye 1932'de Milletler Cemiyeti'ne üye oldu, 1934'te Balkan Antantı'nı, 1936'da Montrö Boğazlar Sözleşmesi'ni ve 1937'de Sadabat Paktı'nı imzaladı. Bu totaliter tehditlerle ilgisiz kalıp Lozan'dan uzanan ikili Türk-Yunan meselesi hangisi?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Balkan Antantı Yunanistan'la yapıldığına göre nüfus mübadelesinin 1930'da çözülmesi de aynı 1930'lu yıl dış politikasıdır deyip başka bir şık düşündüm; Montrö'yü mü eleyeceğim?"},
                {"role": "assistant", "content": "Mübadele sorununun 1930'da çözülmüş olması kronoloji açısından seni yanıltmış görünüyor; ama soru yalnızca 1930'lu yıllardaki herhangi bir olayı değil, 'İtalya ve Almanya'da oluşan totaliter rejimler karşısında' atılan güvenlik adımlarını soruyor. Nüfus mübadelesi Faşist İtalya ya da Nazi Almanyası tehdidine karşı yapılan bir güvenlik paktı mıydı yoksa Lozan'dan kalan Türk-Yunan göç düzenlemesi miydi?"},
            ],
            "Mübadele Lozan'ın devamı olan ikili bir sorundu, İtalya veya Almanya'nın silahlanmasına karşı yapılmamıştı.",
            "Soru kökündeki totaliter rejimlere karşı önlem koşulunu eklediğinde yalnızca dönemsel yakınlık yeterli kalmıyor. Kolektif güvenlik arayışlarının dışında kalan gelişmeyi şıklardan ayırabilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Balkan Antantı, Sadabat Paktı ve Montrö tamamen dünya savaşı yaklaşırken güvenliğimizi sağlamak içindi deyip A, C, E'yi eledim."},
                {"role": "assistant", "content": "Batı sınırını Balkan Antantı'yla, doğu sınırını Sadabat Paktı'yla ve Boğazları Montrö ile güvenceye alma çizgisini eksiksiz kurmuşsun. Kalan iki seçenek arasında 1932'de Milletler Cemiyeti'ne üyelik de barışı koruma çabasıyken, doğrudan 1923 Lozan kararının uygulaması olan Türk-Yunan meselesi hangisidir?"},
            ],
            "Lozan'dan kalan Türk-Yunan nüfus değişimi Almanya veya İtalya yüzünden değildi.",
            "Milletler Cemiyeti'ne üyelik uluslararası gerilim karşısında barış arayışının parçasıyken, nüfus mübadelesi 1923 Lozan kararlarından kalan ikili bir Türk-Yunan düzenlemesiydi. Totaliter rejimlerin tehdidinden bağımsız kalan bu gelişme soruyu çözüyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B ile D arasında kaldım; Milletler Cemiyeti 1920'lerde de vardı, totaliter rejimlerden önce değil miydi?"},
                {"role": "assistant", "content": "Milletler Cemiyeti 1920'de kuruldu ama Türkiye uzun süre mesafeli durduktan sonra tam da uluslararası gerilimin yükseldiği ve barış blokuna katılma ihtiyacı duyduğu 1932'de üye oldu. Buna karşılık Türk ve Rum nüfusun karşılıklı değişimi ne zaman ve hangi ikili sorun kapsamında kararlaştırılmıştı?"},
            ],
            "Nüfus değişimi 1923 Lozan'da kararlaştırılmıştı ve sadece Yunanistan'la ilgiliydi; 1932'de cemiyete girme sebebi barış güvenliğiymiş.",
            "Milletler Cemiyeti üyeliğinin uluslararası gerilim ortamında barış arayışına dayandığını ayırt etmen iki gelişmeyi net biçimde ayırıyor. İtalya veya Almanya tehdidine karşı alınmış bir güvenlik önlemi olmayıp Lozan'dan kalan Türk-Yunan düzenlemesi bu durumda hangisidir?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Sadabat Paktı İran ve Afganistan gibi doğu ülkeleriyle yapıldığı için Avrupa'daki İtalya ve Almanya'yla ilgisi yoktur deyip A'yı seçtim."},
                {"role": "assistant", "content": "Doğu ülkeleriyle imzalanmış olması yanıltıcı olabiliyor ama 1937 Sadabat Paktı'nı zorunlu kılan temel neden bizzat Mussolini İtalya'sının Doğu Akdeniz'deki saldırganlığı ve 1935'te Habeşistan'ı işgal ederek bölge güvenliğini tehdit etmesiydi. Bu bilgi ışığında totaliter Avrupa tehditlerinden bağımsız kalan gelişme hangisidir?"},
            ],
            "Habeşistan işgali Doğu ve Afrika yakınlarında bir İtalyan tehdidi yarattığı için Sadabat imzalanmış demek ki.",
            "İtalya'nın 1935'te Habeşistan'ı işgal ederek Doğu Akdeniz'de yarattığı tehdidi görünce Sadabat Paktı'nın da güvenlik amacıyla kurulduğu anlaşılıyor. Balkan Antantı, Montrö ve Milletler Cemiyeti gibi bu güvenlik zincirine girmeyip ikili nüfus düzenlemesi olarak kalan gelişme hangisi?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B çıkmış, nüfus mübadelesi. 1930'da Ahali Antlaşması imzalanınca Balkan Antantı'nın da yolu açılmıştı değil mi?"},
                {"role": "assistant", "content": "Nüfus mübadelesi 1923 Lozan Barış Antlaşması ile kararlaştırılıp 1930'da ikili Türk-Yunan antlaşmasıyla çözüme kavuşturulan bir meseledir ve totaliter rejimlerin saldırganlığına karşı kurulmuş bir güvenlik adımı değildir. Türkiye'nin 1930'larda Almanya ve İtalya tehdidine karşı attığı adımlar Milletler Cemiyeti üyeliği (1932), Balkan Antantı (1934), Montrö (1936) ve Sadabat Paktı (1937) olduğundan doğru cevap B şıkkıdır."},
            ],
            "Mübadele çözümü dostluğu kurmuş ama kendisi 1930'lardaki Almanya-İtalya tehdidinin sonucu değilmiş.",
            "Doğru yanıt B şıkkındaki nüfus mübadelesinin gerçekleşmesidir. Milletler Cemiyeti üyeliği, Balkan Antantı, Montrö Sözleşmesi ve Sadabat Paktı 1930'larda İtalya ve Almanya'nın yayılmacı tehdidine karşı atılan güvenlik adımlarıyken, nüfus mübadelesi Lozan'dan kalan ikili bir Türk-Yunan düzenlemesidir.",
        ),
    ],
    "ai-reviewed-9825eb52c8bd8528d57d": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Büyük Selçukluların Nizamiye Medreselerini özellikle devlet eliyle açmasının siyasal sebebi neydi?",
            "XI. yüzyılda Büyük Selçuklular, bir yandan Fatımîlerin Şiîlik propagandalarına karşı Sünnî İslam anlayışını savunacak âlimler yetiştirmek, diğer yandan ilmiye sınıfına maaş bağlayarak idarî-hukukî kadroları devletin çizgisi etrafında toplamak istiyordu. Parçadaki belirli düşünsel çizgiyi yaygınlaştırma hedefi hangi seçenekte yer alıyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Devlet denetiminde olduğu hâlde bütün fikirlere eşit mesafe koymak için B şıkkındaki farklı düşünceleri yaymak hedefi olabilir mi?"},
                {"role": "assistant", "content": "Parçadaki ifadeye tekrar bakalım: medreselerin 'dönemin siyasal yapısı içinde belirli bir düşünsel çizginin yaygınlaştırılmasında etkili olduğu' söyleniyor. 'Belirli bir düşünsel çizgiyi' yaygınlaştırmak farklı inanç ve düşünceleri eşitçe yaymak mıdır, yoksa devletin kendi benimsediği anlayışa uygun kadrolar yetiştirmek midir?"},
            ],
            "'Belirli bir düşünsel çizgi' deniyorsa hepsine eşit yayılmacılık olamaz; devletin kendi çizgisine dönük bir yetiştirme olmalı.",
            "Metindeki 'belirli bir düşünsel çizgi' vurgusunun farklı inançlara eşit yaklaşmakla çeliştiğini yakalaman yerinde. Devlet denetiminde verilen dinî, hukukî ve idarî eğitimin öncelikli olarak hangi kurumsal amaca hizmet ettiğini düşünüyorsun?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Askerî teknik eğitim ya da meslek üretimi olmadığı için C ile E'yi, devlet denetimi yazdığı için de sivil devir olan A'yı eledim."},
                {"role": "assistant", "content": "Metnin doğrudan verdiği 'devlet denetiminde' ve 'dinî-hukukî-idarî' ifadeleriyle üç seçeneği pürüzsüz elemişsin. Kalan iki seçenek arasında 'belirli bir düşünsel çizginin yaygınlaştırılması' ifadesi farklı düşünceleri eşit yaymayı mı yoksa devlet çizgisine bağlı memur ve ulema yetiştirmeyi mi anlatır?"},
            ],
            "'Belirli bir çizgi' kelimesi devletin kendi Sünnî ve idarî çizgisine uygun kadro yetiştirmeyi anlatıyor.",
            "Parçadaki 'belirli bir düşünsel çizgi' vurgusu her fikre eşit mesafeyi değil, devletin benimsediği anlayışa bağlı ilmiye ve idare kadrolarının yetiştirilmesini anlatıyor. Dinî ve hukukî eğitimin siyasal hedefi de bu noktada toplanıyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneğindeki sivil unsurlara devirle D seçeneği arasında kaldım; vakıf medresesi olunca devletten bağımsız mıydı?"},
                {"role": "assistant", "content": "Parça bu tereddütü hemen ilk cümlesinde gideriyor: 'devlet denetiminde açılan Nizamiye Medreselerinde' diyor ve ardından belirli bir düşünsel çizginin siyasal yapı içinde yayıldığını vurguluyor. Devletin bizzat denetlediği bir kurum sivil unsurlara devredilmiş olabilir mi?"},
            ],
            "Parçada doğrudan 'devlet denetiminde açılan' yazıyormuş, sivil unsura devir metnin tam tersiymiş.",
            "Soru kökündeki devlet denetimi vurgusuna dönerek çelişen seçeneği eledin. Bu kurumların siyasal yapının benimsediği çizgide hukuk ve idare kadrosu yetiştirmesini hangi ifade anlatıyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Melikşah ve Alp Arslan sürekli fetih yaptığı için orduya komutan ve teknik eleman gerekiyordu deyip C'yi işaretledim."},
                {"role": "assistant", "content": "Ordular savaş meydanlarında ve ikta/gulam teşkilatında yetişirdi; Nizamiye Medreselerinde ise metinde açıkça sayıldığı üzere 'dinî ilimler, hukuk ve idarî alanlar' öğretiliyordu. Kadı, müderris ve bürokrat yetiştiren bir kurumun öncelikli hedefi askerî teknik personel olabilir mi?"},
            ],
            "Dinî, hukukî ve idarî eğitim diyorsa ordu değil bürokrasi ve ilmiye kadrosu yetiştiriliyormuş.",
            "Dinî ilimler, hukuk ve idarî alanlarda eğitim verilmesinin askerî kadrodan çok bürokrasi ve ilmiye sınıfına yönelik olduğunu görmen doğru. Siyasal yapı içinde devletin benimsediği düşünsel çizgiyi sürdürecek kadro yetiştirmeyi hangi ifade karşılıyor?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm D çıkmış. Nizamiye Medreselerinin isim babası da vezir Nizâmülmülk değil mi?"},
                {"role": "assistant", "content": "Sultan Alp Arslan ve Melikşah dönemlerinde Nizâmülmülk tarafından açılan Nizamiye Medreseleri; ilmiye mensuplarına maaş bağlayıp devlet yanında tutmayı, Bâtınî-Şiî propagandalara karşı Sünnîliği ve devletin benimsediği dinî-hukukî çizgiyi savunacak idarî kadrolar yetiştirmeyi amaçlıyordu. Bu nedenle doğru yanıt D şıkkıdır."},
            ],
            "İslam dünyasında ilk kurumsal örnek olarak da sonraki medreseleri etkilemiş.",
            "Doğru yanıt D şıkkındaki devletin benimsediği anlayış doğrultusunda kadro oluşturmaktır. Büyük Selçuklular devlet denetimindeki Nizamiye Medreselerinde dinî, hukukî ve idarî eğitim vererek hem Sünnî anlayışı savunmayı hem de devletin siyasal çizgisine bağlı ilmiye ve idare kadroları yetiştirmeyi amaçlamıştır.",
        ),
    ],
    "ai-reviewed-9f865cf445108b98e2b8": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Tarih araştırmasında 'empati kurmak' ile 'günümüz evrensel kurallarına göre değerlendirmek' neden aynı anda doğru olamıyor?",
            "Tarihsel empati, geçmişte yaşamış insanların kararlarını içinde bulundukları o dönemin kendi şartları, değerleri ve imkânları çerçevesinde anlamaya çalışmaktır. Bugünün hukuk ve değer ölçülerini yüzyıllar öncesine dayatmak ise dönemin gerçekliğini bozan bir hata sayılır; üç öncülü bu tarihsel yöntem ölçütüne göre değerlendir.",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Evrensel kurallar her zaman geçerli olduğu için Orta Çağ yönetimlerini de bugünkü insan haklarıyla ölçmemiz gerekir diye I ve II dedim."},
                {"role": "assistant", "content": "Bugünün değer yargılarını geçmişe uygulamak tarihte 'anakronizm' ya da bugüncülük hatasına yol açar; tarih bilimi kaynakları 'o dönemin kendi şartları göz önünde bulundurularak' değerlendirmeyi ister. Bu kural II numaralı öncülü destekler mi yoksa çürütür mü?"},
            ],
            "Dönemin şartlarına göre bakacaksak bugünün kurallarını o çağa uygulamamamız gerekirmiş, yani II yanlışmış.",
            "Tarihî olayları bugünün evrensel kurallarıyla yargılamanın dönemin gerçekliğini zedelediğini görmen II numaralı öncülü dışarıda bırakıyor. Kaynakları nesnel biçimde yorumlamakla olayları kendi dönem şartları içinde empatiyle değerlendirmeyi birleştiren öncül grubu hangisi oluyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "II'nin anakronizm olduğunu bildiğim için onu eledim ve I'i kesin aldım; ama empati kurmak objektifliği bozmaz mı?"},
                {"role": "assistant", "content": "Buradaki tarihî empati, geçmişteki insanlara hak vermek veya duygusallaşmak değil, o günün yöneticilerinin kendi bilgi, inanç ve tehdit koşulları içinde niçin öyle davrandığını içeriden kavramaktır; dolayısıyla dönemin şartlarını anlamanın doğrudan bir yoludur. Bu durumda III numaralı öncül nasıl yer alır?"},
            ],
            "Yani tarihsel empati taraflı duygusallık değil, o dönemin şartlarını zihnen anlayabilmekmiş.",
            "Günlük dildeki duygusal yakınlıkla tarihsel empati arasındaki farkı netleştirdin. Belge incelemesinde nesnelliği ve olayları kendi dönemi içinde anlamayı birlikte içeren öncül bileşimi hangisi?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneğindeki Yalnız I ile C seçeneğindeki I ve III arasında kaldım."},
                {"role": "assistant", "content": "Aynı noktayı netleştirelim: tarihçi belgeleri eleştirel ve nesnel yorumlarken olayları 'o dönemin şartları göz önünde bulundurarak' anlamak zorundadır; Orta Çağ'daki bir kralın kararını ancak kendini o çağın koşulları yerine koyarak, yani tarihsel empati kurarak açıklayabilirsin. Buna göre III'ü eklemen gerekmez mi?"},
            ],
            "Dönemin koşullarını hesaba katmak zaten tarihsel empati yapmakla mümkün oluyormuş.",
            "Belgeleri nesnel biçimde yorumlamakla geçmişteki insanların kararlarını kendi dönem şartları içinde anlamaya çalışmak birbirini tamamlar. Buna karşılık bugünün evrensel kurallarını geçmişe taşımak anakronizme düşeceğinden II. yargı yöntem dışında kalıyor.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Üçü de bir tarih tezinde bulunması gereken güzel şeylerdir diye E şıkkını yani hepsini işaretledim."},
                {"role": "assistant", "content": "Bir ifade kulağa olumlu gelse bile tarih biliminin yöntemiyle çelişebilir: II. öncülde tarihî olayları 'günümüz evrensel kurallarına göre değerlendirmek' yazıyor; oysa Orta Çağ yönetimini XXI. yüzyılın demokrasi ya da hukuk ölçüleriyle yargılarsan dönemin kendi koşullarını yok saymış olursun. Hangi öncül bilim dışına düşüyor?"},
            ],
            "Kulağa modern gelse de II numaralı öncül dönemin şartlarını atlayıp bugüne göre yargılamak oluyormuş.",
            "Modern bir ilke gibi görünse de bugünün ölçütlerini geçmişe uygulamak tarihsel bağlamı zedeler. Dönemin koşullarını empatiyle kavramak ve kaynakları eleştirel okumak ise tarih metodolojisinin birbiriyle uyumlu iki temel adımıdır.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm C çıktı, I ve III. Günümüz kurallarına göre bakmama ilkesi de aynı zamanda empatinin zıddı oluyormuş."},
                {"role": "assistant", "content": "Tarih araştırmasında kaynaklardaki bilgiler eleştirel ve objektif bir yaklaşımla yorumlanmalı, olaylar o dönemin kendi şartları içinde yani tarihsel empati kurularak değerlendirilmelidir. Olayları günümüzün evrensel kurallarına göre yargılamak tarihsel bağlamı bozduğu için II dışarıda kalır ve doğru yanıt C şıkkı olur."},
            ],
            "Objektif belge yorumu ile dönemin şartlarını empatiyle anlama birlikte gidiyormuş.",
            "Doğru yanıt C şıkkındaki I ve III'tür. Tarih araştırmasında belgelerin objektif biçimde yorumlanması ve olayların dönemin kendi şartları içinde tarihsel empatiyle değerlendirilmesi gerekir; olayları günümüzün evrensel kurallarına göre yargılamak ise anakronizme yol açtığı için yöntemle bağdaşmaz.",
        ),
    ],
}
