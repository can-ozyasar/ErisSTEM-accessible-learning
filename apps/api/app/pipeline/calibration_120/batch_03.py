"""Hand-crafted 6-turn calibration scenarios for Batch 3 (questions B3.1..B3.12)."""
from __future__ import annotations

from typing import Any

from . import sc

BATCH_03: dict[str, list[dict[str, Any]]] = {
    "licensed-b51e812b71cda35aa0cf": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Ridde Savaşları sonrası Arabistan dışına ilk seferler yapılırken hangi savaşlar Hz. Ebubekir zamanındaydı bilmiyorum.",
            "Hz. Ebu Bekir Ridde Savaşları ile iç isyanları bastırdıktan hemen sonra hem Sâsânîlere hem Doğu Roma'ya yönelik fetihleri başlattı. 634 yılında Doğu Roma İmparatorluğu'nun yenilgiye uğratılıp Filistin ve Suriye kapılarının açıldığı savaş seçeneklerden hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Suriye'nin kapılarını açan büyük Doğu Roma savaşı deyince aklıma Yermük geldi ve A dedim."},
                {"role": "assistant", "content": "Yermük'ün Suriye cephesindeki belirleyici zafer olması çok anlaşılır bir karışıklığa yol açmış; ancak Yermük 636'da Hz. Ömer döneminde kazanıldı. 634'te, yani henüz Hz. Ebu Bekir'in halifeliğinin sonunda Doğu Roma'ya karşı kazanılan ilk büyük zafer hangisiydi?"},
            ],
            "Yermük 636'da Hz. Ömer zamanındaymış demek; 634'teki ondan önceki çarpışma başkaymış.",
            "634 ile 636 arasındaki bu iki yıllık sırayı yerleştirdiğinde Yermük elenmiş oluyor. Sasanilerle yapılan çarpışmaları da ayırırsan 634'te Suriye-Filistin yolunu açan o savaş hangisi kalıyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Kâdisiye, Nihâvend ve Celûlâ Sâsânîlerle İran tarafında yapıldığı ve Hz. Ömer dönemine denk geldiği için C, D, E'yi eledim."},
                {"role": "assistant", "content": "İran cephesindeki üç savaşı da Hz. Ömer dönemine doğru biçimde yerleştirdin. Kalan iki Doğu Roma savaşından biri 636'da Hz. Ömer zamanındayken, 634'te Hz. Ebu Bekir döneminde kazanılanı ayırt edebilir misin?"},
            ],
            "634 yılındaki çarpışma daha erkendi, Yermük sonrasında Suriye tamamen alınmıştı.",
            "Yermük'ü 636 yılına ayırdığında elindeki son belirsizlik de ortadan kalkıyor; Sâsânî savaşları da Hz. Ömer devrine ait olduğuna göre Hz. Ebu Bekir döneminin 634 tarihli Doğu Roma zaferi hangisidir?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneğindeki Yermük ile B arasında kararsız kaldım; ikisi de Doğu Roma'ya karşı Suriye cephesindeydi."},
                {"role": "assistant", "content": "Aynı düşmana ve aynı coğrafyaya karşı verildikleri için çok yakın görünmeleri doğal. İkisinden 634'te kazanılıp Filistin ve Suriye'nin kapılarını aralayanı Hz. Ebu Bekir dönemindeyken, 636'daki nihai zafer Hz. Ömer dönemindedir; buna göre Hz. Ebu Bekir döneminde kazanılan ilk adım hangisiydi?"},
            ],
            "İlk kapıyı açan 634'teki zafer Hz. Ebu Bekir'in son yılındaymış.",
            "Yermük'ü 636'ya bırakıp 634'teki ilk adımı öne alman aradaki karışıklığı çözüyor; Hz. Ebu Bekir'in son yılındaki o Doğu Roma zaferi zaten önünde duruyor.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Hz. Ebu Bekir devrinde Sâsânîlere de sefer gönderildiği için İran fethini tamamlayan Nihâvend Savaşı onun dönemindedir diye D'yi seçtim."},
                {"role": "assistant", "content": "Halid bin Velid komutasında Irak'a ilk akınların gönderildiği doğruysa da Sâsânî devletini kesin olarak yıkan Nihâvend Savaşı 642'de, yani Hz. Ömer döneminde yapıldı. Oysa Hz. Ebu Bekir döneminde 634'te Doğu Roma ordusunu yenilgiye uğratan savaş hangisiydi?"},
            ],
            "Nihâvend 642'deyse Hz. Ebu Bekir'in ölümünden sekiz yıl sonraymış.",
            "Sâsânîlere yönelik son darbeyi Hz. Ömer dönemine aldığında elindeki tablo netleşiyor; 634 yılında Hz. Ebu Bekir halifeliğinde kazanılan Doğu Roma zaferi seçeneklerden hangisidir?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B imiş, Ecnâdeyn 634'te olmuş. Diğer dört savaşın tamamı Hz. Ömer döneminde mi?"},
                {"role": "assistant", "content": "Hz. Ebu Bekir, 632-633 Ridde Savaşları ile iç düzeni sağladıktan sonra Arabistan dışına seferler başlattı ve 634'te kazanılan Ecnâdeyn Savaşı ile Doğu Roma mağlup edilerek Filistin ve Suriye kapıları açıldı. Yermük, Kâdisiye, Celûlâ ve Nihâvend ise Hz. Ömer döneminin savaşlarıdır."},
            ],
            "Hem tarih sırası hem halife ayrımı çok net oturuyor böylece.",
            "Yermük, Kâdisiye, Celûlâ ve Nihâvend savaşları Hz. Ömer döneminde gerçekleşirken 634'te Doğu Roma'yı yenerek Filistin ve Suriye kapılarını açan savaş Hz. Ebu Bekir dönemindeki B şıkkı Ecnâdeyn'dir.",
        ),
    ],
    "licensed-3f28a7e1c82cec52b140": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "1711 Prut Savaşı kimin döneminde ve hangi devletin toprak genişlemesi yüzünden çıkmıştı?",
            "III. Ahmed döneminde yaşanan 1711 Prut Savaşı, Baltacı Mehmed Paşa'nın ordusuyla 1700 İstanbul Antlaşması'nda Azak Kalesi'ni alan ve İsveç kralı XII. Şarl'ın Osmanlı'ya sığınmasıyla sınır gerilimi yaratan kuzeyli devlete karşı yapıldı. Karadeniz'e inmek isteyen o devlet seçenekler arasında hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Karlofça'da büyük toprak alan Avusturya olduğu için Osmanlı hemen ona yürüdü sandım ve A şıkkını işaretledim."},
                {"role": "assistant", "content": "Karlofça sonrası Avusturya ile 1715-1718 arasında savaş yaşandığı doğrudur; ama 1711'deki Prut Savaşı'na gidilme sebebi 1700 İstanbul Antlaşması'yla Azak'ı ele geçirip Karadeniz'e inmeye çalışan kuzey komşuydu. O antlaşmayı ve Azak Kalesi'ni hangi devletle yapmıştık?"},
            ],
            "Azak Kalesi 1700 İstanbul Antlaşması'yla Rus Çarlığı'na geçmişti.",
            "1711 Prut Savaşı'nı daha sonraki Avusturya ve Venedik mücadelelerinden ayırman düğümü çözüyor. 1700 İstanbul Antlaşması'yla Azak Kalesi'ni alarak Karadeniz'e inmek isteyen kuzey devletini bu bilgilerle netleştirebilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Fransa o dönemde genelde müttefikti, Lehistan da Prut'un konusu olsa bile asıl düşman değildi deyip B ve C'yi eledim."},
                {"role": "assistant", "content": "Diplomatik ilişkilerden giderek iki devleti yerinde elemişsin. Kalan devletlerden Avusturya ve Venedik'le mücadele Prut'tan sonra 1714-1718'de yaşandı; 1711'de Prut Nehri kıyısında Çar I. Petro'nun ordusunun kuşatıldığı devlet hangisiydi?"},
            ],
            "Çar I. Petro denince doğrudan kuzeydeki o çarlık ortaya çıkıyor.",
            "Çar I. Petro bağlantısını kurduğun anda Avusturya ve Venedik gibi sonraki yılların muhatapları da dışarıda kalıyor; 1711'de Prut Nehri kıyısında Osmanlı ordusuyla karşılaşan devlet hangisi oluyor?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Lehistan ile Rusya arasında kaldım; Prut Antlaşması'nda Lehistan'ın da adı geçiyor diye hatırlıyorum."},
                {"role": "assistant", "content": "1711 Prut Antlaşması'nda gerçekten Lehistan'ın Rus nüfuzundan kurtulması maddesi vardır; bunu doğru yakalamışsın. Bu maddenin kendisi bile Prut'ta Osmanlı'nın Lehistan'la değil, Lehistan'a müdahale eden hangi devletle savaştığını göstermez mi?"},
            ],
            "Lehistan'ı kurtaran taraf Osmanlı'ysa savaştığımız devlet Rus Çarlığı'ymış demek.",
            "Antlaşma maddesinden yola çıkarak tarafları ayırman isabetli; Lehistan bu savaşta Osmanlı'nın savaştığı taraf değil, müdahaleden korunmaya çalışılan ülkeydi. Bu durumda Prut Savaşı'nın asıl muhatabı iki seçenekten hangisidir?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Karlofça'da Mora'yı Venedik'e kaptırdığımız için 1711'de ilk olarak Venedik'e yürüdük deyip D'yi seçtim."},
                {"role": "assistant", "content": "Mora'yı geri almak için Venedik'le savaşıldığı bilgisi doğru ama tarihi 1714'tür; hatta Prut zaferi Osmanlı'yı umutlandırdığı için sonrasında Venedik'e savaş açılmıştır. O hâlde Venedik seferine cesaret veren 1711 Prut zaferi kime karşı kazanılmıştı?"},
            ],
            "Prut'taki başarı Venedik savaşının öncesindeyse Prut'ta savaşılan başka bir devletmiş.",
            "Neden-sonuç sırasını kurunca Venedik mücadelesi 1714'e taşındı; Osmanlı'ya sonraki seferler için cesaret veren 1711 Prut zaferinde Çar I. Petro komutasındaki ordu hangi devlete aitti?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E imiş. Prut zaferi Azak Kalesi'ni geri getirmiş ama Venedik'e karşı da özgüven vermiş demek ki."},
                {"role": "assistant", "content": "Çar I. Petro'nun Karadeniz'e inme siyaseti ve 1700'de Azak Kalesi'ni alması üzerine gerilen ilişkiler 1711 Prut Savaşı'na yol açtı; Sadrazam Baltacı Mehmed Paşa'nın Rus ordusunu kuşatmasıyla Azak geri alındı ve Lehistan Rus etkisinden kurtarıldı. Bu başarı sonraki Venedik ve Avusturya mücadelelerine de umut verdi."},
            ],
            "1711 Prut, 1714 Venedik ve 1716 Avusturya şeklinde sıraya dizilince çok anlaşılır oldu.",
            "1700 İstanbul Antlaşması'yla Azak Kalesi'ni alan Çar I. Petro'nun Karadeniz'e inme siyaseti gerilimi artırdığı için Osmanlı Devleti 1711 Prut Savaşı'nı E şıkkındaki Rusya'ya karşı yürütmüştür.",
        ),
    ],
    "licensed-00d5a5c7c4f86ae81918": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Parçada geçen Onlar Konseyi ve Üçler Konseyi hangi büyük savaş sonu toplantısının içindeydi?",
            "I. Dünya Savaşı sonunda yenilen devletlerle yapılacak barış antlaşmalarını görüşmek için Ocak 1919'da Fransa'da toplanan büyük konferansta kararlar Onlar Konseyi ve Üçler Konseyi gibi üst kurullarda alınıyordu. Yunanistan'a İzmir'in işgal yetkisinin verildiği bu Mayıs 1919 toplantısı seçenekler arasında hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Sevr'in taslağı San Remo'da çizildiği için İzmir işgal kararını da oraya bağladım ve C'yi seçtim."},
                {"role": "assistant", "content": "San Remo Konferansı'nın Osmanlı paylaşımıyla ilgili olduğunu bilmen önemli; fakat San Remo Nisan 1920'de toplandı, oysa Yunanlar İzmir'i 15 Mayıs 1919'da işgal etmişti. İşgalden hemen önce, Şubat-Mayıs 1919 arasında Lloyd George ve Venizelos'un katıldığı konferans hangisiydi?"},
            ],
            "İşgal Mayıs 1919'daysa 1920 tarihli San Remo'da verilmiş olamaz karar.",
            "1919 ile 1920 arasındaki bir yıllık fark San Remo'yu dışarıda bırakıyor; I. Dünya Savaşı'nın hemen ardından 1919 başında toplanan ve İzmir kararını alan konferans hangisiydi?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Mondros ateşkes, Lozan da savaşın en sonu olduğu için D ve E'yi baştan eledim."},
                {"role": "assistant", "content": "Ateşkesle son barış antlaşmasını ayırman çok sağlıklı. Kalan Londra, Paris ve San Remo arasından yalnızca biri Şubat-Mayıs 1919'da toplandı ve Venizelos ile Lloyd George'un İzmir kulisine sahne oldu; hangisiydi?"},
            ],
            "Londra 1921'de I. İnönü sonrasıydı, San Remo 1920'deyse 1919 başındaki tek toplantı Fransa'daydı.",
            "1920 ve 1921 toplantılarını kendi yıllarına yerleştirdiğinde 1919 Şubat-Mayıs ayları için tek bir merkez kalıyor; İzmir'in işgali kararının çıktığı yer orasıydı.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Londra ile Paris arasında kaldım; İngiltere başbakanı Lloyd George parçada başrolde diye Londra'ya da elim gidiyor."},
                {"role": "assistant", "content": "Lloyd George İngiltere başbakanı olarak elbette başroldeydi ama barış konferansı İngiltere'nin değil Fransa'nın başkentinde toplandı; Londra Konferansı ise iki yıl sonra, 1921'de TBMM ile toplandı. 1919 Mayıs'ındaki bu olay hangi şehirdeki barış konferansında yaşandı?"},
            ],
            "Başbakanın ülkesiyle toplantının yapıldığı başkenti karıştırmışım; 1919 Barış Konferansı Fransa'daydı.",
            "Başbakanın uyruğuyla toplantının toplandığı kenti ayırman karışıklığı gideriyor; Londra Konferansı 1921'de toplanırken İzmir kararının çıktığı 1919 Barış Konferansı Fransa'nın başkentinde düzenlendiğine göre doğru toplantı hangisi oluyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "İşgalden sonra Sevr ve paylaşım konuşulduğu için 1921'de Londra'da resmîleşti diye A şıkkını işaretledim."},
                {"role": "assistant", "content": "Parçadaki tarihlere dikkat edelim: Venizelos 3-4 Şubat 1919'da konuşuyor, Lloyd George 5 Mayıs 1919'da İzmir'in Yunanlara verilmesini öneriyor ve bundan on gün sonra işgal gerçekleşiyor. 1919'un ilk yarısında İtilaf Devletleri hangi barış konferansındaydı?"},
            ],
            "Parçadaki 1919 Şubat ve Mayıs tarihleri doğrudan ilk barış konferansını gösteriyormuş.",
            "Metindeki Şubat ve Mayıs 1919 tarihlerini takip ettiğinde Londra ve San Remo sonraki yıllara düşüyor; 1919'un ilk yarısında İzmir'in işgal kararının alındığı konferans hangisidir?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B şıkkı Parismiş. Demek İtalya'nın Batı Anadolu hamlesini kesmek için Yunanistan'ı öne sürmüşler."},
                {"role": "assistant", "content": "I. Dünya Savaşı sonrasında 1919'da toplanan Paris Barış Konferansı'nda İngiltere, güçlü bir İtalya yerine kendi etkisindeki Yunanistan'ı tercih ederek Lloyd George'un önerisiyle İzmir'in işgal hakkını Yunanistan'a verdi. Londra ve San Remo daha sonraki toplantılar, Mondros ve Lozan ise ateşkes ile son barış antlaşmasıdır."},
            ],
            "Onlar Konseyi ve Üçler Konseyi isimleri de bu konferansa aitmiş böylece.",
            "1919 başında Onlar Konseyi ve Üçler Konseyi gibi üst kurullarıyla toplanarak Lloyd George'un önerisi doğrultusunda İzmir'in işgal hakkını Yunanistan'a veren konferans B şıkkındaki Paris Barış Konferansıdır.",
        ),
    ],
    "licensed-daa6771facc72e1fd610": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Millî sınırların bütünlüğünden ilk kez genelgelerde mi yoksa kongrelerde mi söz edildi?",
            "Havza ve Amasya Genelgelerinde ulusun durumu ve direniş yöntemi ilan edilmişti; ancak vatan sınırlarının bölünmez bir bütün olduğu ilkesi ilk kez 23 Temmuz 1919'da toplanan bölgesel kongrede karar altına alındı. Seçenekler içinde o ilk kongre hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Millî sınırları tüm dünyaya duyuran belge Misak-ı Millî olduğu için ilk kez orada geçmiştir diye D'yi seçtim."},
                {"role": "assistant", "content": "Misak-ı Millî 1920'de Son Osmanlı Mebusan Meclisi'nde bu sınırları resmîleştiren belgedir; ancak soruda özellikle 'ilk kez' vurgusu yapılıyor. Misak-ı Millî'deki o temel ilke aylar önce 1919 yazında doğudaki hangi kongrenin birinci maddesiydi?"},
            ],
            "Misak-ı Millî Ocak 1920'deydi; ondan önce 1919 yazındaki ilk kongre kararı varmış.",
            "Resmî meclis metnine dönüşen belgeyle o ilkeyi ilk kez kayda geçiren kongreyi kronolojik sıraya koyduğun an cevap beliriyor. Sivas'tan önce toplanıp bu ilkeyi ilk kez kayda geçiren 1919 Temmuz'undaki kongre hangisidir?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Havza ve Amasya'da henüz sınır çizilmemişti, Misak-ı Millî de 1920 olduğu için sonradan geldi; o yüzden A, D, E'yi eledim."},
                {"role": "assistant", "content": "Genelgelerle 1920 tarihli meclis metnini çok iyi elemişsin. Geriye iki kongre kaldı: ikisinde de aynı cümle yer alıyor ama 'ilk kez' hangisinde karara bağlanıp ardından ikincisinde tüm yurdu kapsayacak şekilde onaylandı?"},
            ],
            "Önce doğu illeri için toplanan ilk kongrede karar alındı, Sivas'ta ise bu kararlar aynen genişletilip onaylandı.",
            "İki kongre arasındaki önce-sonra ilişkisini kurman 'ilk kez' vurgusunu doğrudan karşılıyor; kararın ilk olarak doğu illerini temsilen Temmuz 1919'da toplanan bölgesel kongrede alındığı böylece ortaya çıkıyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B ve C arasında kaldım; ikisinde de aynı vatan parçaları bütünlüğü kararı yazıyor."},
                {"role": "assistant", "content": "İkisinde de kararın yer alması öğrencilerin en sık takıldığı yerdir; fakat Sivas Kongresi Eylül 1919'da, bundan yaklaşık bir buçuk ay önce Temmuz-Ağustos 1919'da toplanan kongrenin kararlarını temel alıp tüm yurda mal etmiştir. İlk kez yazılan hangisi olur?"},
            ],
            "Sivas öncekini temel aldığına göre ilk kez Temmuz 1919'daki kongrede yazılmış olmalı.",
            "Kararın ilk kez kaleme alındığı toplantıyla onu tüm yurda mal eden ikinci toplantı arasındaki sırayı kurman düğümü çözüyor. Bu kronolojiye göre doğu illerini temsilen toplanan o ilk kongre hangisiydi?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Kurtuluş Savaşı'nın amacı ve programı Amasya Genelgesi'nde açıklandığı için vatan sınırları da ilk kez orada konmuştur deyip A'yı seçtim."},
                {"role": "assistant", "content": "Amasya Genelgesi'nde 'vatanın bütünlüğü, milletin bağımsızlığı tehlikededir' denilerek gerekçe belirtildi ama 'millî sınırlar' kavramı ve birinci madde hâlinde sınırların bölünmezliği henüz o genelgede geçmedi. İlk kez 'millî sınırlar' ifadesinin kullanıldığı kongre hangisiydi?"},
            ],
            "Amasya sadece 'vatanın bütünlüğü tehlikede' diyormuş, 'millî sınırlar içinde' maddesi sonraymış.",
            "Amasya'daki genel ifade ile 'millî sınırlar içinde bulunan vatan' maddesi arasındaki ince ayrımı yakaladın; manda ve himayenin de ilk kez reddedildiği Temmuz 1919 kongresi hangisidir?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B imiş. Erzurum Kongresi'nde başka hangi ilkler vardı?"},
                {"role": "assistant", "content": "23 Temmuz-7 Ağustos 1919 tarihli Erzurum Kongresi'nde 'Millî sınırlar içinde bulunan vatan bir bütündür, bölünemez' ilkesi ile manda ve himayenin reddi ilk kez kararlaştırıldı ve dokuz kişilik Heyet-i Temsiliye seçildi. Sivas Kongresi bu kararları tüm yurda yaydı, Misak-ı Millî ise mecliste son şeklini verdi."},
            ],
            "Amasya ve Havza da kongrelerden önceki genelgeler olarak başta yer alıyormuş.",
            "Millî sınırlar içinde bulunan vatanın bölünmez bir bütün olduğu kararı Sivas Kongresi ile Misak-ı Millî'den önce ilk kez Temmuz 1919'da toplanan B şıkkındaki Erzurum Kongresi'nde alınmıştır.",
        ),
    ],
    "licensed-76be33dc2a1c14e63f41": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Şapka Kanunu ve saat-takvim değişiklikleri Atatürk İlkelerinden hangisinin doğrudan tanımına giriyor?",
            "Atatürk ilkeleri içinde eski kurumları kaldırıp yerine çağdaş, uluslararası uyuma ve akılcı yaşam düzenine uygun yenilikler getirmeyi esas alan ilke vardır. Seçenekler arasında özellikle bu sürekli çağdaşlaşma ve yenileşme ilkesini ifade eden seçenek hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Tekke, zaviye ve türbeler dinî alanla ilgili olduğu için cevap millî yaşamı koruyan başka ilkelerdir deyip Milliyetçilik veya Halkçılık düşündüm."},
                {"role": "assistant", "content": "Tekke ve zaviyelerin kapatılmasında laiklik yönü güçlüdür ama burada devletçilik, milliyetçilik, cumhuriyetçilik, halkçılık ve bir başka ilke arasından seçim yapman gerekiyor; üstelik Şapka Kanunu ile takvim, saat ve ölçüler doğrudan çağdaş dünyaya uyum ve yenileşmeyi hedefliyor. Üçünü birden doğrudan kapsayan ilke hangisi olur?"},
            ],
            "Üçü birden eski alışkanlıkları değiştirip çağdaş normlara geçme yenilikleri olduğuna göre doğrudan yenilikçi ilkeymiş.",
            "Takvim, saat ve şapka gibi adımların eski alışkanlıkları değiştirip çağdaş normlara geçişi temsil ettiğini yakaladın; üstelik burada laiklik seçeneği de verilmediğine göre tüm bu yeniliklerin ortak ilkesi hangisi oluyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Ekonomik olmadığı için Devletçilik, yönetim seçimi olmadığı için Cumhuriyetçilik elenir diyerek A ve C'yi attım."},
                {"role": "assistant", "content": "Ekonomi ve siyasal rejimle ilgili iki ilkeyi yerinde elemişsin. Kalanlar içinde tekke-zaviye, şapka, takvim, saat ve ölçülerin ortak yönü millî köken veya toplumsal eşitlikten çok, toplumu çağdaş uygarlık seviyesine taşıyan köklü yenilikler olması değil mi?"},
            ],
            "Hepsi toplumsal hayatı modernleştirip Batı normlarıyla uyumlu hâle getiren inkılaplar o zaman.",
            "Doğru yorumladın; tekke-zaviye, şapka, takvim, saat ve ölçü değişikliklerinin toplumu eski kalıplardan çıkarıp çağdaş uygarlığa uyarlaması doğrudan hangi Atatürk ilkesiyle bağlantılıdır?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "İnkılapçılık ile Halkçılık arasında kaldım; tekke ve şapka halkın yaşamıyla ilgili değil mi?"},
                {"role": "assistant", "content": "Her inkılap elbette halkın gündelik yaşamını etkiler ama Halkçılık daha çok eşitlik, ayrıcalıksız toplum ve sosyal devletle ilgilidir. Oysa takvim, saat, ölçü birimleri, şapka ve çağdaş yaşam biçimine geçiş doğrudan hangi ilkenin temel konusu sayılır?"},
            ],
            "Eşitlikten ziyade modernleşme ve eskiyi yenisiyle değiştirme ön plandaysa İnkılapçılık daha doğrudan oluyor.",
            "Halkçılığın toplumsal eşitlik odağıyla çağdaşlaşma ve yenileşme odağını birbirinden ayırman isabetli bir çerçeve kuruyor. Verilen üç düzenlemenin ortak paydasını doğrudan bu dinamik değişim anlayışında birleştirebilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Şapka ve tekke kanunları Türk toplumuna özgü kimliği pekiştirdiği için doğrudan Milliyetçilik ilkesidir deyip D'yi seçtim."},
                {"role": "assistant", "content": "Tam aksine, uluslararası takvim (Miladi takvim), saat ve metre-kilo gibi uluslararası ölçü birimlerinin kabulü kendi yerel kalıplarımızda kalmak için değil, çağdaş dünyayla uyumu sağlamak içindi. Bu köklü modernleşme ve çağdaşlaşma adımları seçeneklerdeki hangi ilkede toplanır?"},
            ],
            "Uluslararası takvim ve ölçüler kendi yerel ölçülerin yerine dünya standardına geçmekmiş demek ki.",
            "Bu ayrıntıyı fark edince yerel kimlik vurgusu geri planda kalıyor; eski kurumların kaldırılıp çağdaş dünya düzenine uyum sağlanması doğrudan hangi Atatürk ilkesinin temel amacıdır?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B imiş, yani İnkılapçılık. Laiklik seçeneği olsaydı da mı bu üçü İnkılapçılıkta birleşirdi?"},
                {"role": "assistant", "content": "Tekke, zaviye ve türbelerin kapatılmasında laiklik yönü de bulunur ama takvim, saat ve ölçülerin uluslararası standartlara uyarlanmasıyla Şapka Kanunu doğrudan çağdaşlaşma ve toplumun yenileşmesini amaçladığı için üçünün birden ortak doğrudan ilkesi İnkılapçılıktır."},
            ],
            "Zaten şıklarda laiklik de olmadığı için üçünü bağlayan tek ortak ilke bu kalıyormuş.",
            "Tekke ve zaviyelerin kapatılması, Şapka Kanunu ve uluslararası takvim, saat ile ölçü birimlerinin kabulü eski kurumları değiştirerek toplumu çağdaşlaştırmayı amaçladığı için ortak ilke B şıkkındaki İnkılapçılıktır.",
        ),
    ],
    "licensed-ac57daf0edcf8855af96": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Atatürk'ün Musul için 'hudutlarımız dahilindedir' derken dayandığı temel belge hangisiydi?",
            "Atatürk'ün Lozan sonrası da Musul vilayetini sınırlarımız içinde sayması, 1920'de ilan edilen ve Mondros mütareke sınırlarını temel alan Misak-ı Millî kararlarından kaynaklanır. Verilen üç öncülü, yani ulusal sınırları savunmayı ve manda-himaye kavramını buna göre tek tek gözden geçir.",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Musul'da büyük devletlerle müzakere edildiği için manda ve himayeyi de dikkate almış olabilir diye II'yi aldım."},
                {"role": "assistant", "content": "Manda ve himaye güçlü devletlerin başka ulusları koruma bahanesiyle yönetimine el koyması sistemidir ve Millî Mücadele'nin başından itibaren kesinlikle reddedilmiştir. Atatürk'ün 'hiçbir suretle terk edemeyiz' demesi bir manda düzenini kabul etmek midir yoksa bağımsız millî sınırları savunmak mıdır?"},
            ],
            "Manda ve himaye tam bağımsızlığın zıddıymış, 'terk edemeyiz' sözü tam tersine bağımsızlık ve toprak sahiplenmesiymiş.",
            "Manda ve himayenin anlamını hatırlayınca II numaralı öncül kendiliğinden dışarıda kalıyor. Ulusal sınır kararını ve millî birlik duygusunu temsil eden öncülleri değerlendir.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Musul Misak-ı Millî sınırı içinde sayıldığı için I kesin doğru ama milliyetçilik ırk temelindedir diye III'ü almadım."},
                {"role": "assistant", "content": "Atatürk milliyetçiliği ırkçı bir çizgi değil, vatan bütünlüğünü ve milletin kendi sınırları içinde bağımsız yaşama iradesini savunan bir ilkedir; Musul'u 'hudutlarımız dâhilinde' görerek terk etmeyi reddetmek de doğrudan bu ulusal egemenlik ve vatan bilinciyle örtüşmez mi?"},
            ],
            "Atatürk milliyetçiliği vatan topraklarına ve millet sınırlarına sahip çıkmayı da içeriyorsa III de giriyor.",
            "Milliyetçilik ilkesinin vatan bütünlüğüyle bağını kurduğunda eksik kalan halka yerine oturuyor. Dış güdüm anlamına gelen manda ve himaye anlayışını dışarıda bırakıp yalnızca bu iki ölçütü bir arada tutabilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Yalnız I ile I ve III arasında kaldım; cümle doğrudan sınırları andığı için sadece Misak-ı Millî yetmez mi?"},
                {"role": "assistant", "content": "Metindeki 'hudutlarımız dahilindedir' ve 'hiçbir suretle terk edemeyiz' vurgusu elbette Misak-ı Millî belgesine dayanır; ama Misak-ı Millî'nin kendisi hangi Atatürk ilkesinin dış politikadaki somut ifadesidir?"},
            ],
            "Misak-ı Millî doğrudan milletin bağımsızlığını ve vatan bütünlüğünü savunduğu için milliyetçilikle doğrudan ilgiliymiş.",
            "Ulusal sınırları çizen belgeyle o belgenin dayandığı temel ilkeyi birlikte ele alman doğru bir bütünlük sağlıyor. Manda düşüncesini eledikten sonra bu iki unsurun birlikte yer aldığı yanıtı netleştirebilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Manda ve himaye de dönemin uluslararası sistemi olduğu için üçü birden dikkate alınmıştır deyip E'yi işaretledim."},
                {"role": "assistant", "content": "Bir kavramı 'dikkate almak', Atatürk'ün o anlayışı kendi politikasında benimsediği veya esas aldığı anlamına gelir; oysa Erzurum ve Sivas'tan beri manda ve himaye Türkiye tarafından kesin biçimde reddedilmişti. Türkiye'nin kendi egemenlik ve toprak anlayışını yansıtan diğer iki öncül hangileridir?"},
            ],
            "Yani manda sistemi gündemde var diye Atatürk'ün benimsediği anlayış sayılmazmış.",
            "Atatürk'ün kesin biçimde reddettiği sömürgeci manda düzenini benimsediği bir ilke gibi almamak gerekir; Musul'u vatan toprağı sayan duruşu açıklayan iki millî ilke hangileridir?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm D çıktı. Musul için Lozan'dan sonra da görüşme yapılmış mıydı?"},
                {"role": "assistant", "content": "Lozan'da çözülemeyen Musul Sorunu için 19 Mayıs 1924'te Haliç Konferansı toplandı ve Türkiye Misak-ı Millî gereği Süleymaniye, Musul ile Kerkük'ün kendi sınırları içinde kalmasını istedi. Bu tutum Misak-ı Millî ve milliyetçilik anlayışına dayanır; manda ve himaye ise her zaman reddedilmiştir."},
            ],
            "Hem I hem III aynı ulusal duruşu ifade ediyormuş demek ki.",
            "Atatürk'ün Musul'u 'hudutlarımız dahilindedir' diyerek sahiplenmesi ulusal sınırları çizen Misak-ı Millî ile vatan bütünlüğünü savunan Milliyetçiliğe dayandığından, manda ve himayeyi dışarıda bırakan I ve III (D şıkkı) doğru yanıttır.",
        ),
    ],
    "licensed-bce10c71a276eb61ad96": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Mustafa Kemal I. Dünya Savaşı boyunca hangi cephelerde görev almıştı hatırlamıyorum.",
            "Mustafa Kemal I. Dünya Savaşı boyunca üç cephede görev yaptı: 1915'te Çanakkale'de, 1916'da Ruslara karşı Muş ve Bitlis'i geri aldığı doğudaki cephede ve 1917-1918'de Suriye-Filistin hattında. Seçenekler içinde bu üç cepheden yalnızca biri yer alıyor; diğer dördünü ele.",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Suriye-Filistin ile Kanal Cephesi aynı güney bölgesi gibi gelince A şıkkını seçtim."},
                {"role": "assistant", "content": "Aynı coğrafi hatta olsalar da kronoloji ve komutanlar farklıdır: Kanal Cephesi'ni 1915'te Cemal Paşa yönetti; Mustafa Kemal ise 1917'de İngiliz ilerleyişi üzerine daha kuzeydeki Suriye-Filistin Cephesi'nde 7. Ordu ve Yıldırım Orduları komutanı oldu. Bu yüzden Kanal'ı bırakıp onun 1916'da doğrudan 16. Kolordu komutanı olarak gittiği cephe hangisiydi?"},
            ],
            "Kanal 1915'te Cemal Paşa'daymış, Mustafa Kemal Çanakkale'den sonra 1916'da başka cepheye gitmiş.",
            "Güneydeki cephelerin isim ve yıl farkını netleştirdin; Çanakkale'den sonra 1916'da 16. Kolordu Komutanı olarak Muş ve Bitlis'i Rus işgalinden kurtardığı cephe hangisiydi?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Yemen-Hicaz'da Fahreddin Paşa vardı, Makedonya ve Irak'ta da Mustafa Kemal savaşmadı diye B, C, E'yi eledim."},
                {"role": "assistant", "content": "Medine Müdafaası'yla bilinen Fahreddin Paşa'yı ve diğer cepheleri doğru ayırmışsın. Kalan Kanal ve diğer cephe arasında Mustafa Kemal'in 1916'da 16. Kolordu Komutanı olarak görev yaptığı hangisidir?"},
            ],
            "Kanal'da olmadığına göre 1916'daki Muş-Bitlis cephesi olan kalıyor.",
            "Kanal Cephesi'nde görev almadığını ayırdığında geriye 1916'da Muş ve Bitlis'in geri alındığı cephe kalıyor; Mustafa Kemal'in I. Dünya Savaşı'ndaki üç cephesinden seçeneklerde yalnızca o var.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Irak ile Kafkas arasında kaldım; Irak'ta da Rus veya İngilizlere karşı çarpışılmıştı diye hatırladım."},
                {"role": "assistant", "content": "Irak Cephesi'nde Halil Paşa ve İngilizlere karşı Kut'ül-Amâre zaferi vardır ama Mustafa Kemal o cephede hiç bulunmadı. Mustafa Kemal 1915 Çanakkale'den hemen sonra 1916'da 16. Kolordu ile hangi cephede görevlendirildi?"},
            ],
            "Kut'ül-Amâre Halil Paşa'nındı doğru; Mustafa Kemal'in Muş ve Bitlis'i aldığı yer öbür cepheydi.",
            "Kut'ül-Amâre mücadelesini Halil Paşa ile eşleştirip ayırdığında tablo netleşiyor. Mustafa Kemal'in 1916'da 16. Kolordu ile Muş ve Bitlis'i Rus işgalinden kurtardığı cephe hangisi olur?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Makedonya Balkanlarda doğduğu yere yakın olduğu için Mustafa Kemal kesin orada savaşmıştır deyip E'yi seçtim."},
                {"role": "assistant", "content": "Selanik kökenli olması Balkan Savaşları dönemindeki görevleriyle ilişkilendirilebilir ama I. Dünya Savaşı'nda Osmanlı'nın yardıma asker gönderdiği Makedonya veya Galiçya cephelerinde Mustafa Kemal yer almadı. Onun I. Dünya Savaşı'nda sırasıyla görev yaptığı Çanakkale, Suriye-Filistin ve üçüncü cepheden hangisi şıklarda yazılı?"},
            ],
            "Galiçya ve Makedonya yardım cepheleriymiş, Mustafa Kemal oraya gönderilmemiş.",
            "Doğduğu bölge yerine I. Dünya Savaşı'ndaki gerçek atamalarına bakınca Makedonya ve Galiçya elendi; Mustafa Kemal'in 1916'da 16. Kolordu ile görev yaptığı cephe hangisidir?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm D çıkmış. Yani I. Dünya Savaşı'ndaki üç cephesi Çanakkale, Kafkas ve Suriye-Filistin miydi?"},
                {"role": "assistant", "content": "Mustafa Kemal I. Dünya Savaşı'nda 1915'te Çanakkale'de Anafartalar Grup Komutanı, 1916'da Kafkas Cephesi'nde 16. Kolordu Komutanı (Muş ve Bitlis'i geri alarak), 1917-1918'de ise Suriye-Filistin Cephesi'nde 7. Ordu ve Yıldırım Orduları Grup Komutanı olarak görev yaptı. Seçeneklerde bunlardan yalnızca Kafkas Cephesi yer alıyor."},
            ],
            "Kanal, Yemen-Hicaz, Irak ve Makedonya'da hiç görev almamış böylece.",
            "Mustafa Kemal I. Dünya Savaşı'nda yalnızca Çanakkale, Kafkas ve Suriye-Filistin cephelerinde görev aldığı ve 1916'da Muş ile Bitlis'i Ruslardan geri aldığı için seçenekler arasındaki doğru cephe D şıkkındaki Kafkas'tır.",
        ),
    ],
    "licensed-9b7f3ad9e94037078f1f": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "I. İnönü Savaşı'ndan sonra çok fazla olay oldu; hangisi doğrudan İtilaf Devletleri ile TBMM arasındaydı?",
            "I. İnönü zaferinin ardından Teşkilât-ı Esasiye ve İstiklâl Marşı iç gelişmeler olarak kabul edildi, Afganistan ve Sovyet Rusya ile antlaşmalar doğu ilişkileriydi. İtilaf Devletleri ise Sevr'i küçük değişikliklerle kabul ettirmek için 21 Şubat 1921'de TBMM'yi İtalya aracılığıyla uluslararası bir toplantıya davet etti; bu uluslararası toplantının adı seçeneklerden hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "I. İnönü'nün hemen ardından Moskova Antlaşması da imzalandığı için A şıkkını işaretledim."},
                {"role": "assistant", "content": "Moskova Antlaşması'nın 16 Mart 1921'de yani tam da I. İnönü Zaferi'nden sonra imzalandığı doğrudur; fakat soru köküne tekrar bak: antlaşmanın Sovyet Rusya ile mi yoksa 'İtilaf devletleri ve TBMM arasında' mı yaşandığını soruyor?"},
            ],
            "Soru özellikle İtilaf Devletleri ve TBMM arasındakini soruyormuş; Sovyet Rusya İtilaf Devleti değildi ki!",
            "Soru kökündeki taraf kısıtını yakaladın: Bolşevik Rusya İtilaf grubunda değildi. I. İnönü sonrasında İngiltere, Fransa ve İtalya'nın İtalya aracılığıyla TBMM'yi masaya çağırdığı toplantı hangisidir?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "San Remo I. İnönü'den önce, Mudanya Büyük Taarruz sonrası, Ankara Antlaşması da Sakarya sonrasıydı diye C, D ve E'yi eledim."},
                {"role": "assistant", "content": "Diğer üç diplomatik gelişmenin savaş kronolojisini kusursuz kurmuşsun. Kalan iki gelişmeden ikisi de I. İnönü Zaferi sonrasındadır; bunlardan hangisi Sovyet Rusya yerine doğrudan İtilaf Devletleriyle yaşanmıştır?"},
            ],
            "Moskova Sovyet Rusya'yla yapıldığına göre İtilaf Devletleriyle olan diğer toplantı kalıyor.",
            "Hem I. İnönü sonrası tarih süzgecini hem de İtilaf Devletleri taraf süzgecini uyguladın; TBMM'nin katılıp Misak-ı Millî'yi dünyaya duyurduğu o konferans hangisi oluyor?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B seçeneğindeki konferansla E seçeneğindeki Ankara Antlaşması arasında kaldım, ikisinde de İtilaf devletleri yok mu?"},
                {"role": "assistant", "content": "Ankara Antlaşması Fransa ile yapıldığı için taraflar uyuyor gibi görünür ama hangi savaştan sonra imzalandığına bakalım: Ankara Antlaşması 20 Ekim 1921'de Sakarya Zaferi'nin ardından imzalandı. Oysa 21 Şubat-12 Mart 1921'de doğrudan I. İnönü sonrasında gerçekleşen hangisidir?"},
            ],
            "Ankara Antlaşması Sakarya sonrasındaymış; I. İnönü'den hemen sonra Şubat 1921'de yapılan öbürüymüş.",
            "İki zaferin diplomatik sonuçlarını ayırman aradaki karışıklığı bitiriyor; Ankara Antlaşması'nı Sakarya sonrasına bıraktığında Şubat 1921'deki konferans seçenekler arasından kendiliğinden öne çıkıyor.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Mudanya Ateşkesi de Yunan savaşının ardından İtilaf Devletleriyle yapıldığı için D şıkkı doğru olur dedim."},
                {"role": "assistant", "content": "Mudanya Ateşkesi'nin İtilaf Devletleriyle yapıldığı doğrudur ama o Ekim 1922'de Büyük Taarruz'un zaferinden sonra gerçekleşti. Oysa burada düzenli ordunun ilk savunma savaşı olan I. İnönü (Ocak 1921) sonrasında TBMM'nin davet edildiği toplantı soruluyor."},
            ],
            "İlk savunma savaşı sonrasıysa 1922 değil 1921 başıymış, Mudanya çok sonraymış.",
            "Savaş sırasını hatırladığında Büyük Taarruz sonrasındaki 1922 ateşkesi dışarıda kalıyor; I. İnönü Zaferi sonrasında TBMM'nin İtalya aracılığıyla davet edildiği konferans hangisidir?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B imiş, Londra Konferansı. İtilaf Devletleri TBMM'yi hem İstanbul'la birlikte çağırıp ikilik çıkarmak istemiş miydi?"},
                {"role": "assistant", "content": "I. İnönü Zaferi'nin ardından toplanan Londra Konferansı'na İtilaf Devletleri hem İstanbul Hükûmetini hem de İtalya aracılığıyla TBMM'yi çağırarak aradaki uyuşmazlıktan yararlanıp Sevr'i kabul ettirmeyi umdu. TBMM ise Misak-ı Millî'yi dünyaya duyurmak için katıldı; Moskova Rusya ile, Ankara Sakarya'dan, Mudanya Büyük Taarruz'dan sonra ve San Remo 1920 öncesindedir."},
            ],
            "İstanbul Hükûmeti adına Tevfik Paşa'nın sözü TBMM'ye bırakması da bu konferanstaydı değil mi?",
            "I. İnönü Zaferi'nin ardından İtilaf Devletleri Sevr'i küçük değişikliklerle kabul ettirmek amacıyla TBMM temsilcilerini İtalya aracılığıyla davet ettiği için, iki taraf arasında yaşanan gelişme B şıkkındaki Londra Konferansı'nın toplanmasıdır.",
        ),
    ],
    "licensed-05d13a32c680ec2cfb21": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Türkiye savaş neredeyse bitmişken Şubat 1945'te neden Almanya ve Japonya'ya savaş ilan etti?",
            "Türkiye savaş boyunca fiilî çatışmanın dışında kalmıştı; ancak Yalta Konferansı kararlarına göre 1 Mart 1945'e kadar Mihver Devletlere savaş ilan eden ülkeler San Francisco Konferansı'na çağrılıp savaş sonrası düzeni kuracak yeni uluslararası örgütün kurucu üyesi olabilecekti. Bu örgütlenme kararı seçenekler arasında hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Sovyetlerin Boğazlar isteği Türkiye'yi korkuttuğu için B şıkkındaki Sovyet etkisinin artması sebep oldu dedim."},
                {"role": "assistant", "content": "Sovyet baskısının Türkiye'yi Batı yanında yer almaya ittiği doğrudur; fakat dikkat edersen soru özellikle Şubat 1945'teki resmî savaş ilanının nedenini soruyor. 1 Mart 1945 sınırını koyarak San Francisco'da kurulacak teşkilata girmek için savaş ilanını şart koşan karar seçeneklerden hangisidir?"},
            ],
            "Yani Şubat 1945 tarihi doğrudan 1 Mart 1945 üye olma şartına yetişmek içinmiş!",
            "23 Şubat 1945 tarihinin tam da 1 Mart son tarihinin bir hafta öncesi olduğunu gördün. Türkiye'nin kurucu üye olmayı hedeflediği bu uluslararası örgüt kararı hangisidir?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Nürnberg mahkemeleri, Almanya'nın işgal bölgeleri ve Japonya'nın teslimi savaş bittikten sonra olduğu için A, C, D'yi eledim."},
                {"role": "assistant", "content": "Savaş sonu olaylarını tarih sırasıyla çok sağlam eledin. Kalan iki seçenek arasında 23 Şubat 1945'teki bu kâğıt üzerindeki savaş ilanının asıl somut getirisi Doğu Avrupa meselesi miydi yoksa yeni dünya düzenini kuracak teşkilatta asli üye koltuğu kapmak mıydı?"},
            ],
            "1 Mart'tan önce savaş açanları San Francisco Konferansı'na alacaklardı, asli üye olmak için yapılmış.",
            "San Francisco Konferansı şartını hatırlaman o savaş ilanının gerçek amacını açıklıyor; Doğu Avrupa'daki gelişmelerden ziyade savaş sonrası kurulacak küresel örgüte kurucu üye olma hedefi belirleyiciydi.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B seçeneği ile E seçeneği arasında kaldım; Sovyetlerin baskısı da savaş sonrası Batı'yla yan yana durmamızı gerektirmişti."},
                {"role": "assistant", "content": "Sovyet tehdidi Türkiye'nin savaş sonrası Batı blokuyla yakınlaşmasının genel arka planıdır; ancak 23 Şubat 1945'te tam olarak '1 Mart 1945'e kadar Mihverlere savaş açma' takvimini belirleyen şey, yeni kurulacak örgütün San Francisco'daki kurucu toplantısına asli üye olarak çağrılmaktı. İkisinden hangisi doğrudan Şubat 1945 ilanını açıklar?"},
            ],
            "23 Şubat tarihi doğrudan 1 Mart şartıyla açıklanıyor; Doğu Avrupa daha uzun vadeli bir kaygıymış.",
            "Uzun vadeli dış politika kaygısıyla Şubat 1945'teki acil takvim şartını birbirinden ayırman önemli bir ayrım. Türkiye'nin savaş ilanı doğrudan San Francisco'da temelleri atılacak yeni küresel yapının hangi kararına dayanıyordu?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Almanya zaten bölünüp işgal bölgelerine ayrıldığı için yenilgi kesinleşince savaşa girdik diye C'yi işaretledim."},
                {"role": "assistant", "content": "Almanya'nın işgal bölgelerine bölünmesi savaşın Mayıs 1945'te resmen bitmesi ve Potsdam sonrasında uygulamaya kondu; Türkiye ise Şubat 1945'te fiilen asker göndermeden sadece San Francisco'da kurulacak yeni küresel teşkilatın kurucu üyeleri arasına girmek için savaş ilan etti. Hangi karardan söz ediyoruz?"},
            ],
            "Asker bile göndermeden sadece kurucu üye olma şartını yerine getirmekmiş yani.",
            "Savaşa fiilen asker gönderilmediğini hatırlamak, adımın askerî değil diplomatik bir üyelik hedefi taşıdığını gösteriyor. Bu doğrultuda Türkiye'yi 1 Mart 1945 öncesinde harekete geçiren temel karar hangisiydi?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıktı, Birleşmiş Milletlerin kurulma kararı. San Francisco Konferansı da bunun için miydi?"},
                {"role": "assistant", "content": "Yalta'da 1 Mart 1945'e kadar Mihver Devletlere savaş ilan eden ülkelerin Birleşmiş Milletlerin kurucu konferansı olan San Francisco Konferansı'na katılabileceği kararlaştırılmıştı. Türkiye de bu örgütün asli üyeleri arasında yer alabilmek için 23 Şubat 1945'te savaşa fiilen girmeden Almanya ve Japonya'ya savaş ilan etti."},
            ],
            "Tam bir hafta kala yetişilmiş demek ki, Nürnberg ve Japonya teslimi de sonrasına kalıyormuş.",
            "1 Mart 1945'e kadar Mihver Devletlere savaş ilan eden ülkelerin San Francisco Konferansı'na çağrılması şartı konulduğu için Türkiye'nin Şubat 1945'teki savaş ilanında etkili olan gelişme E şıkkındaki Birleşmiş Milletlerin kurulma kararıdır.",
        ),
    ],
    "licensed-18ee8c495e7797e1a5df": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Anadolu'daki Neolitik yerleşimlerle Hitit veya Tunç Çağı yerleşimlerini nasıl ayıracağım?",
            "Neolitik (Cilalı Taş) Çağ, tarım ve yerleşik hayatın başladığı yazı öncesi ilk köy dönemidir; Çatalhöyük, Çayönü, Cafer Höyük, Aşıklı Höyük ve Hacılar bu döneme aittir. Seçeneklerden biri ise tarihsel yazı ve ticaret kolonileri çağıyla, yani Hititlerin ilk izlerinin görüldüğü Neşa kentiyle özdeş olan merkezdir; bu yerleşim hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Aşıklı Höyük adını çok bilmediğim için eski taş devrinde kalmıştır sanıp D'yi seçtim."},
                {"role": "assistant", "content": "Aşıklı Höyük (Aksaray), Konya Çatalhöyük, Diyarbakır Çayönü ve Malatya Cafer Höyük ile birlikte Anadolu'nun başlıca Neolitik Çağ yerleşimleri arasındadır. Buna karşılık Asur ticaret kolonileriyle Anadolu'da yazıyı başlatan ve MÖ XX. yüzyılda Hititlerin Neşa diye andığı tarihî merkez hangisidir?"},
            ],
            "Asur tabletlerinin bulunduğu yer Kültepe'ydi! O zaman Cilalı Taş değil, Tarihî Çağlar başlangıcıymış.",
            "Asur tabletleriyle yazının Anadolu'ya ilk girdiği merkezi hatırlaman çağ ayrımını hemen netleştiriyor; Tarihî Çağlar'a ait olan bu yer doğal olarak Neolitik liste içinde yer almaz.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Çatalhöyük ve Çayönü en meşhur Neolitik merkezler olduğu için A ve B kesin Neolitik; diğer üçünden hangisi sonradan kuruldu emin olamadım."},
                {"role": "assistant", "content": "En tanınmış ikisini yerinde elemişsin. Kalan üç yerden Aksaray Aşıklı Höyük ile Malatya Cafer Höyük de tıpkı Çatalhöyük gibi tarım devrimiyle kurulan Neolitik köylerdir. Öte yandan Kayseri yakınlarındaki bir merkezde Asurlu tüccarların çivi yazılı tabletleri ve Hititlerin Neşa dediği ilk şehir katmanı çıkmıştı; hangisidir?"},
            ],
            "Çivi yazılı tabletler çıktığına göre o yer Neolitik yani tarih öncesi olamaz, Kültepe kalıyor.",
            "Yazının varlığını ölçü alman sağlam bir ayraç oldu: Neolitik Çağ yazı öncesi köy dönemi olduğuna göre, Asur ticaret tabletlerinin ve Neşa kentinin bulunduğu yerleşim hangisi kalıyor?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Cafer Höyük ile Kültepe arasında kaldım; adında höyük geçenleri karıştırıyorum."},
                {"role": "assistant", "content": "Adlandırmalar birbirine benzese de dönem farkı çok keskindir: Malatya'daki Cafer Höyük Anadolu'daki başlıca Neolitik Çağ yerleşimlerindendir. Buna karşılık Kayseri'deki Kültepe (Neşa), MÖ 2. binyılda Hititlerin ilk izlerini ve Asur ticaret tabletlerini barındırır; hangisi Neolitik değildir?"},
            ],
            "Neşa diye bilinen ve Hititlerle Asur ticaretine bağlı olan yer Cafer Höyük değilmiş.",
            "Tarih öncesi bir tarım köyü ile Hititlerin ilk izlerini ve Asur ticaret belgelerini barındıran merkezi birbirinden ayırdın. Buna göre Neolitik Çağ dışındaki bu yerleşim hangisi olur?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Çayönü ilk üreticiliğe geçiş yeri olduğu için tam Neolitik sayılmaz, Mezolitik'tir diye B'yi işaretledim."},
                {"role": "assistant", "content": "Çayönü tam da tarım devrimiyle yerleşik köy hayatına geçilen Neolitik Çağ'ın Anadolu'daki en erken ve temel yerleşimlerinden biridir. Sorunun istediği şey ise tarih öncesi Neolitik dönemden tamamen başka bir çağa, MÖ XX. yüzyılda yazının ve Hititlerin görüldüğü Neşa kentine ait merkezdir; seçeneklere yeniden bak."},
            ],
            "Çayönü zaten Neolitik başlangıcıysa dışarıda kalan yazılı Hitit dönemi şehriymiş.",
            "Çayönü'nün ilk üreticiliğe geçişle Neolitik Çağ'a dâhil olduğunu ayırınca geriye tarih öncesi değil, Anadolu'da yazının başladığı döneme ait merkez kalıyor.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıktı, Kültepe. Buraya tarihçiler Neşa da diyordu değil mi?"},
                {"role": "assistant", "content": "Konya Çatalhöyük, Diyarbakır Çayönü, Malatya Cafer Höyük ve Aksaray Aşıklı Höyük Anadolu'daki başlıca Neolitik Çağ yerleşimleridir. Hititlerin ilk izlerinin görüldüğü ve eski adı Neşa olan Kültepe ise MÖ XX. yüzyıla uzanan Tunç Çağı ve Asur Ticaret Kolonileri dönemine ait olduğu için Neolitik sayılmaz."},
            ],
            "Yazı öncesi köylerle MÖ 2000 sonrası koloni merkezi hemen ayrılıyor böylece.",
            "Çatalhöyük, Çayönü, Cafer Höyük ve Aşıklı Höyük Neolitik Çağ yerleşimleriyken Asur ticaret tabletlerinin bulunduğu ve Hititlerin Neşa diye andığı E şıkkındaki Kültepe Tarihî Çağlara ve Tunç Çağına aittir.",
        ),
    ],
    "licensed-77d27b00bff346189bdc": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Zâtü's-savârî Savaşı nasıl bir savaştı, hangi halife döneminde oldu?",
            "Zâtü's-savârî (Direkler Savaşı), Hz. Osman döneminde kurulan ilk İslam donanmasının 654'te İskenderiye açıklarında Doğu Roma donanmasını yenerek Doğu Akdeniz üstünlüğünü kırdığı büyük deniz zaferidir. Seçeneklerde Hz. Muhammed dönemine, Emevilere ve Eyyubilere ait diğer dört savaşı buna göre ele.",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Mute Savaşı Doğu Roma ile ilk savaş olduğu için Dört Halife Dönemi'nde Hz. Ebubekir başlattı sanıp A dedim."},
                {"role": "assistant", "content": "Mute'nin Doğu Roma ile yapılan ilk savaş olması nedeniyle karıştırılması çok doğal; fakat Mute 629 yılında, yani henüz Hz. Muhammed hayattayken Gassaniler üzerine gönderilen ordunun Doğu Roma ile karşılaşmasıdır. Hz. Ebubekir'le başlayan Dört Halife Dönemi'ne (632-661) ait olan deniz zaferini bulabilir misin?"},
            ],
            "Mute 629'daysa Hz. Muhammed dönemindeymiş; 632 sonrası Dört Halife devrine girmiyormuş.",
            "Mute Savaşı'nı 629'a yani Hz. Muhammed dönemine yerleştirdiğinde Dört Halife Dönemi'ne girmeyen olay eleniyor; 654 yılında Hz. Osman donanmasının Doğu Roma'ya karşı kazandığı deniz zaferi hangisidir?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Puvatya ve Kadiks İspanya tarafında olduğu için Emevilere, Hıttin de Selahaddin Eyyubi'ye ait deyip B, D, E'yi eledim."},
                {"role": "assistant", "content": "Endülüs fetihlerini Emevilere, Hıttin'i de Haçlılara karşı Eyyubilere bağlaman çok isabetli. Kalan iki Doğu Roma savaşından biri 629'da Hz. Muhammed zamanında yapıldı, diğeri ise 654'te Hz. Osman'ın kurduğu donanmayla kazanıldı; Dört Halife Dönemi içinde kalan hangisi?"},
            ],
            "654 Hz. Osman zamanına düştüğüne göre İskenderiye açıklarındaki deniz savaşı Dört Halife devriymiş.",
            "Dönemleri tarih sırasına göre ayırınca ne Hz. Muhammed zamanı ne de Emevi ve Eyyubi devirleri kalıyor; 654'teki o deniz muharebesi doğrudan Dört Halife Dönemi'ne düşüyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Kadiks ile Zâtü's-savârî arasında kaldım; ikisi de deniz veya kıyı fethi gibi geliyor."},
                {"role": "assistant", "content": "Kadiks (Guadalete) 711 yılında Tarık bin Ziyad'ın İspanya kapılarını açtığı savaştır ve Dört Halife'den sonra gelen Emeviler devrindedir. Buna karşılık 654 yılında Hz. Osman'ın halifeliğinde İskenderiye açıklarında Doğu Roma donanmasının yenildiği savaş hangisidir?"},
            ],
            "Tarık bin Ziyad Emeviler devrindeydi doğru, 654'teki Hz. Osman dönemiymiş.",
            "654 ile 711 arasındaki bu dönem farkını kurduğunda denizle ilgili iki savaş birbirinden ayrılıyor; Hz. Osman zamanındaki o Akdeniz muharebesi hangisiydi?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Kudüs'ün fethi İslam tarihi açısından önemli ve erken dönem diye Hıttin Savaşı Dört Halife devrindendir saydım ve E'yi seçtim."},
                {"role": "assistant", "content": "Kudüs ilk olarak Hz. Ömer devrinde barışla alınmıştı; Hıttin Savaşı ise yüzyıllar sonra 1187'de Haçlı Krallığı'na karşı Selahaddin Eyyubi tarafından kazanılmıştır. Seçenekler içinde 632-661 arasına, yani Hz. Osman'ın donanma hamlesine denk düşen savaşı ara."},
            ],
            "Hz. Ömer dönemindeki Kudüs teslimi ile 1187 Hıttin'i birbirine bağlamışım yanlışlıkla.",
            "Kudüs'ün Hz. Ömer dönemindeki teslimiyle 1187 Hıttin zaferini birbirinden ayırdın; bu durumda 632-661 Dört Halife Dönemi sınırları içinde kalan 654 tarihli deniz savaşı hangisidir?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm C çıktı. Dört Halife Dönemi 632'de Hz. Ebubekir'le başlayıp Hz. Ali'nin şehadetiyle 661'de bitiyordu değil mi?"},
                {"role": "assistant", "content": "632-661 arasındaki Dört Halife Dönemi'nde Hz. Osman'ın kurduğu İslam donanması Kıbrıs'ı vergiye bağladıktan sonra 654'te İskenderiye açıklarında Doğu Roma donanmasını Zâtü's-savârî Savaşı'nda yenerek Akdeniz'de üstünlük kurdu. Mute (629) Hz. Muhammed devri, Kadiks (711) ile Puvatya (732) Emevi, Hıttin (1187) ise Eyyubi dönemidir."},
            ],
            "Her bir şık dört farklı İslam tarihi dönemine dağıtılmış olmuş.",
            "Mute Hz. Muhammed, Kadiks ile Puvatya Emevi, Hıttin ise Eyyubi dönemine aitken 654'te Hz. Osman'ın kurduğu İslam donanmasının Doğu Roma'yı yendiği C şıkkındaki Zâtü's-savârî Savaşı Dört Halife Dönemi gelişmesidir.",
        ),
    ],
    "licensed-6ece8862380407f46261": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "XIX. yüzyıldan itibaren Anadolu'da Türk-Müslüman nüfusun artması doğum oranlarıyla mı ilgiliydi, yoksa dış göçlerle mi?",
            "Bu artışın temel sebebi doğal nüfus artışı değil, Osmanlı'nın Rumeli ve Balkan topraklarını kaybetmesi sonucu oralarda azınlık durumuna düşen Türk-Müslüman halkın Anadolu'ya kitlesel göç etmesiydi. Verilen üç maddeden hangileri Balkanlardan Anadolu'ya bu büyük göç dalgalarını tetiklemiştir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Sanayi Devrimi de köyden kente ve büyükşehirlere göçü hızlandırdığı için Anadolu nüfusunu artırdı diye III'ü de katıp E dedim."},
                {"role": "assistant", "content": "Sanayi Devrimi Avrupa'da kırdan kente göçü ve nüfus hareketini artırdı ama Osmanlı topraklarında, özellikle Anadolu'da Türk-Müslüman nüfus oranının yükselmesini sağlayan mekanizma bu muydu yoksa Balkan topraklarının kaybıyla gelen muhacirler mi?"},
            ],
            "Avrupa'daki sanayi göçü Anadolu'ya Türk-Müslüman nüfus getirmez ki, tam tersine Rumeli'den kaçanlar artırdı.",
            "Avrupa'daki sanayileşme kaynaklı şehirleşmeyle Balkanlardaki toprak kaybı sonucu Anadolu'ya yönelen muhacir göçünü ayırdın; XIX. yüzyıldan itibaren Türk-Müslüman nüfusu artıran iki tarihsel savaş hangileri oluyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Balkan Savaşları'nda Rumeli tamamen kaybedildiği için I kesin var ama 93 Harbi XIX. yüzyıldaydı diye karıştı mı bilemedim."},
                {"role": "assistant", "content": "Soru kökünün zaman başlangıcına dikkat et: 'XIX. yüzyıldan itibaren' diyor. 1877-1878 Osmanlı-Rus Savaşı (93 Harbi) tam da XIX. yüzyılın son çeyreğinde Balkanlarda büyük toprak kayıplarına ve Anadolu'ya ilk büyük kitlesel Türk-Müslüman göç dalgasına yol açmadı mı?"},
            ],
            "XIX. yüzyıldan itibaren dediğine göre 1877-78'deki 93 Harbi ilk dalga, Balkan Savaşları da XX. yüzyıldaki devamıymış.",
            "Soru kökündeki zaman başlangıcını doğru okuyunca 1877-78 göçü ile Balkan Savaşları göçü aynı sürecin parçası hâline geliyor; Sanayi Devrimi'ni dışarıda bırakan seçenek hangisidir?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Yalnız I ile I ve II arasında kaldım; göçlerin asıl büyük dalgası Balkan Savaşları değil miydi?"},
                {"role": "assistant", "content": "Balkan Savaşları büyük bir kırılma yarattıysa da tarih kitapları Anadolu'ya yönelik göç ve göçmen sorununun 1877-1878 Osmanlı-Rus Savaşı (93 Harbi) sonrasında başladığını, Balkan Savaşları ve I. Dünya Savaşı yıllarında büyüyerek sürdüğünü vurgular. İkisini birden alman gerekmez mi?"},
            ],
            "Göç sorununun başlangıcı 93 Harbi ise I ve II birbirini tamamlayan iki göç savaşı oluyormuş.",
            "Başlangıç noktasını 93 Harbi'ne koyunca iki savaşın aynı göç sürecinin aşamaları olduğu anlaşılıyor; Sanayi Devrimi'ni dışarıda bırakarak bu ikisini birlikte düşünmek yerinde.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Balkan Savaşları 1912-1913'te olduğu için XIX. yüzyıl sorusuna girmez deyip Yalnız II dedim."},
                {"role": "assistant", "content": "Soru kökünde 'XIX. yüzyılda biten' değil, 'XIX. yüzyıldan itibaren' ifadesi kullanılmış; yani 1877-1878 ile başlayıp XX. yüzyıl başındaki Balkan Savaşları'yla devam eden uzun göç sürecinden söz ediliyor. Bu yüzden Rumeli'den Anadolu'ya en ağır sığınma dalgalarından birini doğuran Balkan Savaşları'nı dışarıda bırakabilir misin?"},
            ],
            "'İtibaren' kelimesine dikkat etmemişim; 19. yüzyıldan başlayıp 20. yüzyıla sarkan süreci soruyormuş.",
            "Soru kökündeki başlangıç vurgusunu fark edince kronoloji engeli ortadan kalkıyor. Sanayi Devrimi'nin bu göç dalgasıyla ilgisi olmadığına göre, Anadolu'ya Türk-Müslüman nüfus akışını başlatan iki tarihsel savaşı birlikte düşünebilirsin.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm D çıktı. Rumeli'deki Türkler yeni kurulan ulus devletlerde baskı görünce göç etmek zorunda kalmışlar."},
                {"role": "assistant", "content": "1877-1878 93 Harbi sonrasında başlayan ve 1912-1913 Balkan Savaşları'nda kitleselleşen toprak kayıpları, Balkanlarda yeni ulus-devletler kurulurken Türk ve Müslüman halkın baskı altında kalarak Anadolu'ya sığınmasına yol açtı ve Anadolu'daki Türk-Müslüman nüfusu artırdı. Sanayi Devrimi ise bu iç/bölgesel göç dalgasının sebebi değildir."},
            ],
            "Hem 93 Harbi hem Balkan Savaşları aynı göç mekanizmasıyla etki etmiş.",
            "XIX. yüzyıl sonundaki 93 Harbi ve XX. yüzyıl başındaki Balkan Savaşları Rumeli'de toprak kaybına yol açarak Anadolu'ya kitlesel Türk-Müslüman göçünü başlattığı için I ve II'yi birleştiren D şıkkı doğru yanıttır; Sanayi Devrimi bunun nedeni değildir.",
        ),
    ],
}
