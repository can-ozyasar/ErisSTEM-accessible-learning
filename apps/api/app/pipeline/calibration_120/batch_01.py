"""Hand-authored multi-turn dialogues for Batch 1 (Questions 13-24)."""
from __future__ import annotations

from . import sc

BATCH_01 = {
    "licensed-565dd3d931ec9dc20d8d": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Soruda 'dinî sembol ve ünvanların suistimal edilmesi' derken tam olarak hangi düzenlemeyi kastediyor, çıkaramadım.",
            "Cumhuriyet'in ilk yıllarında nüfus ve resmî işlemlerde kişiler yalnız ön adlarıyla anıldığı için karışıklık çıkıyordu; ayrıca 'hacı, hafız, molla, ağa, paşa' gibi lakap ve ünvanlar toplumsal ayrıcalık yaratıyordu. Bu hem eşitliği hem de dinî sıfatların kötüye kullanımını önleyen adımın hangi kanun ve tamamlayıcı düzenlemeyle atıldığını şıklarda ara.",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Dinî ünvanlar geçtiği için Şeriye ve Evkaf Vekâletinin kaldırılmasını seçtim, yanlış mı?"},
                {"role": "assistant", "content": "Dinî kavram görününce oraya gitmek kolay oluyor, ama o vekâletin kaldırılması devlet yönetiminde ve vakıflarda kurum değişikliğiydi. Sorunun ilk şartına da bak: aynı düzenleme vatandaşlar arasında günlük hayatta ve resmî kayıtlarda 'toplumsal eşitliği' de sağlamış olmalı."},
            ],
            "Doğru, vekâletin kaldırılması kurumlarla ilgiliydi; günlük hayatta herkesin eşit anılması başka bir şey olmalı.",
            "Bu farkı koruyarak şıklara dön: hangi düzenleme hem lakap ve ünvan ayrıcalığını ortadan kaldırıp herkesi eşit yurttaş kıldı, hem de dinî sıfatların kötüye kullanılmasının önünü kesti?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Aşar vergisi tarımla, Millet Mektepleri de okumayla ilgili olduğu için A ve D'yi eledim."},
                {"role": "assistant", "content": "Tarım vergisiyle yetişkin eğitimini ayırman tutarlı. Kalan üç seçenek içinde Tevhid-i Tedrisat eğitim birliğiyle ilgili; geriye kalan iki seçenekten hangisi toplumsal yaşamda ayrıcalıklı hitapları da kaldırmıştı?"},
            ],
            "Hitaplar ve lakaplar kaldırılınca herkes aynı biçimde kaydedilmişti.",
            "Kişilerin ön adlarının yanına aile adı getiren kanun ile lakap ve ayrıcalık bildiren sıfatları yasaklayan tamamlayıcı düzenlemeyi düşündüğünde, kalan iki seçenekten hangisi doğrudan bireylerin eşit kimliğini kuruyor?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "C ile E şıkkı arasında kaldım. İkisi de laiklikle ilgili görünmüyor mu?"},
                {"role": "assistant", "content": "İkisinde de laiklik boyutu var, kararsız kalman doğal. Fark şu: biri doğrudan şeriye ve vakıf işlerini yöneten bakanlığı kaldıran siyasi-idarî adım, diğeri ise halkın günlük yaşamda 'ağa, hacı, molla, bey' gibi sıfatlar yerine eşit aile adıyla anılmasını sağlayan toplumsal adım. Sorunun aradığı hangisi?"},
            ],
            "Toplumsal eşitlik ve dinî ünvanların suistimali deyince halkın günlük adlandırılması öne çıkıyor.",
            "Bakanlık düzeyindeki kurumsal değişiklik yerine halkın günlük yaşamda ayrıcalıklı sıfatlar olmadan anılmasını sağlayan düzenlemeyi öne çıkardığında, hem halkçılık hem laiklik yönünü birlikte taşıyan seçenek hangisi oluyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Eğitimde herkes eşit okusun diye Tevhid-i Tedrisat Kanunu'nun hem eşitliği hem dinî konuları çözdüğünü düşünüp B'yi seçtim.",
            "Tevhid-i Tedrisat eğitimde fırsat eşitliği ve laiklik açısından çok önemliydi ama şahıs adlarındaki lakapları ve dinî sıfatların toplum içinde suistimal edilmesini düzenlemedi. Sorudaki 'dinî sembol ve ünvanlar' ipucunu dikkate alarak seçenekleri bireylerin toplumsal statü ve hitap düzeni gözüyle yeniden değerlendir.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözümü açtım, Soyadı Kanunu'ymuş. Bunun yanında unvanların kaldırılması da bu kanunla mı bağlanıyordu?"},
                {"role": "assistant", "content": "1934'te Soyadı Kanunu'nun kabulünden hemen iki gün sonra, bu kanunu tamamlamak üzere lakap ve ünvanların kaldırılmasına dair ek kanun çıkarıldı. Böylece 'ağa, hacı, hafız, molla, paşa, bey' gibi ayrıcalık bildiren sıfatlar kaldırılarak hem toplumsal eşitlik sağlandı hem dinî ünvanların istismarı önlendi."},
            ],
            "Şimdi oturdu, yani C şıkkı hem halkçılığı hem de laikliği toplumsal hayatta birleştirmiş.",
            "Öyle; Soyadı Kanunu ve onu tamamlayan ünvanların kaldırılması düzenlemesi resmî belgelerde karmaşayı bitirip herkesi kanun önünde eşit anılır kıldığı için doğru yanıt C şıkkıdır.",
        ),
    ],
    "licensed-1c9b10f493203ad5c172": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Sivil savunma kavramının I. Dünya Savaşı ile ne ilgisi var, E şıkkını hiç duymamıştım.",
            "I. Dünya Savaşı'nda uçaklar, uzun menzilli toplar ve yeni silah teknolojileri kullanılınca savaş yalnız cephede kalmadı, şehirlerdeki sivil halkı da tehdit etti; bu yüzden 'sivil savunma' kavramı o savaşın ardından yaygınlaştı. Şimdi soru kökündeki 'sonuçları arasında yer almaz' uyarısına dikkat ederek şıkların savaşın bitiminden önce mi yoksa sonra mı ortaya çıktığına bak.",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Milletler Cemiyeti fikrini Wilson ortaya atmıştı diye düşünüp Milletler Cemiyeti ile Wilson İlkelerini aynı zamanlı sandım."},
                {"role": "assistant", "content": "İkisini birbirine bağlayan nokta Woodrow Wilson olduğu için karıştırmak kolay. Ama biri savaş henüz bitmemişken ABD savaşa girerken açıklanan prensip bildirgesiydi; diğeri ise savaş bittikten sonraki konferansta fiilen kurulan uluslararası örgüttü. Bu zaman sırasına göre hangisi savaşın 'sonucu' olamaz?"},
            ],
            "Savaş bitmeden önce yayımlanan metin savaşın sonucu sayılamaz o zaman.",
            "Zaman sıralamasını doğru yere koyduğunda düğüm çözülüyor; savaş henüz sürerken yayımlanan bir bildiriyi I. Dünya Savaşı'nın sonucu sayamayız. Kalan seçenekler içinde 1918 sonbaharındaki ateşkes ve barış görüşmelerinden önce açıklanan gelişme hangisiydi?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Paris Barış Konferansı ve Versay Antlaşması savaşı bitiren toplantılar olduğu için A, B ve D'yi eledim."},
                {"role": "assistant", "content": "Barış konferansı, antlaşma ve ardından kurulan uluslararası örgüt kesinlikle savaş sonrası gelişmeler. Kalan iki şık içinde biri yeni silahların cephe gerisini de vurmasıyla doğan kavram, diğeri ise savaş sürerken ABD başkanının duyurduğu ilkeler. Bu ikisinden hangisi savaş bitmeden önce gerçekleşti?"},
            ],
            "Sivil savunma savaşın doğurduğu bir sonuçtu demek ki; diğeri savaş sırasındaydı.",
            "Zaman çizgisini kurduğun yer isabetli: sivil savunma savaşın yeni silahlarının doğurduğu bir sonuçken, ABD başkanının henüz çatışmalar sürerken ilan ettiği belge savaşın bitiminden önceye düştüğü için hangisi savaş sonrası sonuç sayılamaz?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "C ile E şıkkı arasında kaldım. ABD ilkeleri zaten barış düzeni için yayımlanmamış mıydı, sonuç sayılmaz mı?"},
                {"role": "assistant", "content": "İçeriğinde savaş sonrası barış şartları anlatıldığı için sonuç gibi durması yanıltıcı. Ancak tarih sorularında 'savaşın sonuçları' dendiğinde 1918'de silahlar sustuktan sonra doğan gelişmelere bakılır; Ocak 1918'de savaş sürerken yayımlanan ilkeler ise savaş içi bir hamledir. Sivil savunma ise savaş teknolojisinin ortaya çıkardığı kalıcı bir sonuçtur. İki gelişmeyi bu kronolojiye göre yeniden tart."},
            ],
            "Tarihine bakınca Ocak 1918 savaşın bitişinden önceye düşüyor.",
            "Tam olarak o tarih farkı düğümü çözüyor: savaş sürerken ilan edilenle savaş sonunda ortaya çıkan sonucu ayırdığında kalan iki seçenekten birini eleyebilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Versay Antlaşması sadece Almanya'yla yapıldığı için genel sonuçlar arasında sayılmaz diye D'yi seçtim.",
            "Versay sadece Almanya'yla imzalanmış olsa da bizzat Paris Barış Konferansı'nda kararlaştırılan ve I. Dünya Savaşı'nı resmen kapatan antlaşmalardan biridir; yani doğrudan savaşın sonucudur. Soruda aradığın şey ise zaman bakımından savaşın bitiminden önce gerçekleşmiş bir olay. Beş şıkkın tarih sırasını bu gözle gözden geçir.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm C çıktı. Wilson İlkeleri 1918'de yayımlanmıştı ama tam hangi ayda olduğunu hatırlatabilir misin?"},
                {"role": "assistant", "content": "ABD Başkanı Woodrow Wilson, 14 maddelik Wilson İlkeleri'ni 8 Ocak 1918'de, yani I. Dünya Savaşı hâlâ devam ederken yayımladı. Paris Barış Konferansı (1919), Versay Antlaşması, Milletler Cemiyeti'nin kurulması ve sivil savunma anlayışının yerleşmesi ise savaşın sona ermesiyle ortaya çıkan sonuçlardır."},
            ],
            "Anlaşıldı, savaş henüz sürerken açıklandığı için savaş sonrası sonuçlar arasında yer almıyormuş.",
            "Bu kronoloji soruyu netleştiriyor: diğer dört şık 1918 sonunda biten savaşın doğurduğu gelişmelerken Wilson İlkeleri savaş içi bir bildiri olduğu için doğru yanıt C şıkkıdır.",
        ),
    ],
    "licensed-45b888397247bc03704d": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Habsburg Hanedanlığı ve Şarlken kimdi, Kanuni zamanında Avrupa'da hangi devletle rekabet ediyordu?",
            "Habsburg Hanedanlığı, Kanuni Sultan Süleyman döneminde Şarlken'in başında olduğu ve Avrupa'da tek siyasi güç kurmaya çalışan büyük imparatorluktu. Şarlken'in Avrupa'yı birleştirme yolunda savaşıp kralını esir aldığı büyük rakip devlet Osmanlı'dan yardım istemişti; seçenekler arasında Kanuni'nin desteklediği o Katolik Avrupa krallığını ara.",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Kanuni Mohaç'a yürüdüğü için Macaristan'ı yanına çekmeye çalıştı diye C şıkkını düşündüm."},
                {"role": "assistant", "content": "Mohaç Seferi doğrudan Macaristan üzerine yapıldı, fakat dostluk veya ittifak için mi yoksa Macar Kralı Layoş'un düşmanca tutumunu cezalandırıp Habsburglara destek vermesini önlemek için mi düzenlendi?"},
            ],
            "Düşmanca tutumunu cezalandırmak içinse Macaristan Osmanlı'nın yanına çekmeye çalıştığı müttefik değilmiş demek ki.",
            "Mohaç Seferi'nin asıl gerekçesini düşününce Macaristan ittifak aranan taraf olmaktan çıkıyor; Avrupa'daki Hristiyan birliğini bölmek amacıyla Kanuni'nin yardım isteğine olumlu yanıt verip kendi yanına çektiği o krallık kalan dört devlet arasında hangisidir?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Macaristan'la Mohaç'ta savaştık, Safevilerle de doğuda rakiptik; zaten Portekiz de Hindistan sularında rakipti diye C ve E'yi eledim."},
                {"role": "assistant", "content": "Doğudaki ve denizlerdeki rakipleri ayırman tutarlı. Kalan şıklar arasında 1525'te kralı Şarlken'e esir düşünce annesinin Kanuni'den mektupla yardım istediği büyük kara devleti hangisiydi?"},
            ],
            "Kralı I. Fransuva esir düşen ülkeyi hatırladım galiba, Pavia Savaşı sonrasıydı.",
            "Hatırladığın esaret olayı tam da Kanuni'nin Avrupa'daki Hristiyan birliğini bölmek için destek verdiği ittifakın başlangıcıdır. Kralı Şarlken'e esir düşünce Osmanlı'dan yardım isteyen o kara devleti kalan seçeneklerden hangisi?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Fransa ile İngiltere arasında kaldım. Osmanlı sonradan İngiltere'ye de ticaret izni vermemiş miydi?"},
                {"role": "assistant", "content": "İngiltere ve Hollanda ile ilişkiler ağırlıklı olarak XVI. yüzyılın son çeyreğinde ve XVII. yüzyılda öne çıktı. Sorudaki I. Süleyman döneminde Şarlken'le Avrupa hâkimiyeti mücadelesine girip 1526 Mohaç Seferi öncesinde Osmanlı'dan acil yardım isteyen ülke kıta Avrupa'sında doğrudan Habsburglarla komşu olan hangi devletti?"},
            ],
            "Kıta Avrupa'sında Şarlken'in batı sınırında sıkışan devlet Fransa'ydı, İngiltere ada devletiydi.",
            "Dönem ve coğrafya ayrımını yan yana koyduğunda iki adaydan hangisinin Kanuni'nin 1520'lerde yanında tuttuğu müttefik olduğu netleşiyor; buna göre seçimini tamamla.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Venedik denizci olduğu için ona karşı yine başka bir okyanus denizcisi Portekiz'le anlaşılmıştır diye E'yi düşündüm.",
            "Okyanuslarda Portekiz Osmanlı'nın rakibiydi; üstelik Kanuni'nin buradaki önceliği Avrupa'da Şarlken'e karşı tek bir Haçlı cephesi kurulmasını engellemekti. Bu yüzden kara gücüyle Şarlken'i batıdan sıkıştıran ve kralı esir düştüğü için Osmanlı'dan mektupla destek isteyen ülkeyi şıklarda ara.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A şıkkı Fransa'ymış. Mohaç Seferi ile Fransa'ya yardım arasındaki bağı kısaca özetler misin?"},
                {"role": "assistant", "content": "1525'te Fransa Kralı I. Fransuva, Kutsal Roma-Germen İmparatoru Şarlken'e esir düşünce hem kendisi hem annesi Kanuni Sultan Süleyman'dan yardım istedi. Kanuni de Avrupa devletlerinin Osmanlı'ya karşı birleşmesini önlemek amacıyla Fransa'yı desteklemeyi seçti ve 1526'da Macaristan üzerine Mohaç Seferi'ni düzenledi."},
            ],
            "Yani Fransa'yı destekleyerek Avrupa'daki siyasi birliği bölmeyi amaçlamış.",
            "Doğru bağladın: I. Süleyman, Habsburg kuşatmasını ve Avrupa'daki Hristiyan birliğini kırmak için Fransa'yı kendi yanında tutmuş, ticari ve siyasi imtiyazlarla bu ittifakı pekiştirmiştir; dolayısıyla doğru yanıt A şıkkıdır.",
        ),
    ],
    "licensed-c46409e579bb3f433a7b": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Mebusan Meclisi tam olarak hangi olay üzerine kapandı, 11 Nisan 1920 tarihini unutmuşum.",
            "12 Ocak 1920'de İstanbul'da toplanan son Osmanlı Mebusan Meclisi, 28 Ocak'ta vatanın bölünmezliğini ilan eden Misak-ı Millî kararlarını kabul etmişti. Bu kararlardan rahatsız olan İtilaf Devletleri'nin hemen ardından İstanbul'da attığı çok sert bir adım meclisin toplanmasını imkânsız hâle getirdi; şıklarda o olayı ara.",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Sevr Antlaşması yüzünden mi Meclis dağıtıldı, yoksa Havza Genelgesi mi buna sebep oldu?"},
                {"role": "assistant", "content": "İki olayın tarih sırasına bakalım: Havza Genelgesi 1919 Mayıs'ında, yani Mebusan Meclisi henüz seçilip açılmadan önce yayımlanmıştı. Sevr Antlaşması ise 1920 Ağustos'unda, yani Meclis hukuken kapandıktan aylar sonra imzalandı. Nisan 1920'de Meclisi kapanmaya götüren olay bu iki tarihin tam ortasında, Mart 1920'de yaşandı. O gün İstanbul'da ne olmuştu?"},
            ],
            "Mart 1920'de İtilaf Devletleri İstanbul'a asker çıkarıp meclisi basmıştı galiba.",
            "Olay sırasını doğru yere koydun: Havza Genelgesi meclis açılmadan önce, Sevr ise kapanıştan aylar sonraydı. Mebusan Meclisinin Nisan 1920'de hukuken son bulmasına doğrudan yol açan Mart 1920 olayı seçeneklerden hangisidir?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Havza Genelgesi ile Kuvayımilliye 1919'da başladığı için B ve E'yi eledim; Sevr de Ağustos 1920'deydi diye D'yi de çıkardım."},
                {"role": "assistant", "content": "Tarih sırasıyla üç şıkkı hatasız elemişsin. Kalan iki seçenek içinde 'geniş katılımlı mitingler' ile Misak-ı Millî'ye tepki olarak İtilaf Devletleri'nin İstanbul'da yaptığı müdahaleyi karşılaştır; hangisi bir parlamentonun basılıp vekillerin tutuklanmasına yol açtı?"},
            ],
            "Mitingler İzmir'in işgalinden sonra halkın tepkisiydi, meclisi kapatacak bir müdahale değildi.",
            "Bu karşılaştırmayı koruduğunda Mebusan Meclisi'nin Nisan 1920'de hukuken sona ermesine doğrudan yol açan sebep açıkta kalıyor; seçimini buna göre tamamla.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "C ile D arasında gidip geliyorum. Sevr kabul edilsin diye Meclisi kapatmış olamazlar mı?"},
                {"role": "assistant", "content": "Bağlantı mantıklı görünüyor ama sırayı ters kurmayalım: Mebusan Meclisi Misak-ı Millî'yi kabul edince İtilaf Devletleri hemen 16 Mart 1920'de harekete geçti, vekilleri tutuklayıp sürgüne gönderdi ve 11 Nisan'da Meclis hukuken kapandı. Sevr ise bundan dört ay sonra, Ağustos 1920'de gündeme geldi. Bu sıraya göre hangisi Nisan 1920'deki kapanışın doğrudan sebebidir?"},
            ],
            "Dört ay sonraki antlaşma önceki kapanışın sebebi olamaz, demek ki Mart 1920'deki olay sebepmiş.",
            "Tarih sırasını böyle kurduğunda neden-sonuç ilişkisi kendiliğinden netleşiyor. Nisan 1920'deki hukuki kapanışı doğrudan tetikleyen Mart 1920 gelişmesi iki seçenekten hangisi oluyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "İstanbul'da büyük mitingler yapıldığı için düzen bozuldu ve meclis kapandı diye A'yı düşündüm.",
            "İstanbul'daki büyük mitingler Mayıs 1919'da İzmir'in işgalini protesto etmek için yapılmıştı; yani Meclisin dağılmasıyla aynı döneme ait değil. Misak-ı Millî kararlarından rahatsız olan İtilaf Devletleri'nin 16 Mart 1920'de şehirde gerçekleştirdiği fiilî adımı seçeneklerde tekrar ara.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm C şıkkıymış. Meclisin kapanması ile TBMM'nin açılması arasındaki bağı da kısaca söyleyebilir misin?"},
                {"role": "assistant", "content": "Mebusan Meclisi'nin 28 Ocak 1920'de Misak-ı Millî'yi kabul etmesi üzerine İtilaf Devletleri 16 Mart 1920'de İstanbul'u resmen işgal edip meclisi dağıttı ve bazı vekilleri tutukladı; bunun sonucunda meclis 11 Nisan 1920'de hukuken sona erdi."},
            ],
            "Sonra da Mustafa Kemal Ankara'da yeni bir meclis toplanması için çağrı yapmış oluyor.",
            "Bağlantı tam olarak bu: işgal İstanbul'daki meclisin çalışmasını imkânsız kılınca 19 Mart'ta yayınlanan genelgeyle Ankara'da millî meclisin açılış yolu hızlandı. Dolayısıyla Mebusan Meclisinin son bulmasının sebebi C şıkkıdır.",
        ),
    ],
    "licensed-6fc8fa4b3aabfcceb4dd": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Millet Mektepleri tam olarak kimler için ve ne zaman açılmıştı, A ve C dışındakileri ayıramıyorum.",
            "1928'de yeni Türk alfabesi kabul edilince yetişkin halkın kısa sürede okuma yazma öğrenebilmesi için tüm yurtta Millet Mektepleri açıldı ve Mustafa Kemal'e Başöğretmenlik ünvanı verildi; dersleri valilerden muhtarlara kadar yerel yöneticiler yürüttü. Bu çerçevenin dışında kalan, ilkokul çağındaki çocukların okul sistemini düzenleyen çok daha önceki yasaya ait madde seçenekler arasında hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Okuma yazma seferberliği olunca ilköğretimin zorunlu olması da Millet Mektepleri'nin parçası sayılmaz mı?"},
                {"role": "assistant", "content": "İkisi de okuryazarlığı artırmayı hedeflediği için çok sık karıştırılıyor. Fark şu: Millet Mektepleri 1928 harf inkılabından sonra okul çağını geçmiş yetişkinlere okuma yazma öğretmek için açılan kurslardı; okul çağındaki çocukların ilköğretimini zorunlu ve parasız hâle getiren düzenleme ise 1924'te çıkarılan başka bir kanunla gelmişti. Bu ayrımla bakınca hangisi 1928'deki okullarla ilişkilendirilemez?"},
            ],
            "1924'teki kanun Tevhid-i Tedrisat'tı galiba; yani okul çağı düzenlemesi orada yapılmış.",
            "İki kanunun dönem ve hedef kitle farkını netleştirmiş oldun; yetişkinlere okuma yazma öğretmeyi amaçlayan Millet Mekteplerinin değil, 1924 eğitim yasasının getirdiği ilköğretim düzenlemesi seçeneklerden hangisi oluyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Başöğretmenlik ve yetişkinlere okuma yazma kesin Millet Mektepleriyle ilgili; yerel yöneticileri de hatırlıyorum sanki, o yüzden A, C, D'yi eledim."},
                {"role": "assistant", "content": "Üç doğrudan özelliği ayırmışsın; gerçekten valiler, kaymakamlar ve muhtarlar bu seferberlikte görev aldı. Kalan iki seçenek arasında 'eğitimde fırsat eşitliği' mi yoksa 1924'te kabul edilen okul sistemine dair kural mı 1928'deki Millet Mektepleriyle doğrudan örtüşmüyor?"},
            ],
            "Fırsat eşitliği yetişkinlerin de okuma öğrenmesiyle uyumlu gibi ama diğer şık daha çok ilkokul kanunu gibi duruyor.",
            "Yetişkinlere ücretsiz okuma yazma imkânı sunan Millet Mektepleri fırsat eşitliğini desteklerken, ilkokul çağındaki çocukların zorunlu ve parasız eğitimini 1924'teki Tevhid-i Tedrisat Kanunu düzenlediği için kalan iki seçenekten hangisi 1928 seferberliğinin dışında kalır?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "D şıkkı ile E şıkkı arasında kaldım. Yerel yöneticilerin bu okullarla ne ilgisi var ki?"},
                {"role": "assistant", "content": "Harf inkılabından sonra okuma yazma seferberliğini tek başına Maarif Vekâleti yürütemeyeceği için her köy ve ilçede valiler, kaymakamlar, nahiye müdürleri ve muhtarlar mekteplerin açılmasından bizzat sorumlu tutuldu. Öte yandan kalan diğer seçenek ise 1924 tarihli Tevhid-i Tedrisat Kanunu'nun bir maddesidir. Bu iki bilgiyi karşılaştırdığında hangisi dışarıda kalıyor?"},
            ],
            "Vali ve muhtarlar sahiden Millet Mektepleri yönetmeliğinde görev almışsa öteki şık Tevhid-i Tedrisat'a kalıyor.",
            "Yerel yöneticilerin bu okullardaki görevini ayırdığında aradaki fark belirginleşiyor. Yetişkinlere yönelik okuma yazma seferberliğinden çok 1924 tarihli eğitim düzenlemesine ait olan madde zaten elinde kalıyor.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Millet Mektepleri zaten yetişkinlere yönelik olduğu için fırsat eşitliğiyle ilgisi yoktur diye B şıkkını seçtim.",
            "Geçmişte okul imkânı bulamamış köylüye, kadına ve işçiye ücretsiz okuma yazma öğretmek tam da eğitimde fırsat eşitliğini tabana yayma çabasıdır. Soruda aradığın ise 1928'deki bu mekteplerle değil, 1924'te çıkarılan Tevhid-i Tedrisat Kanunu'yla getirilen bir ilköğretim düzenlemesi; seçenekleri bu ayrımla tekrar oku.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E şıkkı çıktı. İki eğitim adımını tarih sırasıyla kısa bir cümlede ayırabilir miyiz?"},
                {"role": "assistant", "content": "3 Mart 1924'teki Tevhid-i Tedrisat Kanunu ile öğretim kurumları birleştirildi ve ilköğretim zorunlu ile parasız hâle getirildi. 1928'deki Millet Mektepleri ise yeni Latin harflerini yetişkin halka öğretmek üzere yerel yöneticilerin katkısıyla yürütülen ve Mustafa Kemal'e Başöğretmenlik ünvanını kazandıran okuma yazma seferberliğidir."},
            ],
            "Anlaşıldı, ilköğretimi zorunlu ve parasız yapmak 1924 Tevhid-i Tedrisat'ın maddesi olduğu için dışarıda kalıyormuş.",
            "Özetlediğin gibi ilk dört seçenek 1928'deki Millet Mektepleri seferberliğinin doğrudan sonuçlarıdır; ilköğretimin zorunlu ve parasız olması Tevhid-i Tedrisat Kanunu ile getirildiği için doğru yanıt E şıkkıdır.",
        ),
    ],
    "licensed-6717d8bf815dc4ddc333": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Oyalama taktiği ve sembolik savaş ilanı ne demek, C, D ve E gerçekte oldu mu?",
            "1939-1945 arasında Müttefikler Türkiye'yi fiilen cepheye çekmek isteyince Türkiye hazırlık eksiklerini gerekçe göstererek savaşa girmeyi erteleyen bir diplomasi yürüttü; 23 Şubat 1945'te de yalnızca San Francisco Konferansı'na ve BM kurucu üyeliğine katılabilmek için Almanya ve Japonya'ya fiilî çatışmaya girmeden savaş ilan etti. Şimdi tüm şıklara tek tek 1939-1945 yılları arasında gerçekleşip gerçekleşmediği açısından bak.",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Balkan Antantı da İtalya ve Almanya tehdidine karşı imzalanmamış mıydı? Niçin bu soruda yer almasın?"},
                {"role": "assistant", "content": "Balkan Antantı gerçekten de İtalyan ve Bulgar yayılmacılığına karşı kurulmuş bir güvenlik paktıydı, o yüzden kulağa çok uyumlu geliyor. Ancak sorunun başındaki tarih aralığına bak: 1939-1945 II. Dünya Savaşı yılları diyor. Balkan Antantı savaş başlamadan çok önce, Atatürk döneminde hangi yılda imzalanmıştı?"},
            ],
            "1934 yılındaydı galiba, yani savaş başlamadan beş yıl önce imzalanmış.",
            "Hafızan yanıltmadı; 1934 tarihli o bölgesel pakt Atatürk dönemine aittir ve savaş başlamadan beş yıl önce kurulmuştur. Bu dönem farkı, 1939-1945 aralığının dışında kalan ifadeyi açıkça ayırıyor.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "İngiltere ile görüşüldüğünü ve denge politikası izlendiğini biliyorum, sonlara doğru da BM için savaş ilan edilmişti; A, C ve E'yi eledim."},
                {"role": "assistant", "content": "Üç temel adımı savaş dönemine doğru yerleştirmişsin. Kalan iki seçenekten biri Müttefiklerin baskısına karşı ordunun eksiklerini öne sürüp zaman kazanma siyaseti; diğeri ise savaş çıkmadan yıllar önce kurulmuş bir bölgesel pakt. Hangisi 1939-1945 aralığının dışında kalıyor?"},
            ],
            "Oyalama taktiği savaş içindeydi, bölgesel pakt ise Atatürk dönemindeydi.",
            "Savaş öncesi ile savaş içi diplomasi arasındaki bu sınırı koruduğunda kalan iki şıktan biri kendiliğinden eleniyor; kararını buna göre ver.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B şıkkı ile D şıkkı arasında kaldım. 'Oyalama taktiği' derken Türkiye gerçekten savaştan kaçmaya çalıştı mı?"},
                {"role": "assistant", "content": "İsmet İnönü yönetimi hem askerî ve ekonomik hazırlıksızlık hem de toprak bütünlüğünü koruma kaygısıyla Müttefiklerin ısrarlı taleplerine karşı silah ve malzeme eksiklerini ileri sürüp savaşa fiilen girmeyi hep erteledi. Diğer seçenek ise 1934 yılında, yani II. Dünya Savaşı başlamadan beş yıl önce atılan bir adımdır. Bu tarih bilgisini kullanarak iki şıktan hangisi 1939-1945 aralığının dışında kalıyor?"},
            ],
            "Demek ki oyalama taktiği savaş yıllarının politikası, diğeri ise 1934 yılına ait.",
            "Bu ayrımı kurduğun için tereddüt edecek bir nokta kalmadı; 1934 tarihli adımın savaş yıllarındaki denge siyasetiyle aynı döneme düşmediği açıkça görülüyor.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Türkiye zaten tarafsız olduğu için Almanya ve Japonya'ya savaş ilan etmemiştir diye düşünüp E şıkkını yanlış saydım.",
            "Türkiye savaşın neredeyse tamamında çatışma dışı kaldı ama tam savaş biterken, Şubat 1945'te Birleşmiş Milletler kurucu üyesi olabilmek için resmen savaş ilan edip cepheye asker göndermedi; soru kökündeki 'sembolik olarak' sözü tam da bunu anlatıyor. Şimdi soru tarih aralığı olan 1939-1945 dışına taşan çok daha erken tarihli bir pakt olup olmadığına şıklarda bak.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B şıkkıymış. 1934 Balkan Antantı ile 1939 Ankara Paktı arasındaki farkı hızlıca netleştirebilir miyiz?"},
                {"role": "assistant", "content": "Balkan Antantı 9 Şubat 1934'te, Atatürk döneminde yaklaşan savaş tehlikesine karşı Türkiye, Yunanistan, Yugoslavya ve Romanya arasında imzalandı; yani II. Dünya Savaşı başlamadan beş yıl önceydi. 1939-1945 arasında ise Türkiye İngiltere ve Fransa ile görüşmeler yürüttü, tarafsız denge ve oyalama izledi ve Şubat 1945'te BM için sembolik savaş ilan etti."},
            ],
            "İkisinin tarihleri 1934 ve 1939 olduğu için Balkan Antantı savaş dönemi dışında kalıyormuş.",
            "Ayırıcı çizgi tarih aralığıdır: İtalya tehdidine karşı Balkan Antantı 1934'te, yani II. Dünya Savaşı (1939-1945) başlamadan önceki Atatürk döneminde imzalandığı için doğru yanıt B şıkkıdır.",
        ),
    ],
    "licensed-71ad68f256c15bc069b5": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Burgundlar ve Vandallar gibi isimleri hiç duymadım; Kavimler Göçü kavimlerini nereden ayırt edeceğim?",
            "IV. yüzyılda Hunların batıya ilerlemesiyle Avrupa'ya göç edip Roma sınırlarına giren Cermen ve diğer kavimler arasında Vizigotlar, Ostrogotlar, Vandallar, Burgundlar, Franklar, Angıllar ve Saksonlar yer alır. Şıklardan biri ise Antik Çağ'dan beri zaten Akdeniz ve Ege kıyılarında yerleşik olan, Roma öncesi dönemden bilinen eski Yunan halkıdır; o yerli halkı seçeneklerde ara.",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Grekler de Roma döneminde Balkanlar'da yaşamıyor muydu, göçe karışanlardan biri olamazlar mı?"},
                {"role": "assistant", "content": "Greklerin Roma coğrafyasında bulunması kafa karıştırabiliyor. Fakat soru Roma topraklarına sonradan dışarıdan giren 'Barbar Kavimler'i soruyor. Romalıların 'barbar' diye nitelediği gruplar Akdeniz uygarlığının yerlisi olan Eski Yunan toplumu muydu, yoksa kuzeyden ve doğudan göçle gelen Germen boyları mıydı?"},
            ],
            "Yunanlılar zaten antik dönemden beri Ege ve Akdeniz'deydi, kuzeyden sonradan gelmediler.",
            "Yerleşik Akdeniz uygarlığı ile kuzeyden göçen kavimler ayrımını koyduğunda beş seçenek içinde dışarıda kalan ad kendiliğinden ortaya çıkıyor; seçimini yap.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Vizigotlar, Ostrogotlar ve Vandallar'ı Kavimler Göçü konusunda hatırlıyorum; B, D ve E'yi eledim."},
                {"role": "assistant", "content": "Got kollarını ve Vandalları doğru elemişsin. Kalan iki seçenekten biri Ren havzasından Avrupa içlerine göçen Germen boylarından biri, diğeri ise antik Yunan dünyasının yerleşik adı. Bu ikisinden hangisi Kavimler Göçü'yle sonradan gelenlerden olamaz?"},
            ],
            "Antik Yunan dünyası göçle sonradan gelmiş olamaz, zaten oradaydı.",
            "Antik Çağ'dan beri Doğu Akdeniz ve Ege dünyasında yerleşik olan bu toplum, IV. yüzyılda kuzeyden Roma sınırlarına yürüyen göç dalgasının parçası olamayacağına göre kalan iki seçenekten hangisi dışarıda kalır?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Burgundlar ile Grekler arasında kaldım; Burgundlar adını hiç duymadığım için o değilmiş gibi geldi."},
                {"role": "assistant", "content": "Bir ismi az duymuş olmak onu otomatik olarak dışarıda bırakmaz; Burgundlar, Franklar ve Süevler gibi Kavimler Göçü'yle Batı Avrupa'ya göçen Germen kavimlerinden biridir. Öteki seçeneğe ise tarihsel anlamıyla bak: 'Grek' sözcüğü hangi antik uygarlığın adıdır ve IV. yüzyılda mı ortaya çıkmıştır?"},
            ],
            "Grekler Eski Yunan demekse çok daha önceden Akdeniz'deydi.",
            "İsimleri az duymak yerine bu köken bilgisine yaslanman çok daha sağlam bir yol; Eski Yunan uygarlığının IV. yüzyıldaki göç dalgasıyla Roma sınırlarına giren barbar kavimlerden sayılmayacağı böylece ortaya çıkıyor ve Antik Yunan dünyasına işaret eden seçenek diğer Germen boylarından ayrılıyor.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Vandallar Kuzey Afrika'da devlet kurduğu için Roma'ya girmemiştir diye düşünüp E şıkkını seçtim.",
            "Vandalların Kuzey Afrika'ya kadar ilerlemesi zaten Kavimler Göçü'nün bir parçasıydı; önce Roma topraklarına girip Batı Avrupa ve İspanya üzerinden Afrika'ya geçtiler, hatta sonradan Iustinianos Kuzey Afrika'yı Vandallardan geri aldı. Bu yüzden Kavimler Göçü'yle hiç ilgisi olmayan, zaten Antik Çağ'dan beri Doğu Akdeniz'de yerleşik bir uygarlığın adını taşıyan seçeneği ara.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm C şıkkı Greklermiş. Kısaca öteki dört kavmin ortak yönünü toparlar mısın?"},
                {"role": "assistant", "content": "Burgundlar, Vizigotlar, Ostrogotlar ve Vandallar, Hunların batıya hareketi üzerine IV. yüzyıldan itibaren Roma İmparatorluğu topraklarına giren Germen kökenli kavimlerdir. Grekler ise Antik Yunan uygarlığının yerli halkı olup bu göç dalgasıyla sonradan gelen barbar kavimlerden değildir."},
            ],
            "Anladım, diğer dördü sonradan göç eden Germen kavimleriymiş.",
            "Burgundlar, Vizigotlar, Ostrogotlar ve Vandallar Kavimler Göçü sırasında Roma topraklarına giren Germen kavimleriyken Antik Yunan halkını ifade eden C şıkkındaki Grekler göçle sonradan gelenlerden değildir.",
        ),
    ],
    "licensed-3e352091c06a38e6a8bd": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Feshane ve Balta Limanı tam olarak neydi? Hangisi yerli üretime zarar verdi bilmiyorum.",
            "XIX. yüzyılda Osmanlı'da Feshane ve Beykoz gibi modern fabrikalar devletin kendi sanayi mallarını üretmek için açıldı. Balta Limanı Ticaret Antlaşması ise İngiltere ile imzalanıp iç gümrükleri kaldıran ve yabancı tüccara serbest ticaret hakkı tanıyan bir antlaşmaydı. Şimdi soru kökündeki 'destekleyici sonuçlar doğurmamıştır' olumsuz ifadesine dikkat ederek hangilerinin yerli üretimi gerilettiğini sına.",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Ticaret antlaşması ticareti canlandırdığı için yerli üretimi de desteklemiş sayılmaz mı?"},
                {"role": "assistant", "content": "Ticaret hacminin artması her zaman yerli üreticinin lehine çalışmaz. Bu antlaşmayla iç gümrükler kaldırılıp İngiliz tüccara çok düşük vergiyle serbest satış hakkı verilince, ülkeye ucuz Avrupa sanayi malları girdi. Böyle bir ortamda Osmanlı'nın küçük esnaf ve atölyeleri rekabet edebildi mi?"},
            ],
            "Ucuz yabancı mallar gelince yerli üretici dayanamamış olabilir.",
            "Bu karşılaştırmadan yola çık: bir yanda doğrudan yerli malı üreten fabrikalar, diğer yanda yabancı malların ülkeye girişini hızlandıran bir antlaşma var. Soru 'destekleyici sonuçlar doğurmamıştır' dediğine göre hangi öncül ya da öncülleri seçmelisin?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Feshane ile Beykoz Çini Fabrikası yerli üretim yaptığı için onları eledim, geriye III kaldı."},
                {"role": "assistant", "content": "İki sanayi tesisini doğru ayırmışsın; III. öncüldeki antlaşmanın yerli üretim üzerindeki etkisini de netleştirelim. Yabancı tüccara ayrıcalık ve serbestlik tanıyan o antlaşma yerli üretimi büyüttü mü yoksa geriletti mi?"},
            ],
            "Yabancı mallar pazarı doldurunca yerli üretim geriledi.",
            "Yabancı malların iç pazara girişiyle yerli üretimin gerilemesi, bu antlaşmanın olumsuz etkisini ortaya koyuyor. Fabrika açılışları üretimi desteklediğine göre, soru kökündeki olumsuz ifadeyle örtüşen öncülü bu karşılaştırmayla ayırt edebilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B (Yalnız III) ile D (II ve III) arasında kaldım. Beykoz Çini Fabrikası'nın da sonradan kapandığını duymuştum sanki."},
                {"role": "assistant", "content": "Osmanlı fabrikalarının uzun vadede ayakta kalmakta zorlandığı doğrudur; ama burada açılış amacı ve niteliği soruluyor. Feshane ve Beykoz Çini Fabrikası devletin kendi üretimini artırmak için kurduğu modern fabrikalardı, yani ikisi de aynı grupta yer alır. Buna karşılık Balta Limanı nasıl bir sonuç doğurdu?"},
            ],
            "O zaman I ve II aynı tarafta, III farklı tarafta kalıyor.",
            "İki fabrika aynı üretim çabasının parçası olduğuna göre ikisini ayırmak tutarsız olur; soru destekleyici sonuç doğurmayanı sorduğu için yalnızca yabancı mallara serbestlik tanıyan o antlaşmayı öne çıkaran seçenek hangisi oluyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Soru kökündeki 'doğurmamıştır' kısmını gözden kaçırıp yerli üretimi destekleyenleri işaretlemek için I ve II gibi düşündüm.",
            "Olumsuz köklü sorularda en sık yaşanan küçük dikkat kaybı bu oluyor. 'Destekleyici sonuçlar doğurmamıştır' ifadesine göre fabrika açılışlarını değil, yabancı mallara kapıyı açıp yerli üretimi gerileten gelişmeyi seçmen gerekiyor; öncülleri bu ters açıdan bir daha oku.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B şıkkı Yalnız III çıktı. Feshane ile Balta Limanı arasındaki zıtlığı bir cümlede özetleyebilir miyiz?"},
                {"role": "assistant", "content": "Feshane ve Beykoz Çini Fabrikası Osmanlı'da modern sanayi üretimi kurmak için açıldığı hâlde, 1838 Balta Limanı Ticaret Antlaşması iç gümrükleri kaldırıp İngiliz tüccara serbestlik tanıyınca yabancı mal girişi hızlandı ve yerli üretim geriledi."},
            ],
            "Yani fabrikalar yerli üretimi desteklerken antlaşma tam tersine baltalamış.",
            "Feshane ve Beykoz Çini Fabrikası yerli sanayiyi desteklerken Balta Limanı Ticaret Antlaşması yabancı mallara serbestlik tanıyarak yerli üretimi gerilettiği için desteklemeyen Yalnız III (B şıkkı) doğru yanıttır.",
        ),
    ],
    "licensed-f4f4cc9a650eb9967cef": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Laiklik daha çok din ve devlet ayrılığı değil mi, toplumun kaynaşmasına nasıl katkı sağlar?",
            "Laiklik, devletin farklı din ve mezhep mensuplarına eşit mesafede durup inanç özgürlüğünü güvenceye almasıdır; böylece toplum içinde inanç farkından doğan kutuplaşma yerine ortak yurttaşlık bağı güçlenir. Şimdi bu açıdan bakınca diğer iki ilkenin de bireyler arasındaki ayrılıkları azaltıp kaynaşmaya katkı verip vermediğini tek tek kontrol et.",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Milliyetçilik sadece kendi milletini öne çıkarmaz mı, herkesi kaynaştırmaya ters düşmez mi?"},
                {"role": "assistant", "content": "Atatürk milliyetçiliği ırk veya kan bağı ayrımına dayanmaz; ortak kültür, tarih ve vatandaşlık bilincini esas alır. Bu anlayışa göre ırk ve sınıf ayrımını reddeden bir milliyetçilik anlayışı toplumu böler mi yoksa ortak paydada birleştirir mi?"},
            ],
            "Irk ayrımını reddedip vatandaşlığı öne çıkarıyorsa birleştirici oluyor.",
            "Halkçılığın eşitlik ilkesi yanında laiklik ve Atatürk milliyetçiliğinin bu birleştirici anlamını da yan yana koyup üç öncülden hangilerinin toplumu kaynaştırdığına karar ver.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Halkçılık eşitlik demek olduğu için kesin var, milliyetçilik de birlik sağlıyor; II ve III kesin gibi ama I'de takıldım."},
                {"role": "assistant", "content": "Halkçılık ile milliyetçiliğin kaynaştırıcı yönünü doğru bağlamışsın. Şimdi I. öncüle şu açıdan bak: bir toplumda devlet farklı inanç ve mezheplere eşit davranmazsa kaynaşma olur mu, yoksa laiklik inanç yüzünden ayrımcılığı önleyerek toplumsal bağı korur mu?"},
            ],
            "Ayrımcılığı önleyip herkese eşit yaklaşırsa inanç farklılıkları çatışmaya dönüşmez.",
            "Laikliğin inanç ayrımcılığını önleyerek farklı kesimleri eşit yurttaşlıkta buluşturduğunu dikkate aldığında, halkçılık ve milliyetçilikle birlikte üç ilkenin birden toplumsal kaynaşmayı destekleyip desteklemediği nasıl görünüyor?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "D (II ve III) ile E (I, II ve III) arasında kaldım. Laikliğin doğrudan 'toplumsal kaynaşma' ile ilgisi kitapta geçiyor mu?"},
                {"role": "assistant", "content": "Atatürk ilkeleri birbirinden kopuk değildir: halkçılık hukuk önünde eşitliği, milliyetçilik ortak kimliği, laiklik ise din ve vicdan özgürlüğüyle farklı inançların barış içinde yaşamasını güvenceye alır. Üç ilkenin bu ortak toplumsal etkisini düşününce sadece ikisini almak sence yeterli olur mu?"},
            ],
            "Din ve vicdan özgürlüğü olunca kimse inancından dolayı dışlanmamış olur, yani o da bağları güçlendirir.",
            "Halkçılığın eşitlik, milliyetçiliğin ortak kültür bağı ve laikliğin inanç özgürlüğü yoluyla ayrılıkları azalttığını gördüğüne göre, elindeki iki seçenekten hangisi bu üç ilkeyi birden kapsıyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Halk doğrudan 'toplum' kelimesiyle aynı kökten olduğu için Yalnız II diyerek B şıkkını düşündüm.",
            "Kelime benzerliği halkçılığı hemen hatırlatsa da Atatürk ilkeleri toplumsal bütünlüğü tek bir ilkeye yüklemez. Ortak kültür bilinci veren ilkeyi ve farklı inançlara eşit yaklaşarak iç barışı koruyan ilkeyi de aynı soru ölçütüyle tekrar değerlendir.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E şıkkı çıktı. Üç ilkenin de nasıl aynı hedefte buluştuğunu kısaca toparlayabilir miyiz?"},
                {"role": "assistant", "content": "Halkçılık sınıf, zümre ve birey ayrıcalığını kaldırıp eşitlik kurar; milliyetçilik ırk ayrımını reddederek ortak yurttaşlık ve kültür bağını güçlendirir; laiklik ise inanç özgürlüğü sağlayıp mezhep ve din temelli ayrışmayı önler."},
            ],
            "Yani üçü birden bireylerin kaynaşmasını ve toplumsal dayanışmayı artırıyor.",
            "Laiklik inanç ayrımcılığını önleyip, halkçılık ayrıcalıkları kaldırıp, milliyetçilik ise ortak vatandaşlık bilinci kurarak bireylerin kaynaşmasını sağladığı için I, II ve III'ü kapsayan E şıkkı doğru yanıttır.",
        ),
    ],
    "licensed-681c27eff5a3ebb6d8ed": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Şıklardaki Tolunoğulları, Eyyübiler, Fatimîler falan hangi dönemdi? Kuzey Afrika ve Avrupa'ya kim geçti?",
            "İslam tarihinde Kuzey Afrika'nın fethi ilk büyük İslam hanedanlığı döneminde Kayravan şehrinin kurulmasıyla kalıcı hâle gelmiş, hemen devamında Tarık bin Ziyad komutasında Cebelitarık'tan İspanya'ya, yani Avrupa'ya geçilmiştir. Seçenekler arasında 661-750 yılları arasında Şam merkezli hüküm süren o ilk İslam hanedanlığını ara.",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Abbasiler İslam'ın en parlak dönemi olduğu için İspanya'ya da onlar geçmiştir diye C şıkkını işaretledim."},
                {"role": "assistant", "content": "Abbasilerin bilim ve kültürde çok parlak olduğu doğru, ama zaman sırasına bakalım: 750'de Abbasiler kurulduğunda Müslümanlar zaten Kuzey Afrika üzerinden Endülüs'e çoktan geçmiş, hatta Endülüs bağımsızlığını korumuştu. Abbasilerden bir önceki Şam merkezli ilk İslam hanedanı hangisiydi?"},
            ],
            "Şam merkezli hanedan 661'de Muaviye ile başlayan hanedandı.",
            "Abbasiler 750'de kurulmadan önce Şam merkezli ilk İslam hanedanlığı döneminde Kayravan kurulup Kuzey Afrika fethi tamamlanmış ve ardından İspanya'ya geçilmişti; bu kronolojiye göre doğru devlet hangisi oluyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Tolunoğulları ve Eyyübiler Mısır'da kurulan Türk-İslam devletleriydi, o zaman İslam fetihlerinin çok sonrasına kalıyorlar."},
                {"role": "assistant", "content": "Mısır'daki bu devletlerin IX. yüzyıl ve sonrasına ait olduğunu ayırman çok isabetli; Fatimîler de X. yüzyılda ortaya çıkmıştı. Kalan iki hanedandan hangisi 711'de İspanya'ya geçilmeden önce Kuzey Afrika'nın fethini tamamladı?"},
            ],
            "711 yılı Abbasilerden çok daha erken, ilk hanedan dönemi oluyor.",
            "711 yılı gerçekten Abbasilerin kuruluşundan önceki ilk hanedan dönemine denk geliyor. Kuzey Afrika fethini tamamlayıp İslam ordularını Avrupa kıtasına ulaştıran bu erken dönemin sahibi hangi devlet olur?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Emeviler ile Fatimîler arasında kaldım; Fatimîler de Kuzey Afrika'da kurulmamış mıydı?"},
                {"role": "assistant", "content": "Fatimîler gerçekten Kuzey Afrika'da ortaya çıkıp Mısır'a uzandı ama tarihleri X. yüzyıla (909 sonrası) denk gelir; o tarihte Avrupa'daki Endülüs varlığı zaten iki yüzyıldır sürüyordu. Sorunun sorduğu ilk fetih ise VII. yüzyıl sonu ile VIII. yüzyıl başında gerçekleşti. Bu dönemde Kuzey Afrika'nın fethini tamamlayan devlet ikisinden hangisiydi?"},
            ],
            "O zaman VII. ve VIII. yüzyılda Şam'dan fetihleri yöneten devlet daha önceydi.",
            "Fatimîler X. yüzyılda ortaya çıkarken Avrupa'ya geçiş henüz VIII. yüzyıl başında tamamlanmıştı; bu iki yüzyılı aşan zaman farkına göre eski tarihli olan hanedan hangisidir?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Mısır zaten Kuzey Afrika'da olduğu için Mısır'da kurulan ilk Türk-İslam devleti Tolunoğullarıdır diye B'yi düşündüm.",
            "Mısır coğrafyası Kuzey Afrika ucunda yer alsa da Tolunoğulları 868'de Abbasilerden ayrılarak kuruldu; oysa İslam orduları Kuzey Afrika'yı tamamlayıp İspanya'ya geçtiğinde yıl henüz 711'di. İki yüz yıla yakın bu zaman farkını dikkate alarak çok daha erken dönemdeki İslam hanedanını şıklarda ara.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A şıkkı Emevilermiş. Kuzey Afrika fethi ile Avrupa'ya geçiş arasındaki adımı kısa özetler misin?"},
                {"role": "assistant", "content": "661-750 yılları arasında hüküm süren Emeviler döneminde Kayravan kenti kurularak Kuzey Afrika'nın fethi kalıcı hâle getirildi ve Berberiler arasında İslamiyet yayıldı. Hemen ardından 711'de Cebelitarık geçilerek İspanya'ya, yani Avrupa kıtasına ulaşıldı."},
            ],
            "Diğer devletler çok sonraki yüzyıllarda kurulduğu için hepsi eleniyormuş.",
            "Kuzey Afrika'nın fethini tamamlayıp 711'de İspanya üzerinden Avrupa kıtasına geçen devlet, Abbasiler ve sonraki Türk-İslam devletlerinden önce VII-VIII. yüzyıllarda hüküm süren A şıkkındaki Emevilerdir.",
        ),
    ],
    "licensed-0bf327a3b6d11e971a89": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "I. Selim kimdi ve tahta çıktığı 1512'de doğuda nasıl bir dinî tehdit vardı?",
            "I. Selim (Yavuz Sultan Selim), 1512'de tahta çıktı. Onun döneminde ve hemen öncesinde İran merkezli bir devlet, Anadolu'daki Türkmenler arasında Şiilik propagandası yapıp 1511 Şahkulu İsyanı gibi iç ayaklanmaları destekleyerek Osmanlı için büyük tehdit oluşturuyordu; Yavuz da 1514 Çaldıran Savaşı'nı bu devlete karşı yaptı. Seçenekler arasında İran merkezli bu devlet hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Memlûklerle de Mercidabık ve Ridaniye savaşları yapıldı, Yavuz dönemindeki tehdit Memlûkler olamaz mı?"},
                {"role": "assistant", "content": "Memlûklerle Yavuz döneminde büyük savaşlar yapıldığı doğru, o yüzden bu ikisi çok karışır. Ancak sorudaki 'dinî ve siyasi baskı' ifadesine ve propaganda unsuruna dikkat et: Anadolu'da Şiilik propagandası yaparak Türkmenleri isyana teşvik eden devlet Sünni olan Memlûkler miydi, yoksa İran'da Şah İsmail'in yönettiği devlet miydi?"},
            ],
            "Şiilik propagandası İran'dan, Şah İsmail tarafından geliyordu.",
            "Memlûkler Sünni bir devlet olduğu hâlde İran'daki Şah İsmail yönetimi Şiilik propagandasıyla Anadolu Türkmenlerini etkileyip Osmanlı üzerinde dinî-siyasi baskı kuruyordu; bu ayrım hangi devleti işaret ediyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Karamanoğulları ve Dulkadiroğulları Anadolu beylikleriydi, dinî propaganda yapan büyük bir devlet değillerdi; C ve D'yi eledim."},
                {"role": "assistant", "content": "Anadolu beyliklerini ayırman yerinde. Kalan devletler arasında Akkoyunlular Çaldıran'dan çok önce Otlukbeli'nde Fatih'e yenilip ardından yıkılmıştı. Yavuz tahta çıktığında İran'da Akkoyunluların yerini almış olan devlet hangisiydi?"},
            ],
            "Akkoyunluların yıkılmasının ardından İran'da Şah İsmail yeni devleti kurmuştu.",
            "İran sahasındaki bu el değiştirmeyi kurman soruyu çözüyor; Şah İsmail'in başa geçip Osmanlı'nın doğu sınırında hem siyasi hem dinî baskı kurduğu devlet böylece belirginleşiyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Akkoyunlular ile Safeviler arasında kaldım. İkisi de Doğu Anadolu ve İran tarafında değil miydi?"},
                {"role": "assistant", "content": "Coğrafyaları üst üste bindiği için ikisini karıştırmak çok normal. Kronolojiye bak: Akkoyunlu Devleti Uzun Hasan'dan sonra zayıflayıp XV. yüzyıl sonunda dağıldı ve onun toprakları üzerinde 1501'de Şah İsmail'in liderliğinde yeni bir devlet kuruldu. I. Selim 1512'de tahta çıktığında karşısında hangisi vardı?"},
            ],
            "1512'de artık Akkoyunlular yıkılmış, yerine Şah İsmail'in devleti kurulmuştu.",
            "Akkoyunlular XV. yüzyıl sonunda tarih sahnesinden çekilmiş, yerine kurulan yeni İran devleti I. Selim döneminde doğu sınırında tehdit oluşturmuştur; bu iki adaydan 1512'de ayakta olan hangisidir?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Dulkadiroğulları Doğu Anadolu ile Suriye arasındaydı ve Yavuz onlarla Turnadağ Savaşı'nı yaptı diye D şıkkını seçtim.",
            "Turnadağ Savaşıyla Dulkadiroğulları'na son verildiği doğru, ama küçük bir Türkmen beyliği olan Dulkadiroğulları'nın Osmanlı üzerinde mezhep propagandasına dayalı dinî ve büyük siyasi baskı kuracak gücü yoktu. Soru İran merkezli olup Anadolu'da Şiilik propagandasıyla isyanları kışkırtan büyük rakibi soruyor; şıklara tekrar bak.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E şıkkı Safevilermiş. Şahkulu İsyanı ve Çaldıran bağlantısını kısaca özetler misin?"},
                {"role": "assistant", "content": "Akkoyunluların yıkılmasının ardından İran'da kurulan Safevi Devleti, Şiilik propagandasıyla Osmanlı sınırlarındaki Türkmenleri etkilemeye çalıştı ve 1511'de Şahkulu İsyanı'na zemin hazırladı. 1512'de tahta çıkan Yavuz Sultan Selim de bu tehdit sürmesi üzerine 1514'te Çaldıran Seferi'ni düzenleyerek Safevileri ağır bir yenilgiye uğrattı."},
            ],
            "Memlûklerle seferler de daha sonra, 1516-1517'de yapılmıştı.",
            "Yavuz Sultan Selim 1512'de tahta çıktığında Anadolu'da Şiilik propagandasıyla isyanları destekleyerek Osmanlı sınırında doğrudan dinî ve siyasi baskı oluşturan İran merkezli rakip devlet E şıkkındaki Safevilerdir.",
        ),
    ],
    "licensed-7072d40aec06e551fc37": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Türkiye'nin II. Dünya Savaşı'na fiilen girmeyip resmî olarak girmesi ne demek, bu olay nasıl oldu?",
            "Türkiye II. Dünya Savaşı boyunca ordusunu fiilen savaşa sokmadı; ancak 23 Şubat 1945'te savaş artık sona yaklaşırken yeni kurulacak dünya düzeninin masasında yer almak ve kurucu üye sayılmak için Almanya ve Japonya'ya kâğıt üzerinde savaş ilan etti. Seçenekler arasında San Francisco Konferansı'yla kurulan o evrensel örgüt hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Batı dünyasına katılmak için olduğuna göre NATO değil miydi? 1945'te NATO'ya girmek için ilan etmiş olamaz mıyız?"},
                {"role": "assistant", "content": "Türkiye'nin Batı örgütlerine katılma isteği kafanı karıştırmış olabilir, ama tarihlere bakalım: NATO 1949'da kuruldu ve Türkiye 1952'de Kore Savaşı sonrası üye oldu. Şubat 1945'teki savaş ilanı ise Müttefiklerin Yalta'da koyduğu bir şartla doğrudan hangi evrensel teşkilatın San Francisco'daki kuruluş konferansına katılabilmek içindi?"},
            ],
            "1945 yılında San Francisco'da kurulan örgüt NATO değildi o zaman.",
            "1945 ile 1949-1952 tarihlerini ayırdığında NATO kapsam dışında kalıyor; Şubat 1945'te Milletler Cemiyeti'nin yerini almak üzere kurulan ve asli üyelik şartı koyan o dünya örgütü hangisidir?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Avrupa Birliği ve Bağdat Paktı çok sonraydı, Balkan Paktı da 1934'teydi; A, B ve D'yi eledim."},
                {"role": "assistant", "content": "Üç bölgesel ve geç tarihli örgütü isabetli elemişsin. Kalan iki örgüt arasında biri Soğuk Savaş'ın 1949'daki askerî savunma ittifakı, diğeri ise 1945'te San Francisco Konferansı'nda kurulan ve 1 Mart 1945'e kadar Mihver devletlere savaş açanların kurucu üye kabul edildiği küresel örgüt. Hangisi 1945'e ait?"},
            ],
            "1945'te kurulan küresel örgüt San Francisco Konferansı'nda doğmuştu.",
            "1945'te San Francisco Konferansı'yla kurulan küresel teşkilatı yakaladın; bu konferansa katılabilmek için 1 Mart 1945 öncesinde Mihver devletlere savaş ilanı şartı konulduğuna göre savaş sonrasının genel barış örgütü hangisidir?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "C şıkkı NATO ile E şıkkı arasında kaldım. İkisi de II. Dünya Savaşı sonrasında kurulmadı mı?"},
                {"role": "assistant", "content": "İkisi de savaş sonrası dönemden olduğu için yakın duruyor. Aradaki kritik fark şu: biri 1945'te henüz savaş bitmeden San Francisco'da temelleri atılan ve kurucu üyeliği 'Mihver devletlere savaş ilan etmiş olma' şartına bağlayan örgüt; diğeri ise 1949'da Soğuk Savaş bloklaşmasıyla kurulan savunma paktı. Şubat 1945'teki resmî savaş ilanını gerektiren hangisi?"},
            ],
            "Savaş bitmeden hemen önce şart koşulan örgüt 1945'te kurulandı.",
            "1945 tarihli kuruluş şartıyla 1949'da kurulan askerî ittifakı tarih sırasıyla birbirinden ayırman düğümü çözüyor. Türkiye'nin yalnızca kâğıt üzerinde savaş açarak kurucu üye olmayı hedeflediği o küresel yapı hangisiydi?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Balkan Paktı komşu ülkelerle savaş tehlikesine karşı kurulduğu için II. Dünya Savaşı'nda da bunun için girmişizdir diye A'yı düşündüm.",
            "Balkan Antantı 1934'te, savaş başlamadan önce imzalanmış bölgesel bir güvenlik paktıydı; Türkiye'nin 23 Şubat 1945'te Almanya ve Japonya'ya savaş ilan etmesinin nedeni ise savaş sonrası küresel barış düzenini kuracak yeni evrensel teşkilatın San Francisco'daki kurucu üyeliğini kaçırmamaktı. Bu bilgilere göre Türkiye'nin katılmak istediği o küresel örgüt hangisidir?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E şıkkı Birleşmiş Milletlermiş. Yalta şartı ve tarihini kısa özetleyebilir misin?"},
                {"role": "assistant", "content": "Müttefikler, Birleşmiş Milletler Teşkilatının kurulacağı San Francisco Konferansı'na yalnızca Mihver Devletler'e savaş ilan etmiş ülkelerin asli kurucu üye olarak çağrılmasını kararlaştırmıştı. Türkiye de konferans dışında kalmamak için 23 Şubat 1945'te Almanya ve Japonya'ya savaş ilan etti fakat fiilen çatışmaya girmedi."},
            ],
            "Yani sadece diplomasi masasında kurucu üye olmak için kâğıt üstünde savaş ilanı yapılmış.",
            "Türkiye 23 Şubat 1945'te San Francisco Konferansı'na katılıp kurucu üye olabilmek için Mihver devletlere resmî savaş ilan ettiğinden doğru yanıt E şıkkındaki Birleşmiş Milletlerdir; diğerleri farklı yılların paktlarıdır.",
        ),
    ],
}
