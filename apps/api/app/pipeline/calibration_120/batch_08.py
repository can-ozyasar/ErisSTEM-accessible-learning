"""Hand-crafted 6-turn calibration scenarios for Batch 8 (questions B8.1..B8.12)."""
from __future__ import annotations

from typing import Any

from . import sc

BATCH_08: dict[str, list[dict[str, Any]]] = {
    "authoring-182": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Mondros Ateşkes Antlaşması'nın görüşme yeri, yılı, başkanları ve madde sayısı hakkında hangisi kesin doğrudur?",
            "Mondros Ateşkes Antlaşması 30 Ekim 1918'de Limni Adası'ndaki Mondros Limanı'nda Osmanlı Bahriye Nazırı Rauf Orbay başkanlığındaki heyet ile İngiliz Akdeniz Filosu Komutanı Amiral Calthorpe arasında imzalanmış ve toplam 25 maddeden oluşmuştur. Seçenekler arasında yer, tarih ve kişi bilgilerini çarpıtmayan tek doğru yargı hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Millî Mücadele 1919'da başladığı için Mondros da 30 Ekim 1919'da imzalanmıştır diye D şıkkını seçtim."},
                {"role": "assistant", "content": "1919 yılı 19 Mayıs'la zihinde çok yer ettiği için Ekim ayıyla kolayca karışabiliyor; ancak Mondros I. Dünya Savaşı'nı bitiren ateşkestir ve 19 Mayıs 1919'daki Samsun çıkışından önce, 1918 yılının 30 Ekim günü imzalanmıştır. Yıl bilgisindeki bir yıllık kaymayı düzeltip doğru seçeneği tekrar ara."},
            ],
            "Doğru, Atatürk Samsun'a çıktığında Mondros zaten imzalanıp işgaller başlamıştı; yani 1918 olmalıymış.",
            "Samsun'a çıkışın ateşkesten ve başlayan işgallerden sonra geldiğini hatırlayınca 1919 kayması ortadan kalkıyor. Bu zaman sırasıyla uyumlu kalıp antlaşmanın kaç maddeden oluştuğunu belirten ifadeye bak.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "İstanbul'da değil Limni Adası'nda imzalandı (A yanlış), heyet başkanı Rauf Orbay'dı (C yanlış), karşıda da Amiral Calthorpe vardı (E yanlış)."},
                {"role": "assistant", "content": "Yer bilgisini ve iki heyet başkanını eksiksiz doğrulayarak üç seçeneği elemişsin. Kalan iki seçenekten biri tarihi 1919'a kaydırarak I. Dünya Savaşı bitiş yılını bozuyor; öbürü ise belgenin kaç maddeden oluştuğunu söylüyor. Hangisi tarihî veriye uygundur?"},
            ],
            "1919 yılı yanlış olduğuna göre kalan tek doğru madde sayısını söyleyen ikinci seçenek oluyor.",
            "Yer, heyet başkanları ve 1918 yılına aykırı ifadeler elendiğinde geriye yalnızca antlaşmanın kaç maddeden oluştuğunu doğru aktaran yargı kalıyor; yirmi beş maddelik metni belirten cümleye odaklanabilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Mondros deyince hep 7. ve 24. maddeleri bildiğim için antlaşma toplam 24 maddeden oluşur sanıp 25 maddede tereddüt ettim."},
                {"role": "assistant", "content": "En meşhur ağır şartların 7. ve 24. maddeler olması nedeniyle toplamı 24 sanmak çok yaygın bir yanılgıdır; ancak metnin son maddesi 25. maddedir ve toplam 25 maddeden oluşur. Tarihin ise 1919 değil 1918 olduğunu hatırlarsak seçeneklerden hangisi doğru kalır?"},
            ],
            "24. madde Ermeni vilayetleriyle ilgili meşhur maddeymiş, toplam 25 maddeden oluşuyormuş!",
            "Tarih derslerinde sıkça anılan 7. ve 24. maddeler belgenin tamamını değil en kritik hükümlerini oluşturur; son hükmün 25. madde olduğunu hatırlayınca toplam sayıyı veren yargı netleşiyor.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Başkent İstanbul olduğu için İtilaf amiraliyle Osmanlı heyeti İstanbul'da masaya oturmuştur sanıp A'yı seçtim."},
                {"role": "assistant", "content": "Ateşkes antlaşmasının adı doğrudan imzalandığı yerden gelir: Ege Denizi'ndeki Limni Adası'nın Mondros Limanı'nda, İngiliz zırhlısında imzalanmıştır; Mudanya Ateşkesi'nde olduğu gibi adını mekânından alır. Yer bilgisini düzelttiğinde diğer seçeneklerden hangisi kesin doğrudur?"},
            ],
            "Adını Limni Adası'ndaki Mondros Limanı'ndan alıyorsa İstanbul'da olamazmış.",
            "Ateşkes belgeleri çoğu kez imzalandıkları yerin adını taşır; Mondros adı da Limni Adası'ndaki limana bağlı olduğu için İstanbul iddiası dışarıda kalıyor ve metnin içeriğine dair doğru bilgi öne çıkıyor.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B imiş. Demek Rauf Orbay ve Amiral Calthorpe 30 Ekim 1918'de Limni Adası Mondros Limanı'nda 25 maddeyi imzalamışlar."},
                {"role": "assistant", "content": "Mondros Ateşkes Antlaşması, Osmanlı Bahriye Nazırı Rauf Orbay başkanlığındaki heyet ile İngiliz Amiral Calthorpe arasında 30 Ekim 1918'de Limni Adası'nın Mondros Limanı'nda imzalanmış ve 25 maddeden oluşmuştur. Yer, yıl veya kişileri tersine çeviren diğer dört seçenek yanlış olduğundan doğru cevap B şıkkıdır."},
            ],
            "Tarih, yer, kişi ve sayı bilgilerini bir cümlede özetleyince tam oturuyor.",
            "Mondros Ateşkes Antlaşması 30 Ekim 1918'de Limni Adası'ndaki Mondros Limanı'nda Rauf Orbay ve Amiral Calthorpe heyetlerince imzalanıp 25 maddeden oluştuğundan, yer, tarih veya kişileri değiştiren diğer şıklar elenir ve doğru cevap B şıkkı olur.",
        ),
    ],
    "authoring-183": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "15 Mayıs 1919'da Yunan askerleri İzmir'e çıkınca kışlada ve sokaklarda neler yaşandı?",
            "İzmir'in işgali sırasında gazeteci Hasan Tahsin işgalcilere ilk direnişi gösterip şehit edildi; Albay Süleyman Fethi Bey şehit düştü, Türk kışlası ateşe verilip esir alınan Türk askerlerine Yunan başbakanı lehine zorla tezahürat yaptırıldı ve işgal kısa sürede Manisa ile Aydın'a yayıldı. Seçenekler arasında işgal günü yaşanan bu olaylarla örtüşen ifade hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Sadece İzmir işgal bölgesi verildiği için Yunan ordusu yalnızca İzmir'de kalıp içeri girmedi deyip C'yi düşündüm."},
                {"role": "assistant", "content": "Paris Barış Konferansı'nda sözde yalnızca İzmir ve çevresi denmesine rağmen Yunan ordusu fiilen bununla yetinmedi; İzmir'in hemen ardından Manisa, Aydın, Ayvalık ve Nazilli hattına doğru Batı Anadolu içlerine yayıldı. İzmir'in içinde Türk kışlasında esir alınan askerlere karşı yaşanan baskı olayı hangi seçenekte anlatılıyor?"},
            ],
            "Manisa ve Aydın'a doğru yayılmışlar gerçekten; o yüzden 'yalnızca İzmir' ve 'işgal edilmemiştir' ifadeleri yanlışmış.",
            "Yunan birliklerinin yalnızca İzmir'de kalmayıp Manisa ve Aydın'a da yayıldığını görünce iki yanlışı birden eledin; işgal sırasında Türk kışlası ateşe tutulduktan sonra askerlere yapılan o baskı hangisinde yer alıyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Hasan Tahsin ve Albay Süleyman Fethi Bey şehit olduğu için A ile D tam tersi, Manisa-Aydın da işgal edildiği için C ile E elenir."},
                {"role": "assistant", "content": "İzmir işgalinin iki büyük şehidini ve ardından iç bölgelere yayılan işgali bilerek dört seçeneği tertemiz elemişsin. Kışladaki ateşe tutmanın ardından esir düşen Türk askerlerine tam olarak ne dayatılmıştı?"},
            ],
            "'Yaşasın Venizelos!' diye bağırtmaya zorlanmışlar; bu zorbalık ikinci şıkta yazıyor.",
            "İşgalin iç kesimlere yayılması ve direnen isimlerin şehit edilmesi diğer iddiaları geçersiz kılıyor. Kışlada esir alınan askerlere yöneltilen bu baskıyı dile getiren yargı üzerinde durabilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "D seçeneğindeki Albay Süleyman Fethi Bey'in rolüyle B seçeneği arasında kaldım; o da kışlada şehit olmuştu değil mi?"},
                {"role": "assistant", "content": "On yedinci Kolordu Komutan Vekili Albay Süleyman Fethi Bey işgale aracılık etmedi; aksine Yunan subayların zorla 'Zito Venizelos / Yaşasın Venizelos' diye bağırtma baskısını reddedip boyun eğmediği için süngülenerek şehit edildi. Dolayısıyla aracılık iddiası gerçeğin tam tersidir; Türk kışlası ateşe tutulduktan sonra askerlere dayatılan o zorlama hangi seçenekte veriliyor?"},
            ],
            "Albay Süleyman Fethi Bey tam aksine bu slogana direndiği için şehit edilmiş! Askerlere ise bu slogan dayatılmış.",
            "Albay Süleyman Fethi Bey'in işgale aracılık etmek bir yana direndiği için şehit edildiğini hatırlamanla o çeldirici de düştü; işgal günü askerlere yönelik yaşanan somut olay sence hangisi?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Gazeteci Hasan Tahsin İzmir'de ilk kurşunu attı ama belki burada basında işgale destek veren biri gibi gösterildi deyip A'yı seçtim."},
                {"role": "assistant", "content": "Hasan Tahsin (Osman Nevres) Hukuk-ı Beşer gazetesi yazarıydı ve işgalcilerin üzerine ilk kurşunu sıkarak Millî Mücadele direnişini başlatıp orada şehit düştü; yani işgali desteklemek şurada dursun silahla ilk karşı koyan kahramandı. İşgal gününün bu gerçeğine göre diğer seçeneklere bakıp kışladaki askerlere uygulanan o baskıyı ayırt edebilir misin?"},
            ],
            "İlk kurşunu sıkan gazeteciye elbette destekledi denemezmiş, dikkatsizce okumuşum.",
            "İşgalcilere ilk tepkiyi verip şehit düşen Hasan Tahsin'in işgali desteklemiş olamayacağı açık; kışladaki Türk askerlerine yöneltilen o zorlamayı ifade eden seçenek hangisi oluyor?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B çıktı. Hasan Tahsin ve Süleyman Fethi Bey şehit edilirken kışladaki Türk askerlerine bu slogan dayatılmış."},
                {"role": "assistant", "content": "15 Mayıs 1919'da İzmir'in işgali sırasında gazeteci Hasan Tahsin ile 17. Kolordu Komutanı Albay Süleyman Fethi Bey şehit edildi, Türk kışlası ateşe tutularak Türk askerleri Venizelos lehine slogan atmaya zorlandı ve Yunan ordusu ardından Manisa ile Aydın'ı da işgal etti. Bu nedenle doğru cevap B şıkkıdır."},
            ],
            "Süleyman Fethi Bey'in direnişiyle olayın bütünlüğü çok acı ama net biçimde görülüyor.",
            "İzmir'in işgalinde Hasan Tahsin ile Albay Süleyman Fethi Bey şehit edilmiş, Yunan ordusu Manisa ile Aydın'ı da işgal etmiş ve Türk kışlası ateşe tutulup Türk askerleri Venizelos lehine slogan atmaya zorlandığı için doğru cevap B şıkkıdır.",
        ),
    ],
    "authoring-184": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "23 Nisan 1920'de Ankara'da açılan Büyük Millet Meclisi nasıl bir oluşumla ve törenle toplandı?",
            "Son Osmanlı Mebusan Meclisi dağıtılınca Mustafa Kemal'in çağrısıyla hem yeni seçimlerle belirlenen vekiller hem de İstanbul'dan kaçıp gelebilen Mebusan Meclisi üyeleri Ankara'ya ulaştı ve Büyük Millet Meclisi 23 Nisan 1920 Cuma günü cuma namazının ardından Hacı Bayram'da yapılan dualı törenle açıldı. Seçenekler arasında bu açılış süreciyle birebir örtüşen bilgi sence hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "İstanbul'dan gelen mebuslarla açıldığına göre yalnızca son Mebusan Meclisi üyelerinden oluşmuştur sanıp B'yi işaretledim."},
                {"role": "assistant", "content": "İstanbul'dan gelebilen eski mebusların meclise doğrudan katıldığı doğrudur; ancak sayıca asıl büyük kısım Heyet-i Temsiliye'nin talimatıyla Anadolu'nun dört bir yanında yeniden yapılan seçimlerle seçilmiş yeni vekillerden oluşuyordu. 'Yalnızca' daraltmasını eleyip meclisin açılış günü ve tarihine odaklan."},
            ],
            "Anadolu'da yeni seçimler de yapılıp vekiller gelmiş, yani 'yalnızca' Mebusan üyelerinden oluşmamış.",
            "Meclisin yalnız eski Mebusan üyelerinden değil yeni seçimlerle gelen vekillerden de oluştuğunu gördün; Büyük Millet Meclisinin açılış gününü doğrudan ve hatasız veren bilgi hangisi oluyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Dualı tören yapıldığı (E yanlış), seçimler düzenlendiği (D yanlış) ve cuma namazından sonra açıldığı (C yanlış) biliniyor."},
                {"role": "assistant", "content": "Töreni, seçimleri ve cuma namazı sırasını doğru koyarak üç çeldiriciyi tamamen eledin. Kalan iki seçenek arasında meclisin karma üyeliğiyle tarih bilgisini kıyasladığında hangisi tarihsel gerçektir?"},
            ],
            "Üyelikte yalnız Mebusan üyeleri yoktu; 23 Nisan 1920 açılış tarihi ise kesin doğru bilgi.",
            "Meclisin hem yeni seçilen vekillerden hem de İstanbul'dan gelebilen mebuslardan oluşması daraltıcı ifadeyi eliyor; açılışın hangi tarihte gerçekleştiğini doğrudan veren yargıya yönelebilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A ile C arasında kaldım; cuma namazından önce mi sonra mıydı tereddüt ettim ama açılış tarihi çok net."},
                {"role": "assistant", "content": "23 Nisan 1920 tarihi Türkiye Cumhuriyeti tarihinin en temel dönüm noktalarından biridir; saat sırası olarak ise milletvekilleri önce Hacı Bayram Camii'nde cuma namazını kılıp kurbanlar eşliğinde dualarla Meclis binasına yürüyerek öğleden sonra açılışı yapmıştır. Buna göre 'önceden' diyen şık yanlış, tarih veren şık kesin doğrudur."},
            ],
            "Önce cuma namazı kılınmış, sonra meclise yürünüp açılış yapılmış demek; tarih ise kesin 23 Nisan 1920.",
            "Hacı Bayram Camii'nde kılınan cuma namazının ardından Meclis binasına yürünmesi olayların sırasını netleştiriyor; \"önceden\" diyen ifadeyi bırakıp açılış tarihini doğrudan veren cümleyi tercih edebilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Olağanüstü savaş dönemi olduğu için vakit kaybetmeden seçimsiz doğrudan atamayla oluşturulmuştur diye D'yi seçtim."},
                {"role": "assistant", "content": "Mustafa Kemal ve Heyet-i Temsiliye tam aksine yeni meclisin milletin meşru iradesine dayanmasına büyük özen gösterdi ve 19 Mart 1920 genelgesiyle Anadolu'daki illerde milletvekili seçimleri yapılmasını istedi; böylece hem seçilmiş yeni vekiller hem Mebusan'dan gelenler birleşti. Seçimsiz oluşum iddiası bu çağrıyla çeliştiğine göre, Meclisin açılışına dair tartışmasız tarihî gerçek hangi seçenekte yer alıyor?"},
            ],
            "Meşruiyet için illerde özellikle seçim yapılmış meğer; o yüzden seçimsiz değilmiş.",
            "Savaşın olağanüstü koşullarında bile halk iradesine dayanan bir meşruiyet arandığını fark etmen önemliydi. Seçimsiz oluşum iddiasını bir kenara bırakarak Meclisin gerçek açılış gününü veren bilgiye yönelebilirsin.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A çıktı. Hem yeni seçilen vekiller hem de son Mebusan Meclisi'nden kaçıp gelenler aynı mecliste birleşmiş."},
                {"role": "assistant", "content": "Yapılan seçimlerle belirlenen yeni vekillerin ve son Osmanlı Mebusan Meclisi'nden Ankara'ya ulaşabilen mebusların katılımıyla Büyük Millet Meclisi 23 Nisan 1920 Cuma günü cuma namazından sonra dualarla ve törenle açıldı. Diğer dört seçenek süreç ve tarih bilgilerini çarpıttığı için doğru cevap A şıkkıdır."},
            ],
            "23 Nisan tarihi bütün bu çeldiriciler arasında en net sabitiymiş zaten.",
            "Büyük Millet Meclisi yapılan seçimlerle belirlenen vekillerin ve son Mebusan Meclisinden gelen mebusların katılımıyla cuma namazından sonra dualı törenle 23 Nisan 1920'de açıldığı için diğer dört yargı yanlıştır ve doğru cevap A şıkkıdır.",
        ),
    ],
    "authoring-185": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Sevr Antlaşması imzalanırken Saltanat Şûrası, Mebusan Meclisi ve tarih hakkında neler yaşanmıştı?",
            "1920 yazında Yunan ordusu Bursa ve Edirne'yi işgal edip İstanbul'u tehdit edince Osmanlı Mebusan Meclisi kapalı olduğu için eski nazır ve komutanlardan Saltanat Şûrası toplandı; yalnız Topçu Feriki Rıza Paşa şartları çok ağır bulup karşı oy vermesine rağmen diğerleri onayladı ve antlaşma 10 Ağustos 1920'de Paris'te imzalandı. Bu imzalanma sürecine dair tarihî olgularla çelişmeyen tek ifade sence hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Meclis onayına sunulması gerektiği için Mebusan Meclisi antlaşmayı imzalamıştır deyip C'yi düşündüm."},
                {"role": "assistant", "content": "Kanun-ı Esasi'ye göre antlaşmaları Mebusan Meclisi onaylamalıydı ve zaten Mustafa Kemal ile TBMM'nin Sevr'i hukuken 'ölü doğmuş ve geçersiz' saymasının sebebi de Mebusan Meclisi'nin kapalı olmasıydı! Meclis kapalı olunca padişah yerine hangi olağanüstü kurulu topladı?"},
            ],
            "Mebusan Meclisi 1920 Mart'ında kapatıldığı için onaylayamazdı; bu yüzden Saltanat Şûrası toplanmıştı ve o yüzden Sevr hukuken geçersizdi!",
            "Mebusan Meclisi kapalı olduğu için onay sürecinde yer almadığını ve kararın Saltanat Şûrası'ndan çıktığını netleştirdin; bu antlaşmanın ne zaman imzalandığını kesin olarak bildiren seçenek hangisidir?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Rıza Paşa karşı çıktıysa oybirliği yok (A yanlış), ağır bulduğu için hafif bulması da yanlış (B), Mebusan da kapalıydı (C), Bursa-Edirne ise zaten işgal edilmişti (D)."},
                {"role": "assistant", "content": "Sürecin dört ayrıntısını tarihî olgularla karşılaştırıp tutarsız ifadeleri başarıyla eledin. Bu eleme sonrasında elinde yalnızca Paris yakınlarındaki Sevr kasabasında antlaşmanın hangi gün imzalandığı sorusu kalmıyor mu?"},
            ],
            "Dört şık tek tek tarihî olgunun tersini söylüyorsa kalan son şık imzalanma tarihidir.",
            "Sürece katılan isimleri, kapalı olan meclisi ve işgal edilen şehirleri tek tek kontrol edip tutarlı sonuca ulaştın. Artık 1920 yazındaki o imza gününü veren bilgiyle kararını verebilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneğindeki oybirliği ile E seçeneğindeki tarih arasında kaldım; sadece tek bir kişi karşı çıktıysa oybirliği değil oyçokluğu mu denir?"},
                {"role": "assistant", "content": "Türkçede 'oybirliği', istisnasız bütün katılanların aynı oyu vermesi demektir; tek bir kişi bile ret veya çekimser oy verirse o artık oybirliği değil oyçokluğu olur. Topçu Feriki Rıza Paşa maddeleri çok ağır bularak ret oyu verdiği ve ayağa kalkmadığı için A yanlış olur. Buna göre hangisi kesin doğrudur?"},
            ],
            "Tek kişi bile karşı çıktıysa oybirliği olmazmış; Rıza Paşa çekimser/karşı kaldığı için imza tarihini veren son şık doğruymuş.",
            "Topçu Feriki Rıza Paşa'nın antlaşma şartlarını ağır bulup karşı çıkmasıyla oybirliği iddiasının düştüğünü gördün; Sevr Antlaşması'nın Paris'te imzalandığı günü doğru veren yargı hangisi oluyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Rıza Paşa'nın adını iyi bildiğim için demek antlaşmayı savunup maddeleri hafif bulmuştur sandım ve B'yi seçtim."},
                {"role": "assistant", "content": "Topçu Feriki Rıza Paşa tarihte olumlu anlamda anılır çünkü diğer üyelerin aksine Sevr şartlarının Osmanlı'yı yok eden ağırlığına cesaretle itiraz edip onaylamaya karşı çıkmıştır; yani maddeleri hafif bulması mümkün değildir. Onun bu itirazına rağmen Paris'te imzalanan antlaşmaya ilişkin tarihî gerçekle uyuşan bilgi hangisi oluyor?"},
            ],
            "Rıza Paşa maddeleri hafif bulmamış, tam tersine çok ağır bulduğu için karşı oy vermiş.",
            "Topçu Feriki Rıza Paşa'nın antlaşma şartlarına neden itiraz ettiğini hatırladığında o yanıltıcı ifade kendiliğinden düşüyor. Şimdi antlaşmanın imzalandığı günü aktaran seçeneği değerlendirebilirsin.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıktı, 10 Ağustos 1920. Rıza Paşa'nın itirazı da burada unutulmaz bir detaymış."},
                {"role": "assistant", "content": "1920 yazında Bursa ve Edirne'nin işgalinin ardından Mebusan Meclisi kapalı olduğundan Saltanat Şûrası toplandı ve Topçu Feriki Rıza Paşa maddeleri çok ağır bulup karşı çıkmasına rağmen antlaşma oyçokluğuyla benimsenerek 10 Ağustos 1920'de Paris'te imzalandı. Diğer dört şık tarihî olgularla çeliştiği için doğru cevap E şıkkıdır."},
            ],
            "10 Ağustos 1920 tarihini ve Rıza Paşa'nın duruşunu birlikte hatırlayacağım.",
            "Bursa ve Edirne'nin işgali sonrası Mebusan Meclisi kapalıyken toplanan Saltanat Şûrası'nda Topçu Feriki Rıza Paşa maddeleri çok ağır bulup karşı çıksa da Sevr Antlaşması 10 Ağustos 1920'de imzalandığı için doğru cevap E şıkkıdır.",
        ),
    ],
    "authoring-186": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Kazım Karabekir'in Ermenilere karşı kazandığı başarının hemen ertesinde hangi belge imzalanmıştı?",
            "29 Eylül 1920'de Sarıkamış'ı, 30 Ekim'de Kars'ı kurtarıp Gümrü kapılarına dayanan Kazım Karabekir Paşa komutasındaki Türk ordusu karşısında Ermenistan barış istemek zorunda kaldı ve 3 Aralık 1920'de TBMM'nin ilk askerî ve siyasi başarısını resmîleştiren antlaşma imzalandı. Seçenekler arasında bu askerî zaferin ardından imzalanan o antlaşma sence hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Kurtuluş Savaşı sonunda büyük barışı sağlayan antlaşma olduğu için Lozan'a gittim."},
                {"role": "assistant", "content": "Lozan bütün Kurtuluş Savaşı'nın nihai barış antlaşmasıdır ve 1923'tedir; ancak soru özellikle Doğu Cephesi'nde Kazım Karabekir'in 1920 sonbaharında Ermenilere karşı aldığı galibiyetlerin 'doğrudan sonucu' olarak imzalanan belgeyi soruyor. 3 Aralık 1920 tarihli o ilk zafer antlaşması hangisiydi?"},
            ],
            "Lozan 1923 genel barışıydı; 1920'de Doğu Cephesi'nin hemen arkasında başka bir antlaşma vardı.",
            "Millî Mücadele'nin genel barışı ile Doğu Cephesi'ndeki ilk zafer antlaşmasını birbirinden ayırdın; Kazım Karabekir'in Ermeni kuvvetlerini yenmesinin hemen ardından 3 Aralık 1920'de imzalanan belge hangisi oluyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Mondros 1918 ateşkesti, Mudanya Batı Cephesi ateşkesti, Lozan 1923 barışıydı, Ankara da Fransa'ylaydı diye A, B, C, D'yi eledim."},
                {"role": "assistant", "content": "Dört diplomatik metni kendi cephesi ve dönemiyle eşleştirip ayıklaman çok tutarlı oldu. Sarıkamış ve Kars'ın kurtarılışının ardından 3 Aralık 1920'de Ermenilerle imzalanan o antlaşma hangisi olarak kalıyor?"},
            ],
            "Diğer dördünü cephesine göre eleyince geriye yalnızca Ermenilerle yapılan 1920 antlaşması kalıyor.",
            "Mondros, Mudanya, Lozan ve Ankara antlaşmalarını kendi dönem ve cephelerine yerleştirince, Doğu Cephesi'nde Sarıkamış ve Kars zaferlerinin ardından Ermenilerle 3 Aralık 1920'de imzalanan bu antlaşma zaten açıkça öne çıkıyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Ankara Antlaşması ile E seçeneği arasında kaldım; Ankara Antlaşması da 1921'de imzalanıp cephelerden birini kapatmamış mıydı?"},
                {"role": "assistant", "content": "Ankara Antlaşması 20 Ekim 1921'de Sakarya Zaferi'nin ardından Güney Cephesi'nde Fransa ile imzalandı; yani Doğu Cephesi'nde Ermenilere karşı yapılan savaşın sonucu değildi. Kazım Karabekir'in 1920'de Kars'ı alıp Gümrü önlerine ilerlemesinin hemen ardından imzalanan antlaşma hangisiydi?"},
            ],
            "Ankara Antlaşması Fransa'yla Güney Cephesi içindi, Ermenistan savaşı sonrasında Gümrü imzalanmış.",
            "Fransa ile yapılan düzenleme Güney Cephesi'ne ait olduğundan Doğu Cephesi'ndeki zaferin doğrudan sonucu sayılmaz. Kazım Karabekir'in kazandığı başarıların ardından Ermenistan ile imzalanan bu antlaşma ikilemi tamamen çözüyor.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Mudanya Ateşkesi de askerî bir başarının hemen arkasından imzalandığı için belki buradaki sonuç Mudanya'dır dedim."},
                {"role": "assistant", "content": "Mudanya Ateşkes Antlaşması Ekim 1922'de Büyük Taarruz'un ve Batı Anadolu'nun kurtuluşunun ardından İngiltere, Fransa ve İtalya'yla imzalandı; Ermenilerle hiçbir ilgisi yoktur. Oysa 1920 sonbaharında doğuda Kazım Karabekir'in Ermeni kuvvetlerini yenmesinin doğrudan sonucu olan Doğu Cephesi antlaşması sence hangisidir?"},
            ],
            "Mudanya Batı Cephesi ve Büyük Taarruz sonrasındaymış; Doğu Cephesi'nin sonucu başkaymış.",
            "Büyük Taarruz sonrasındaki Mudanya Ateşkesi Batı Cephesi'ni ilgilendirir; Kazım Karabekir komutasındaki ordunun Sarıkamış ve Kars'ı kurtarmasının hemen ardından imzalanan Doğu Cephesi belgesine bakabilirsin.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıktı, Gümrü Antlaşması. Bu aynı zamanda TBMM'nin ilk askerî ve siyasi zaferi olarak anılıyordu değil mi?"},
                {"role": "assistant", "content": "Kazım Karabekir Paşa komutasındaki Türk ordusunun Sarıkamış ile Kars'ı kurtarıp Gümrü'ye yaklaşması üzerine Ermeniler barış istedi ve 3 Aralık 1920'de TBMM'nin ilk askerî-siyasi zaferi olan Gümrü Antlaşması imzalandı. Diğer şıklar farklı cephe ve yıllara ait olduğundan doğru yanıt E şıkkıdır."},
            ],
            "Her cephenin antlaşmasını tarih sırasıyla bilmek yeterliymiş.",
            "Kazım Karabekir Paşa komutasındaki Türk ordusunun Sarıkamış ve Kars'ı kurtarıp Gümrü'ye yaklaşması üzerine Ermeniler barış istediği ve 3 Aralık 1920'de BMM'nin ilk askerî zaferini belgeleyen Gümrü Antlaşması imzalandığı için doğru cevap E şıkkıdır.",
        ),
    ],
    "authoring-195": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "1928'de Ankara'da kurulan Hıfzıssıhha Enstitüsünün aşı ve serum üretim takvimi nasıldı?",
            "1928'de bulaşıcı hastalıklarla savaşmak amacıyla kurulan Hıfzıssıhha Enstitüsü, kuruluşundan bir yıl sonra ülkenin ihtiyacına yetecek kadar serum üretti, 1933'te kuduz aşısına geçti ve 1934'te aşı işlerinin devriyle bütün ülkeye yetecek çiçek aşısı üretti. Yıllar ve ürünlerle uyuşan bu gelişme hangi seçenekte doğru veriliyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Enstitü 1928'de aşı işlerini yürütmek için açıldığına göre aşı işlemleri de 1928'de devredilmiştir diye D'yi seçtim."},
                {"role": "assistant", "content": "Kuruluş yılı olan 1928 ile ülkedeki tüm aşı işlemlerinin enstitüye devredildiği yıl birbirinden farklı: 1928'de enstitü kuruldu, 1929'da serum üretildi, 1933'te kuduz aşısına geçildi ve aşı işlemleri ancak 1934 yılında resmen Hıfzıssıhha Enstitüsüne devredildi. Bu doğru üretim sonuçlarından hangisi şıklarda hatasız verilmiş?"},
            ],
            "1928 kuruluş yılıymış, aşı işlemlerinin devri ve kuduz aşısı 1933-1934 yıllarındaymış.",
            "Enstitünün açılış yılı olan 1928 ile 1933-1934 yıllarındaki yeni üretim adımlarını kronolojik olarak ayırman belirleyici oldu. Bu sırayı koruyarak ülke ihtiyacını karşılayan aşı çalışmasına odaklanabilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Kuduz aşısı 1933'te çıktı diye B yanlış, serum tüm ülkeyeydi diye C yanlış, aşı devri 1934'te olduğu için D yanlış, teknik gelişmeleri de merkezden kendi takip edecekti diye E yanlış."},
                {"role": "assistant", "content": "Takvim ve kapsam bilgisiyle dört çeldiriciyi tek tek çökertmişsin; özellikle 1928-1933-1934 farklarını çok net yakalamışsın. 1934 devrinin hemen ardından çiçek aşısında ulaşılan seviye seçeneklerden hangisinde doğru ifade ediliyor?"},
            ],
            "Bütün ülkenin ihtiyacına cevap verecek düzeye ulaştığı doğru ifade oluyor.",
            "1928'deki kuruluşla 1933 kuduz aşısı ve 1934 devir takvimini yerli yerine koyunca, çiçek aşısı üretiminin tüm ülkeyi karşılar hâle geldiğini belirten ifade seni doğru yanıta götürür.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneği ile B seçeneği arasında kaldım; kuduz aşısı da 1928'den hemen sonra başlanmamış mıydı?"},
                {"role": "assistant", "content": "Kuruluştan bir yıl sonra üretilen şey serumdu; kuduz aşısı üretimi ise 1933 yılında başladı. Dolayısıyla kuruluşundan hemen sonra kuduz aşısına geçildiği iddiası kronolojiye uymuyor. Buna karşılık 1934'te aşı işlemlerinin devriyle çiçek aşısı üretiminde hangi düzeye ulaşıldığını belirten seçenek hangisidir?"},
            ],
            "Kuruluştan hemen bir yıl sonraki 1929 üretimi serummuş, kuduz 1933'teymiş.",
            "1929'da serum üretimiyle başlayan süreçle 1933'teki kuduz aşısı çalışmasını ayırınca aradaki zaman hatası görünüyor. Yurt genelinde yeterliliğe erişilen o üretim başarısını anlatan ifadeye yönelebilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Kurum yeni cihazlarla donatıldığına göre uzmanlar yurt dışına gönderilip teknik gelişmeler yurt dışından takip edildi diye E'yi seçtim."},
                {"role": "assistant", "content": "Bilimsel bilgiye göre karar 'teknik alanda yaşanan gelişmelerin Ankara'daki bu merkezden takip edilmesi' şeklindeydi; yani kurumun kendi merkez laboratuvarının modern cihazlarla donatılıp bilimsel takibi bizzat içeriden yürütmesi esas alındı. Bu yanıltıcı şıkkı eleyip kurumun ülke çapında ulaştığı gerçek üretim başarısı hangi seçenekte anlatılıyor?"},
            ],
            "Yurt dışından değil doğrudan Ankara'daki bu modern merkezden takip edilmesiymiş esas alınan karar.",
            "Modern cihazlarla donatılan enstitünün bilimsel gelişmeleri Ankara'daki kendi merkezinden izlemesi hedeflenmişti; dışa bağlı takip iddiasını bırakıp kurumun ulaştığı üretim başarısını anlatan ifadeye yönelebilirsin.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A çıktı. Demek 1928 kuruluş, 1929 serum, 1933 kuduz ve 1934 aşı devri ile çiçek aşısı tam üretimi sırasıyla gitmiş."},
                {"role": "assistant", "content": "1928'de kurulan Hıfzıssıhha Enstitüsü 1929'da ülkeye yetecek serumu, 1933'te kuduz aşısını üretmiş ve 1934'te aşı işlerinin devriyle çiçek aşısı üretimini tüm ülkenin ihtiyacını karşılayacak düzeye çıkarmıştır. Diğer şıklar tarih, kapsam ve takip yönünü tersine çevirdiğinden doğru yanıt A şıkkıdır."},
            ],
            "Yılları sırayla oturtunca Cumhuriyet'in sağlık atılımı çok net görülüyor.",
            "1928'de kurulan Hıfzıssıhha Enstitüsü, bir yıl sonra ülkeye yetecek serumu, 1933'te kuduz aşısını üretmiş ve 1934'te aşı işlemlerinin devriyle çiçek aşısı üretimini tüm ülkenin ihtiyacını karşılayacak düzeye çıkardığı için doğru cevap A şıkkıdır.",
        ),
    ],
    "authoring-197": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Mustafa Kemal neden 10 Mayıs 1921'de Meclis içinde Anadolu ve Rumeli Müdâfaa-i Hukuk Grubunu kurdu?",
            "Birinci TBMM'de çok farklı düşünce öbekleri dağınık biçimde tartışırken karar alma süreçleri yavaşlıyordu. Mustafa Kemal önce bu grupları uzlaştırıp birleştirmeyi denedi; sonuç alamayınca Meclisin düzenli, hızlı ve ortak bir program etrafında çalışmasını sağlamak için kendi öncülüğünde bu ana grubu (1. Grup) kurdu. Bu birleştirme girişimi sonuç vermeyince atılan adımın temel amacı sence hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Daha sonra bu gruba karşı 2. Grup kurulup meclisteki tartışmalar büyüdüğüne göre muhalif grupların etkisini artırmak mı amaçlandı diye tereddüt ettim."},
                {"role": "assistant", "content": "Muhaliflerin 2. Grup altında toplanması Mustafa Kemal'in istediği bir amaç değil, sonrasında Meclis içinde gelişen bir karşı tepkiydi. Mustafa Kemal'in 10 Mayıs 1921'de farklı grupları birleştirme girişimi sonuçsuz kalınca 1. Grubu kurmaktaki asıl hedefi neydi?"},
            ],
            "Muhalif 2. Grup sonradan doğan karşı tepkiymiş, kuruluş amacı Mecliste düzenli ve uyumlu çalışma sağlamakmış.",
            "Sonradan ortaya çıkan muhalefet tepkisi ile Mustafa Kemal'in grubu kurarken hedeflediği düzeni birbirinden ayırman yerinde; Meclisin işleyişini hızlandırıp verimliliği artırmayı amaçlayan o gerekçe hangi seçenekte veriliyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Mustafa Kemal çağdaşlaşma ve millî irade yanlısı olduğu için saltanat-hilafet yanlısı (A) veya gelenekçi tutumu hâkim kılma (D) olamaz; seçim engellemek de (B) yanlış."},
                {"role": "assistant", "content": "Birinci Grubun ideolojik çizgisini (millî irade ve çağdaşlaşma) bilerek saltanatçı-gelenekçi iki seçeneği ve seçim engelini kusursuz elemişsin. Kalan iki şık içinde Mustafa Kemal'in kendi grubunu kurmasının amacı muhalifleri güçlendirmek miydi yoksa Meclis işleyişini hızlandırmak mıydı?"},
            ],
            "Elbette muhalifleri büyütmek değil, Meclisin verimli ve aktif çalışmasını sağlamak temel amaçmış.",
            "Muhalif grupların etkisini artırmayı hedefleyen iddiayı da dışarıda bırakınca geriye tek gerekçe kalıyor; Mustafa Kemal'in farklı hizipleri toparlayamayınca kurduğu grubun asıl hedefi Meclisin işleyişini daha aktif ve verimli kılmaktı.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B seçeneğindeki seçimleri engelleme ile E seçeneği arasında kaldım; iki grup kavga edince seçim yapmamak için mi kuruldu?"},
                {"role": "assistant", "content": "Tersine, 1. Grup ile 2. Grup arasındaki tartışmalar Meclisi kilitleyince 1 Nisan 1923'te bizzat seçimlerin yenilenmesine karar verildi; yani seçimleri engellemek söz konusu değildi. 10 Mayıs 1921'deki asıl kuruluş gerekçesi ise dağınıklığı aşarak yasama işlerini nasıl yürütmekti?"},
            ],
            "Tartışmalar kilitlenince zaten 1923'te bizzat seçimleri yenilemişler; 1921'deki hedefse Meclisi daha iyi çalıştırmakmış.",
            "1923'teki seçim yenilemesini hatırlamanla seçimlerin engellendiği yönündeki kuşku da ortadan kalkıyor. 1921'deki grup kuruluşunun yasama çalışmalarını düzene sokma amacını dile getiren ifadeye odaklanabilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Birinci Mecliste millî birlik korumak istendiği için saltanat yanlılarını da içine alıp güçlendirmek amacıyla kuruldu sandım ve A'yı seçtim."},
                {"role": "assistant", "content": "Millî birliği korumak adına farklı düşünceler Mecliste elbette temsil edildi ama Mustafa Kemal farklı hizipleri uzlaştıramayınca saltanat ve hilafet yanlılarını güçlendirmek için değil, tersine millî irade ve çağdaşlaşma çizgisinde ortak karar alabilen düzenli bir grup oluşturmak için 1. Grubu kurdu; gelenekçi ve saltanat yanlıları da bunun dışında 2. Grup olarak kaldı. Bu iki grubun siyasal yönünü ayırdığında, 1. Grubun kuruluşundaki asıl amaç hangi seçenekte ifade ediliyor?"},
            ],
            "Saltanat yanlıları zaten dışarıda kalan 2. Grupmuş, 1. Grup Mecliste çağdaşlaşma ve düzenli çalışma içindi.",
            "Saltanat ve hilafet yanlısı tutumun 2. Grupta toplandığını gördüğünde o çeldirici geçersiz kalıyor; millî irade çizgisindeki grubun yasama işlerini düzene sokmayı hedefleyen kuruluş amacı hangisi oluyor?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıktı, Meclisin daha aktif ve verimli çalışmasını sağlamak. Demek ki dağınık grupları toparlayamayınca bu ana grubu kurmuş."},
                {"role": "assistant", "content": "Meclisin daha aktif ve verimli çalışmasını sağlamak amacıyla farklı grupları birleştiremeyen Mustafa Kemal, 10 Mayıs 1921'de Anadolu ve Rumeli Müdâfaa-i Hukuk Grubunu (1. Grup) kurdu; gelenekçi muhalefet ise 2. Grup olarak şekillendi. Bu nedenle doğru yanıt E şıkkıdır."},
            ],
            "1. Grup daha sonra İkinci Meclis'te Halk Fırkası'na dönüşecek olan grupmuş zaten.",
            "Farklı grupları birleştiremeyen Mustafa Kemal, 10 Mayıs 1921'de Anadolu ve Rumeli Müdâfaa-i Hukuk Grubunu Meclisin daha aktif ve verimli çalışmasını sağlamak amacıyla kurmuş, muhalefet ise 2. Grup olarak ayrıldığı için doğru cevap E şıkkıdır.",
        ),
    ],
    "authoring-204": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "1946 yılında İşçi Sigortaları Kurumu Kanunu hangi toplumsal ihtiyaca ve alana yönelik çıkarıldı?",
            "II. Dünya Savaşı sonrasında çok partili hayata geçişle birlikte sanayileşen şehirlerde çalışanların sosyal güvenliğini sağlamak önem kazandı; 1946 yılında yürürlüğe giren kanun da adını taşıdığı çalışma hayatı güvencesi yani çalışanların sosyal sigortasıyla ilgilidir. Seçenekler arasında bu kanunun doğrudan düzenlediği toplumsal alan hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Kurum büyükşehirlerde ve fabrikalı belediyelerde çalıştığı için Belediye hizmetleri alanına girer diye E'yi düşündüm."},
                {"role": "assistant", "content": "Kanunun ve kurumun adını dikkatle tekrar okuyalım: 'İşçi Sigortaları Kurumu Kanunu' belediyelerin su veya temizlik hizmetlerini değil, sanayi ve işyerlerinde çalışan emekçilerin iş kazası, hastalık ve emeklilik güvencesini düzenler. Yani çalışma hayatının hangi başlığı doğrudan adının içinde bile geçiyor?"},
            ],
            "Zaten adı doğrudan hangi alanla ilgili olduğunu söylüyormuş, belediye değilmiş.",
            "Kanunun kendi adı bile odağında yerel yönetimlerin değil, emekçilerin sosyal güvencesinin yer aldığını gösteriyor. Belediye hizmetlerini dışarıda bırakıp çalışanların sigorta güvencesini karşılayan başlığı değerlendirebilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Eğitim, tarım, dış ticaret ve belediyenin işçi sigortasıyla ilgisi olmadığını gördüm ama soru bu kadar doğrudan olabilir mi diye şaşırdım."},
                {"role": "assistant", "content": "Kronoloji sorularının bazıları dolaylı yorum yerine doğrudan kurumun adını ve sosyal güvenlik alanını yoklar; 1946'daki bu düzenleme de gizli bir tuzak barındırmadan çalışma yaşamındaki sigorta başlangıcını soruyor. Böyle bakınca tereddüt etmeye gerek var mı?"},
            ],
            "Kafamda tuzak aramama gerek yokmuş, sosyal güvenlik ve işçi sigortası alanını doğrudan ölçüyormuş.",
            "Bazı kronoloji soruları yoruma değil doğrudan kurumun adına ve işlevine dayanır; eğitim, tarım, dış ticaret ve belediye alanları dışında kalan işçi sigortaları başlığı sorudaki ölçütü karşılar.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Tarım işçileri de olduğu için acaba Tarımla bağlantısı var mı diye duraksadım ama ilk şık doğrudan aynı isim."},
                {"role": "assistant", "content": "Sanayi çalışanlarına yönelik ilk sosyal sigorta uygulaması tarım sektörünü kapsayan bir tarım reformu kanunu değildir; doğrudan sanayi ve işyerindeki emekçilerin sigorta güvencesi için çıkarılmıştır. Tarım yerine doğrudan çalışan güvencesini adlandıran alanı almak gerekir."},
            ],
            "Kurumun amacı tarım üretimi değil, işçilerin sosyal sigorta güvencesiymiş.",
            "Tarımsal üretimi düzenleyen alanlarla emekçilerin sosyal güvencesini kuran yasayı birbirinden ayırdın. İşçilerin çalışma hayatındaki sigorta haklarını doğrudan adlandıran başlık zaten geriye kalıyor.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Fabrikalar ithalat-ihracat yaptığı için işçi kurumu dış ticareti düzenlemeye bağlıdır deyip D'yi seçtim."},
                {"role": "assistant", "content": "Dış ticaret gümrük ve ihracat dengeleriyle ilgilidir; buna karşılık 1946 İşçi Sigortaları Kurumu Kanunu çalışanların kaza, hastalık, analık ve yaşlılık gibi risklere karşı korunmasını sağlayan sosyal devlet düzenlemesidir (bugünkü SGK'nın temeli). Çalışanların bu tür risklere karşı güvencesini doğrudan karşılayan alan sence hangisidir?"},
            ],
            "Bugünkü SGK'nın eski temeliymiş o zaman, dış ticaretle ilgisi yokmuş.",
            "1946'daki bu düzenleme gümrük ya da ihracat politikalarını değil, çalışanları iş kazası ve hastalık gibi risklere karşı koruyan sosyal güvenlik yapısını kurduğu için ilgili alanı tercih edebilirsin.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A imiş, işçi sigortaları. Çok net bir kronoloji sorusuymuş."},
                {"role": "assistant", "content": "1946 yılında yürürlüğe giren İşçi Sigortaları Kurumu Kanunu çalışma hayatı ve sosyal güvenlik alanında doğrudan işçi sigortalarını kurumsallaştıran düzenlemedir. Eğitim, tarım, dış ticaret ve belediye hizmetleri farklı alanlar olduğundan doğru cevap A şıkkıdır."},
            ],
            "1946 yılını çalışma hayatında sosyal sigorta başlangıcı olarak hatırlamak yeterliymiş.",
            "1946 yılında yürürlüğe giren İşçi Sigortaları Kurumu Kanunu doğrudan çalışanların sosyal güvencesini düzenleyip işçi sigortalarını kurumsallaştırdığı, eğitim, tarım, dış ticaret ve belediye hizmetleriyle ilgili olmadığı için doğru cevap A şıkkıdır.",
        ),
    ],
    "authoring-207": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "1975 Cezayir Antlaşması hangi iki ülke ve lider arasındaki sınır sorununu çözmek için imzalanmıştı?",
            "Cezayir'in arabuluculuğunda imzalanan Cezayir Antlaşması, Şattülarap su yolu ve sınır anlaşmazlığı yaşayan iki komşu Orta Doğu ülkesinin liderleri — Bağdat yönetimi ile Tahran'daki Şahlık yönetimi — arasında yapılmıştı. Seçeneklerde bu iki ülkeyi temsil eden lider ikilisi sence hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Adı Saddam Hüseyin ve Irak olduğu için Kuveyt krizindeki Irak-Kuveyt antlaşması sanıp E şıkkını seçtim."},
                {"role": "assistant", "content": "Irak'ın Kuveyt'i işgali 1990 yılında gerçekleşti ve aralarında bir barış antlaşması değil, Körfez Savaşı yaşandı. Oysa 1975 Cezayir Antlaşması'nda Irak'ın Şattülarap suyolu meselesinde geçici bir anlaşmaya vardığı komşusu Kuveyt değil, doğu komşusunun şahlık yönetimiydi. Hangi iki devlet adamından söz ediyoruz?"},
            ],
            "1990 Kuveyt krizinden farklıymış; 1975'te Iraklı lider doğudaki şahla sınır antlaşması yapmış.",
            "1990'daki Kuveyt kriziyle 1975'te Şattülarap sınırı için varılan uzlaşmayı birbirinden ayırman isabetli oldu. Bağdat ve Tahran yönetimlerini temsil eden iki liderin yer aldığı ifadeye odaklanabilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Mısır-İsrail Camp David'di, Türkiye-Yunanistan da değil, Suriye-Ürdün de olamaz diye A, B, D'yi eledim."},
                {"role": "assistant", "content": "Camp David sürecini (Mısır-İsrail) bilerek doğru biçimde elemişsin. Kalan iki Iraklı seçenekten biri 1990 işgalini çağrıştıran Kuveyt ikilisi, öbürü ise 1979 İran İslam Devrimi'nden önceki Şahlık dönemiyle varılan sınır uzlaşması; hangisi 1975 Cezayir Antlaşması'nın taraflarıdır?"},
            ],
            "İran Şahı devrilmeden önce 1975'te yapılan antlaşmaysa Kuveyt olamaz, Irak ile İran liderleri kalıyor.",
            "1990 Kuveyt krizinden farklı olarak 1975'teki Şattülarap uzlaşması İran'daki şahlık yönetimi döneminde imzalanmıştı; bu dönem ayrımı doğrudan Bağdat ve Tahran liderlerinin bulunduğu ifadeyi öne çıkarır.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B seçeneğindeki Mısır-İsrail ile C seçeneği arasında kaldım; ikisi de 1970'lerin Orta Doğu antlaşmalarıydı."},
                {"role": "assistant", "content": "Dönem yakınlığı karıştırmanı doğal kılıyor; ancak Mısır Devlet Başkanı Enver Sedat ile İsrail Başbakanı Begin arasındaki meşhur barış antlaşması ABD'deki Camp David'de (1978-1979) imzalandı. Oysa OPEC zirvesi sırasında Cezayir'de el sıkışarak Şattülarap sınırını belirleyen ikili Irak ile İran yönetimleriydi; hangisi buna uyar?"},
            ],
            "Mısır-İsrail olanı Camp David'di doğru; Cezayir'deki antlaşma Şattülarap için Irak ve İran arasındaymış.",
            "Camp David sürecindeki Mısır-İsrail uzlaşmasını ayırdığında geriye Cezayir'de Şattülarap su yolu meselesi için masaya oturan Irak ve İran liderleri kalıyor. Tarafları buna göre netleştirebilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Cezayir Akdeniz ülkesi olduğu için Türkiye ile Yunanistan arasındaki Ege sorununu çözmek amacıyla yapılmıştır deyip A'yı seçtim."},
                {"role": "assistant", "content": "Cezayir Akdeniz'de olsa da Arap dünyasının önde gelen ülkelerinden biri olarak bu arabuluculuğu iki Müslüman Orta Doğu komşusunun — Irak ile İran'ın — Şattülarap sınır krizini çözmek için üstlenmişti; Türkiye ile Yunanistan ise Cezayir'de bir antlaşma yapmadı. Cezayir'in arabuluculuğuyla anlaşmaya varan o iki Orta Doğu lideri hangi seçenekte yer alıyor?"},
            ],
            "Türkiye-Yunanistan hiç Cezayir'de antlaşma yapmamıştı hakikaten; Cezayir iki Arap-İran komşusuna arabuluculuk yapmış.",
            "Cezayir'in arabuluculuk yaptığı meselenin Ege ile ilgisi olmadığını görünce o seçenek düşüyor; Şattülarap sınır sorununu çözmek için masaya oturan Irak ve İran liderleri hangisinde birlikte veriliyor?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm C çıktı. Ama 1980'de iktidar değişip Humeyni geldikten sonra Saddam Hüseyin bu antlaşmayı tanımayıp İran-Irak Savaşı'nı başlatmıştı değil mi?"},
                {"role": "assistant", "content": "Şattülarap su yolu sorunu nedeniyle 1975 yılında Saddam Hüseyin ile İran Şahı Muhammed Rıza Pehlevî arasında Cezayir Antlaşması imzalandı ve geçici bir uzlaşma sağlandı; dediğin gibi 1980'de Irak'ın antlaşmayı feshetmesiyle sekiz yıllık İran-Irak Savaşı başladı. Doğru yanıt bu nedenle C şıkkıdır."},
            ],
            "Antlaşmanın 1980 savaşının da ön hikâyesi olduğunu bilince unutulmayacak.",
            "Şattülarap su yolu ve sınır anlaşmazlığını çözmek amacıyla Cezayir'in arabuluculuğunda imzalanan Cezayir Antlaşması, Irak lideri Saddam Hüseyin ile İran Şahı Pehlevî arasında gerçekleştiği için doğru cevap C şıkkıdır.",
        ),
    ],
    "authoring-217": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Yazılı olmayan töre hukukunu kurultaylar düzenliyorsa bu hukukun nihai 'kaynağı' ne kabul ediliyordu?",
            "Eski Türkistan toplumlarında töre kuralları kurultaylarda görüşülüp şekillendirilse ve kanun gücü taşısa da bu yazısız hukukun meşruiyet ve ahlak temelinin kaynağının doğrudan evrensel düzeni kuran inanç sistemine dayandığı kabul edilirdi. Yani kurultayın da üstünde görülen o inanç kaynağını seçeneklerde ara.",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Töre kuralları kurultaylarda belirlendiğine göre töre hukukunun kaynağı kurultay kararlarıdır deyip B şıkkını seçtim."},
                {"role": "assistant", "content": "Çok ince bir nokta yakalamışsın ama ikisini ayıralım: kurultay törenin tartışılıp belirlendiği 'yer ve meclistir', ancak o yazısız hukuk kurallarına kutsiyet ve bağlayıcılık veren asıl 'kaynağı' kurultay değil, Türklerin inanç dünyasıydı. Kurultayın da uyduğu bu temel inanç kaynağı hangi seçenekte verilmiş?"},
            ],
            "Kurultay belirlendiği meclismiş; hukuka asıl kaynağını veren ise dinî-inanç temeliymiş.",
            "Kurultayın kuralları görüşen meclis olduğu, töreye kutsallık ve bağlayıcılık veren asıl kökün ise inanç dünyası olduğu ayrımını yakaladın. Meclis organı yerine bu manevi temeli ifade eden kavrama bak.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Töre yazısızdı diye yazılı kanunları (A), ceza ilkesi sonuçtur diye E'yi, yaşam tarzı da koşuldur diye D'yi eledim; B ile C kaldı."},
                {"role": "assistant", "content": "Üç dolaylı unsuru da yerli yerine oturtup sadece meclisle inanç arasında kalmışsın. Tarih kitabındaki açık ifade şu şekildedir: 'Töre hukukundaki kurallar kurultaylarda belirlenmiş', ancak 'yazılı olmayan bu hukuk kurallarının kaynağı' doğrudan eski Türk inancıdır. Buna göre hangisi kaynaktır?"},
            ],
            "Kurallar kurultayda belirleniyormuş ama yazısız hukukun kaynağı inanca dayanıyormuş.",
            "Törenin tartışıldığı organ ile onun dayandığı manevi köken aynı şey değildir; yazılı metinler ve meclis rolü elendiğinde yazısız hukukun kaynağını inanca bağlayan ifade aradığımız yanıtı oluşturur.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Konargöçer yaşam yüzünden uzun hapis cezası yoktu; acaba kaynak konargöçer yaşam tarzı mı yoksa inanç mı diye D ve C arasında kaldım."},
                {"role": "assistant", "content": "Konargöçer yaşam tarzı cezanın uygulanma biçimini (neden hapis yerine ölüm veya tazminat verildiğini) etkileyen pratik yaşam koşuludur; buna karşılık adalet, eşitlik ve iyilik ilkelerinin dayandığı hukuk felsefesi kaynağı gökyüzünden ve yaratıcıdan alınan 'kut ve töre' inancıdır. Kaynak olanı seçebilir misin?"},
            ],
            "Yaşam tarzı hapis verilmemesini belirlemiş ama hukukun felsefi kaynağı yaratıcıya dayalı inançmış.",
            "Konargöçer yaşamın uzun hapis cezalarını engelleyen pratik bir koşul olduğunu, yazısız töre kurallarının meşruiyet temelinin ise farklı bir kökene dayandığını gördün; bu inanç kaynağı hangi seçenekte adlandırılıyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Eşit suça eşit ceza benimsendiği için töre hukukunun kaynağı adalet ve eşit suça eşit ceza ilkesidir sanıp E'yi işaretledim."},
                {"role": "assistant", "content": "'Eşit suça eşit ceza' töre hukukunun bizzat uyguladığı bir yargılama 'ilkesidir', hukukun dışarıdan aldığı köken kaynağı değildir. Türkistan'da yazısız olan bu kurallara meşruiyet kazandıran ve hakanın bile aşamadığı temel kaynak hangi inanca dayanıyordu?"},
            ],
            "Eşit ceza hukukun kendi içi ilkesiymiş, dışsal temel kaynağıysa inanç sistemiymiş.",
            "Eşit suça eşit ceza verilmesi yargılama sırasında uygulanan bir kuraldır, hukukun doğduğu köken değil; hakanın dahi aşamadığı bu düzenin dayandığı inanç kaynağını belirten cümleye bakabilirsin.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm C imiş, Gök Tanrı inancı. Demek kurultay belirliyor, konargöçerlik cezayı biçimlendiriyor ama kaynak inanç oluyor."},
                {"role": "assistant", "content": "Eski Çağ Türkistan toplumlarında yazılı olmayan töre hukukunun kuralları kurultaylarda belirlenip konargöçer yaşam nedeniyle uzun süreli hapis yerine eşit suça eşit ceza gibi ilkeler uygulanmıştır; ancak bu hukuk düzeninin meşruiyet kaynağı doğrudan Gök Tanrı inancı olduğu için doğru cevap C şıkkıdır."},
            ],
            "Üç farklı unsurun (kaynak, karar yeri, ceza koşulu) ayrımı böylece netleşti.",
            "Eski Çağ Türkistan toplumlarında töre kuralları kurultaylarda belirlenip konargöçer yaşam ceza biçimlerini etkilese de yazılı olmayan töre hukukunun asıl meşruiyet kaynağı Gök Tanrı inancı olduğu için doğru cevap C şıkkıdır.",
        ),
    ],
    "authoring-020": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Osman Bey dönemine atfedilen hükümler içinde tımar sahiplerinin güvencesiyle ilgili hüküm ne diyordu?",
            "İlk Osmanlı vakayinamelerinde Osman Bey'in Yarhisar ile İnegöl'ü Turgut Alp ve Hasan Alp'a tımar olarak verdikten sonra yöneticilere yönelik şöyle bir kural koyduğu aktarılır: bir kişiye verilen tımarın geçerli bir sebep olmaksızın keyfi biçimde elinden alınmaması gerekir. Seçenekler arasında dirlik sahiplerine tanınan bu güvenceyi doğrudan yansıtan hüküm hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Tımarla ilgili özel isim verdiği için Yarhisar'ın Turgut Alp'a tımar olarak verilmesi şıkkına yani D'ye gittim."},
                {"role": "assistant", "content": "Tarihî aktarımın iki noktasına dikkat edelim: birincisi kayıtlara göre Yarhisar Hasan Alp'a, İnegöl ise Turgut Alp'a verilmişti (eşleştirme ters); ikincisi ise soru 'tımar verilen kişilerin hakkını korumaya yönelik' genel hukuki hükmü soruyor. Bu hak güvencesini hangisi sağlıyor?"},
            ],
            "Hem yer adı yanlış verilmiş hem de asıl hak koruyan hüküm keyfî olarak geri alınmamasıymış.",
            "Hem Yarhisar ile İnegöl atamalarındaki isim karışıklığını hem de tekil atama ile genel güvence arasındaki farkı gördün; tüm tımar sahiplerinin hakkını koruyan bu hüküm hangisi oluyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Kadı, subaşı ve sürgün tımar hakkını korumadığı için A, B, E'yi eledim; D de isim hatası var ama yine de tımar geçiyor diye baktım."},
                {"role": "assistant", "content": "Tımar dışındaki üç şıkkı hızla ayıklamışsın. Kalan iki tımar şıkkından biri sadece tek bir atamayı (üstelik Yarhisar-Turgut Alp diye hatalı biçimde) anlatırken, öbürü tüm tımar sahiplerinin keyfî müsadereye karşı hakkını koruyan genel ilkeyi koyuyor; 'hakkını korumaya yönelik' hüküm hangisidir?"},
            ],
            "Sebepsiz yere elinden alınmaması hükmü tüm tımar sahiplerinin güvencesi oluyormuş.",
            "İsimleri ters aktarılmış tekil bir atama kaydı, genel hak koruması niteliği taşımaz. Dirlik sahiplerinin haklarını keyfî geri almalara karşı güvenceye bağlayan o ilke metnin asıl emrini oluşturuyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "C seçeneği ile D seçeneği arasında kaldım; zaten o metinde iki isim de geçiyor değil mi?"},
                {"role": "assistant", "content": "Osman Gazi'nin sözlerinde Yarhisar ile İnegöl ve Hasan Alp ile Turgut Alp adları gerçekten geçer ama önce kendi içinde Yarhisar Hasan Alp'a, İnegöl Turgut Alp'a verilmiştir; üstelik atama kararı tek başına hak koruma ilkesi değildir. 'Ben kime bir tımar vermişsem kimse...' diye başlayan genel güvence kuralı hangi seçenekte veriliyor?"},
            ],
            "O cümlenin devamı kimsenin sebepsiz yere o tımarı geri alamamasıymış; doğrudan hak güvencesiymiş.",
            "Osman Gazi'nin sözlerindeki asıl güvence cümlesini hatırladığında, isimlerin karıştığı atama ifadesi kendiliğinden eleniyor. Tımar sahiplerinin hakkını keyfî müdahaleye kapatan hükmü esas alarak sonuca ulaşabilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Kanuna uymayanlar cezalandırılınca düzen ve hak korunur diye E şıkkındaki sürgünü işaretledim."},
                {"role": "assistant", "content": "Hüküm metninde sürgün cezası yer almaz; 'Her kim ki kanuna uyarsa Allah ondan razı olsun' denir ve ayrıca tımar sahiplerinin hakları bizzat dirliklerinin 'sebepsiz yere elinden alınmaması' kuralıyla güvenceye bağlanır. Sürgün yerine doğrudan tımar güvencesini yazan seçeneğe bak."},
            ],
            "Kanuna uyana dua varmış, sürgün yokmuş; hak koruma da doğrudan tımar güvencesiymiş.",
            "Aktarılan sözlerde sürgün cezası geçmediği gibi soru doğrudan tımar sahiplerinin hakkını koruyan hükmü arıyor; dirliklerin keyfî biçimde geri alınmasını yasaklayan kurala yönelebilirsin.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm C çıktı. Osman Bey dönemindeki bu söz ilk tımar güvencesi ilkesi gibiymiş."},
                {"role": "assistant", "content": "Osman Bey'e atfedilen hükümler arasında Gündüz Alp'in subaşı, Dursun Fakih'in kadı olması, Yarhisar'ın Hasan Alp'a, İnegöl'ün Turgut Alp'a verilmesi ve verilen tımarın kimse tarafından sebepsiz yere geri alınmaması yer alır. Tımar sahiplerinin hakkını doğrudan koruyan hüküm bu keyfî alımı yasaklayan kural olduğundan doğru yanıt C şıkkıdır."},
            ],
            "Yarhisar-Hasan Alp ve İnegöl-Turgut Alp eşleşmesini de doğrusuyla görmüş oldum.",
            "Osman Bey'in Yarhisar'ı Hasan Alp'a, İnegöl'ü Turgut Alp'a tımar olarak vermesinin ardından tımar sahiplerinin hakkını korumak için koyduğu temel kural, verilen tımarların sebepsiz yere geri alınmaması olduğundan doğru cevap C şıkkıdır.",
        ),
    ],
    "authoring-021": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Rumeli'nin fethinde yollar üzerine kurulan tekke ve zaviyelerin iskâna nasıl bir katkısı oluyordu?",
            "Osmanlı'nın Rumeli'ye yayılışında dervişler ıssız yol kavşaklarına tekke ve zaviyeler kurarak gelen geçen yolcuları misafir eder, güvenliği sağlar ve çevreyi yaşanılır hâle getirirdi; zamanla bu çekim merkezlerinin etrafına Anadolu'dan gelen göçmen topluluklar yerleşip yeni köy ve kasabalar oluştururdu. Seçenekler arasında tekkelerin zamanla yol açtığı bu yerleşim gelişmesini hangi ifade veriyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Tekkeler güvenlik sağladığı için Anadolu'dan gelenler hiç güvenlik sorunu yaşamamıştır gibi genel bir ifade sandım ve C'yi seçtim."},
                {"role": "assistant", "content": "Güvenlik sorununu öne süren o ifadeye bakalım: tekkelerin gelişiyle güvenlik sağlandığı anlatılsa da asıl 'zamanla yaşanan gelişme' olarak tarım, iskân ve şenlendirme sonucunda tekke etrafında ne kurulduğu vurgulanır? Hem zaten 'hiç sorun yaşamamak' yerine somut yerleşim sonucunu gösteren madde hangisidir?"},
            ],
            "Zamanla yaşanan somut gelişme çevrede yeni köy ve kasabaların kurulmasıymış; sadece güvenlik değil, iskân merkezi olmuş.",
            "Tekkelerin ilk aşamada yol güvenliği sağlaması, ilerleyen süreçte çevrelerinde Türkmen nüfusun toplanıp kalıcı yerleşim kurmasına kapı araladı. Bu iskân sonucunu açıkça yansıtan ifadeye yönelebilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Yerli halkın tekkeyi terk etmesi (B), güneye taşınması (D) ve gazanın durması (E) ters bilgiler olduğu için üçünü eledim."},
                {"role": "assistant", "content": "Tekkelerin fetih ve şenlendirme rolüne tamamen zıt düşen üç seçeneği hızla elemişsin. Kalan iki seçenek arasında zamanla o boş yol kenarında Anadolu'dan gelen toplulukların yeni yerleşimler kurarak bölgeyi canlandırmasını en somut anlatan hangisidir?"},
            ],
            "Türkmenlerin yerleşip çevresinde yeni köy ve kasabalar kurması en somut zaman içi gelişme oluyor.",
            "Ters düşen göç ve gaza durması iddiaları elendiğinde, tekkenin yol kenarındaki ıssız alanı zamanla yaşanılır bir yerleşim merkezine dönüştürmesi öne çıkıyor; köy ve kasaba kuruluşuna odaklanabilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneği ile C seçeneği arasında kaldım; ikisi de tekkenin güvenlik ve iskâna faydasından söz etmiyor mu?"},
                {"role": "assistant", "content": "Metindeki zamansal sıralamaya bakalım: tekke ilk kurulduğunda ıssız yerlerde gelenlere hizmet edip güvenliklerini sağladı; ancak 'güvenlik sorunu yaşamaması' ifadesi sorunsuz bir ortamı yanlış biçimde kesinleştiriyor ve zamanla doğan asıl dönüşümü vermiyor. 'Zamanla' diyerek ardından vurgulanan gelişme hangisidir?"},
            ],
            "'Zamanla' etrafına Türkmenlerin yerleşip köy ve kasabalar kurmasıymış.",
            "Yolculara güvenlik sağlamak başlangıçtaki işleviydi; \"zamanla\" vurgusuyla anlatılmak istenen ise Anadolu'dan gelenlerin tekke çevresinde yurt tutup yeni köy ve kasabalar kurmasıdır, bu gelişme sorudaki ölçütü karşılar.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Gaza ve irşat faaliyetleri ilk fetih yıllarına ait olduğu için köy kurulunca gaza durmuştur sandım ve E'yi seçtim."},
                {"role": "assistant", "content": "Tam aksine, tekkelerin çevresine Türkmenler yerleşip köy ve kasabalar kurulduktan sonra da hem İslam'ı yaymak için irşat hem de sınır bölgesini genişletmek için gaza faaliyetleri hep birlikte sürdürülmüştür; yani durdurulması söz konusu değildir. Gaza ve irşadın sürdüğü bu ortamda zamanla tekkenin çevresinde gerçekleşen kalıcı iskân gelişmesi hangisi oluyor?"},
            ],
            "Köy kurulunca gaza durmamış, tam tersine yerleşiklerin de katılımıyla gaza ve irşat devam etmiş.",
            "Tekke etrafında yerleşik yaşamın kurulmasıyla gaza ve irşat faaliyetlerinin durmadığını, aksine birlikte sürdüğünü fark ettin; zamanla bölgede ortaya çıkan bu iskân gelişmesi hangi seçenekte veriliyor?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A çıktı. Tekkeler demek ki boş yolları zamanla kasabalara çeviren birer çekim merkezi olmuş."},
                {"role": "assistant", "content": "Rumeli'nin kuzeyine giden ıssız yollar üzerine kurulan tekke, Anadolu'dan gelenlere hizmet edip güvenlik sağlarken zamanla çevresine Türkmenlerin yerleşmesine ve pek çok köy ile kasabanın kurulmasına zemin hazırladı; böylece gaza ve irşat faaliyetleri de birlikte sürdü. Bu nedenle doğru yanıt A şıkkıdır."},
            ],
            "Abdalân-ı Rum denen dervişlerin Rumeli'nin şenlendirilmesindeki rolü tam da buymuş.",
            "Rumeli'nin kuzeyindeki ıssız yollar üzerine kurulan tekke zamanla Anadolu'dan gelenler için bir çekim ve güvenlik merkezi olmuş, çevresine Türkmenlerin yerleşip yeni köy ve kasabalar kurmasını sağladığı için doğru cevap A şıkkıdır.",
        ),
    ],
}
