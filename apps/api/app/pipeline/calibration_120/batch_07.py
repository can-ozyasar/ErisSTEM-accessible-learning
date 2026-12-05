"""Hand-crafted 6-turn calibration scenarios for Batch 7 (questions B7.1..B7.12)."""
from __future__ import annotations

from typing import Any

from . import sc

BATCH_07: dict[str, list[dict[str, Any]]] = {
    "authoring-094": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Osman Gazi'nin kurduğu hanedana kaynaklarda geçen Arapça tamlama adıyla ne deniyordu?",
            "Osman Gazi kurucusu olduğu beyliğe ve saltanat soyuna kendi adını verdi; bu nedenle Osmanlı hanedanı kaynaklarda Arapça tamlama biçimiyle 'Osman ailesi, Osman soyu' anlamına gelen özel bir unvanla anılır. Sence seçenekler arasında boy adını ya da idari birimi değil, doğrudan Osman adını taşıyan hanedan tamlaması hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Osmanlıların kökeni Kayı boyuna dayandığı için saltanat ailesi de Kayı boyu beyliği adıyla anılmıştır diye üçüncü şıkkı seçtim."},
                {"role": "assistant", "content": "Kayı boyu Oğuzlardaki boy mensubiyetini ifade eder ama soru Osman Gazi'nin 'hanedanına ve beyliğine kendi adını vermesiyle' ortaya çıkan saltanat ailesi adını soruyor. Boy mensubiyetini bir yana bırakırsak, bizzat Osman adından türetilmiş hanedan unvanı hangisi olur?"},
            ],
            "Kayı boyu eski boy adıymış, Osman Gazi'nin kendi isminden gelen saltanat soyu adı başkaymış.",
            "Köken boyu olan Kayı ile kurucu hükümdarın adından türeyen hanedan tamlamasını ayırman yerinde; beylik ve saltanat soyu Osman Gazi'nin adını aldığına göre, 'Osman soyu' anlamına gelen bu tamlama hangisi oluyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Selçuklu hanedanı önceki devlet, Anadolu beylerbeyliği de taşra eyaleti olduğu için ikisini eledim; diğer üçünden hangisi bizzat Osman'ın adını taşıyor diye baktım."},
                {"role": "assistant", "content": "Önceki hanedanı ve idari eyaleti hemen ayırman çok doğru. Gaziler ocağı ile Kayı boyu adları da kurucu liderin özel adını taşımadığına göre, bizzat 'Osman soyu' anlamına gelen Arapça tamlama hangisidir?"},
            ],
            "'Âl' aile ve soy demekse Osman'ın kendi adını taşıyan ifade o oluyor.",
            "Arapça \"âl\" sözcüğünün aile ve soy anlamına gelmesi, kurucunun adıyla birleşince devletin ve saltanat soyunun nasıl anıldığını açıkça gösteriyor; bu tamlamayı veren ifadeye yönelebilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Kayı boyu beyliği ile ikinci seçenek arasında kaldım; ilk dönemlerde beylik boy adıyla da anılmıyor muydu?"},
                {"role": "assistant", "content": "Soy kütüğünde Kayı vurgusu elbette vardır; fakat soruda ipucu açıkça verilmiş: 'Osman Gazi'nin hanedanına ve beyliğine kendi adını vermesi' diyor. Kayı adında Osman kelimesi geçmediğine göre kendi isminden türeyen hanedan adı hangisi olur?"},
            ],
            "Soru kendi adını vermesine bağladığına göre içinde Osman adı geçeni seçmem gerekirmiş.",
            "Soru kökündeki kendi adını verme ipucunu izlediğinde boy adı geride kalıyor; Osmanlı saltanat ailesini doğrudan kurucu Osman Gazi'nin adıyla anan hanedan tamlaması seçeneklerden hangisidir?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "İlk Osmanlı akıncıları gaza yaptığı için ailelerine de Gaziler ocağı denmiştir sandım."},
                {"role": "assistant", "content": "Gaza ve gaziler ilk dönem fetih anlayışının temel askerî gücüydü ama soru devletin hanedan ailesine verilen özel adı soruyor ve kurucunun kendi adından türediğini belirtiyor. 'Gaziler' unvanı genel bir savaşçı tanımıdır; doğrudan kurucunun ismini taşıyan saltanat soyu tamlamasını seçeneklerde nasıl ayırt edebilirsin?"},
            ],
            "Gaziler askerî bir topluluk unvanıymış, kurucunun adına bağlı saltanat ailesi adı değilmiş.",
            "Askerî bir zümreyi anlatan adlandırmayla saltanat soyunu belirten tamlamayı birbirinden ayırman yerinde oldu. Şimdi kurucu hükümdarın kendi adını doğrudan içinde taşıyan hanedan unvanına yönelip seçenekleri tekrar gözden geçir.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B imiş, Âl-i Osman. 'Âl' kelimesi zaten hanedan veya aile anlamına geliyor değil mi?"},
                {"role": "assistant", "content": "Osman Gazi'nin kurduğu beyliğe ve hanedana kendi adını vermesi nedeniyle Osmanlı saltanat ailesi tarih boyunca 'Osman ailesi, Osman soyu' anlamındaki Âl-i Osman adıyla anılmıştır. Selçuklu hanedanı, Kayı boyu beyliği, Gaziler ocağı ve Anadolu beylerbeyliği bu adlandırmayı karşılamadığı için doğru cevap B şıkkıdır."},
            ],
            "Aynen kelime anlamıyla birlikte düşününce hiç unutulmayacak bir bilgiymiş.",
            "Osman Gazi kurucusu olduğu beyliğe ve hanedana kendi adını verdiği için Osmanlı saltanat ailesi 'Osman soyu' anlamına gelen Âl-i Osman adıyla anılmıştır. Boy veya askerî zümre adları hanedan adını vermediğinden doğru cevap B şıkkıdır.",
        ),
    ],
    "authoring-097": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Roma Görkeminin Aynası adlı eserdeki II. Mehmed portresi nerede ve hangi yüzyılda yapılmış?",
            "Soru kökünde portrenin bulunduğu müze (New York'taki Metropolitan Müzesi), eserin adı (Roma Görkeminin Aynası), yüzyılı (XVI. yüzyıl) ve yazarının bilinmediği zaten verilmiş. Seçenekleri bu dört somut bilgiyle tek tek kıyaslayarak çelişmeyen tek doğru yargı sence hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "II. Mehmed XV. yüzyılda yaşadığı için portresi de XVI. yüzyıldan önce yapılmıştır deyip ilk seçeneği işaretledim."},
                {"role": "assistant", "content": "Fatih Sultan Mehmed'in XV. yüzyılda hüküm sürdüğü doğrudur; ama sanat tarihi bakımından bu eserin kendisi bizzat XVI. yüzyılda hazırlanmıştır ve zaten soru kökünde 'XVI. yüzyılda yazarı bilinmeyen... eserdeki portre' diye açıkça belirtiliyor. Sorudaki yüzyıl bilgisiyle çelişmeyen şıkkı ara."},
            ],
            "Fatih XV. yüzyılda yaşamış olsa da söz edilen eser bizzat XVI. yüzyılda hazırlanmış; kökte de öyle yazıyormuş.",
            "Hükümdarın yaşadığı dönemle eserin kaleme alındığı XVI. yüzyılı ayrı tuttuğunda ilk yanılgı ortadan kalkıyor. Bu kronolojiyi koruyup portrenin korunduğu müzeyi doğrulayan ifadeye bakmak yeterli olacak.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Yazar bilinmediğine göre II. Mehmed yazmış olamaz, müze New York'ta olduğu için İstanbul da değil, eserin adı da belliyken dışı diyemeyiz deyip B, C, E'yi eledim."},
                {"role": "assistant", "content": "Soru kökündeki açık bilgileri kullanarak üç yanlış şıkkı eksiksiz elemişsin. Kalan iki şıktan biri eserin XVI. yüzyıldan daha önce yapıldığını iddia ederek kökteki 'XVI. yüzyılda' bilgisini bozuyor; öbürü ise eserin bulunduğu yeri doğruluyor. Hangisi doğru olur?"},
            ],
            "XVI. yüzyıldan önce demek kök bilgisiyle çelişiyormuş; portrenin Metropolitan Müzesi'nde olduğu ise aynen geçiyor.",
            "Soru cümlesindeki yüzyıl kaydını koruyup çelişen ifadeleri dışarıda bırakman tutarlı bir eleme sağladı. Geriye yalnızca portrenin sergilendiği müzeyi doğrudan teyit eden yargıyı ayırmak kalıyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Müzenin İstanbul'da olma ihtimali olmadığına göre acaba eser dışarıda mı yoksa adını taşıyan müzede mi diye tereddüt ettim."},
                {"role": "assistant", "content": "Soru cümlesini dikkatle okuduğunda ilk iki sözcük doğrudan 'Metropolitan Müzesi'nde bulunan... portreyle ilgili' diyor. Bu başlangıç bile eserin ve içindeki portrenin tam olarak hangi kurumda korunduğunu kesinleştirmiyor mu?"},
            ],
            "Sorunun başı doğrudan müzede bulunduğunu söylüyormuş zaten.",
            "Cümlenin hemen başındaki yer kaydı, eserin dışarıda kalabileceği yönündeki tereddüdü kendiliğinden gideriyor. Bu açık konumu esas alarak portrenin hangi kurumda yer aldığını teyit eden ifadeye yönelebilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "II. Mehmed çok bilgin ve şair olduğu için bu eserin yazarı da bizzat kendisidir diye düşündüm."},
                {"role": "assistant", "content": "Fatih'in Avnî mahlasıyla şiirler yazdığı ve kültürlü bir hükümdar olduğu kesinlikle doğrudur ama soru kökünde açıkça 'yazarı bilinmeyen' ifadesi kullanılmış. Kökteki açık veriyle ters düşmeyen, yalnızca portrenin nerede bulunduğunu doğrulayan ifade hangisi oluyor?"},
            ],
            "Kökte 'yazarı bilinmeyen' yazıyorken Fatih'in adını yazar diye koymak kökle çelişiyormuş.",
            "Fatih'in şairlik yönüne dair bilginle soru metnindeki açık kaydı ayrı tutman önemli bir adımdı. Bu metin içi tutarlılığı koruyarak portrenin bulunduğu müzeyi doğrulayan yargıya odaklan.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm D çıkmış. Bazen tüm cevabın ipucu doğrudan soru kökünün içindeki verilerde saklı olabiliyormuş."},
                {"role": "assistant", "content": "Soru kökü, Roma Görkeminin Aynası adlı eserin XVI. yüzyılda yazıldığını, yazarının bilinmediğini ve eserdeki II. Mehmed portresinin New York'taki Metropolitan Müzesi'nde bulunduğunu belirtmektedir. Diğer dört seçenek bu verilerle çeliştiğinden yalnızca müze konumunu teyit eden D şıkkı doğrudur."},
            ],
            "Kökü dikkatle okuyunca kalan dört şıkkın hepsinin kök bilgisine ters düştüğü görülüyor.",
            "Soru kökünde eserin XVI. yüzyılda yazıldığı, yazarının bilinmediği ve New York'taki Metropolitan Müzesi'nde bulunduğu açıkça verilmiştir. Diğer yargılar bu verilerle çeliştiğinden, portrenin adı geçen müzede yer aldığını belirten D şıkkı doğrudur.",
        ),
    ],
    "authoring-100": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "1556 Shaanxi Depremi sonrası Çin'de neden ağır taş yapılar yerine bambu ve ahşap tercih edildi?",
            "Tarihin en yıkıcı depremlerinden olan Shaanxi Depremi sonrasında yetkililer gelecekte benzer afetler tekrarlandığında binaların ağır taş bloklarla çöküp büyük can ve mal kaybı yaratmasını engellemek istedi; daha hafif ve esnek olan ahşap ile bambuya yöneldiler. Seçenekler içinde bu afet hasarını en aza indirme amacını hangi yargı karşılıyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Malzeme değiştirerek depremlerin yeniden ortaya çıkışını kökünden engellemek istemişlerdir diye ilk seçeneği düşündüm."},
                {"role": "assistant", "content": "Depremler yer kabuğundaki tektonik hareketlerle meydana geldiğinden binaların malzemesini değiştirerek depremin kendisini durdurmak mümkün müdür, yoksa deprem yine olursa yaşanacak yıkımı küçültmek mi hedeflenir?"},
            ],
            "Depremin oluşmasını engellemek değil, deprem olduğunda oluşacak yıkımı düşürmekmiş amaç.",
            "Doğa olayının kendisini durdurmakla yapının sarsıntıya karşı dayanıklılığını artırmayı ayırman düğümü çözüyor. Bambu ve ahşap tercihindeki temel beklentiyi düşünerek yıkım etkisini azaltmayı öne çıkaran yargıya bak.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Estetik görünüm, maliyeti tamamen sıfırlamak ve taş ocağını yasaklamak temel amaç değildir diye B, C, D'yi eledim."},
                {"role": "assistant", "content": "Tarihî yıkım sonrası gerçekçi olmayan gerekçeleri ustaca ayıklamışsın. Kalan iki seçenek arasında biri depremlerin fiziksel nedenini ortadan kaldırmayı iddia ediyor, öbürü ise hafif malzemeyle olası yeni sarsıntılardaki yıkımı sınırlandırmayı anlatıyor; bilimsel ve pratik olan hangisidir?"},
            ],
            "Tektonik sarsıntıyı durduramazsın ama yumuşak malzemeyle yıkım zararını azaltabilirsin.",
            "Yer kabuğundaki sarsıntıyı önlemek mümkün olmadığından yapı malzemesini hafifletmek olası bir depremdeki can ve mal kaybını sınırlamaya yöneliktir; bu hasar azaltma amacını anlatan yargı öne çıkıyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "C seçeneğindeki inşaat maliyeti ile son seçenek arasında kaldım; ahşap ve bambu taştan daha ucuz diye yapılmadı mı?"},
                {"role": "assistant", "content": "Bölgesel erişim elbette kolaylık sağlayabilir ama seçenek 'maliyetleri tamamen sıfıra indirmek' gibi imkânsız bir iddia taşıyor; üstelik Shaanxi Depremi sonrası bu dönüşümün temel amacı hafif ve esnek malzemeyle yıkım tekrarlandığında doğacak tehlikeyi en aza indirmekti. Bu bilgiyle hangisi temel hedeftir?"},
            ],
            "'Tamamen sıfıra indirmek' imkânsızmış; asıl amaç hafif malzemeyle gelecek sarsıntının yıkımını düşürmekmiş.",
            "Maliyeti bütünüyle sıfırlama gibi keskin bir abartıyı ayıklaman ikilemi netleştirdi. Yapı malzemesindeki bu dönüşümün asıl gerekçesini, sarsıntı anındaki can ve mal kaybını hafifletme amacında arayabilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Taş binalar yıkılınca güvenlik gerekçesiyle bölgede taş ocakçılığı tamamen yasaklanmıştır diye dördüncü şıkkı seçtim."},
                {"role": "assistant", "content": "Buradaki yönelim idari bir ocak yasağı değil, yapı güvenliği arayışıdır; taş çöktüğünde ağır bir yıkım yarattığı için yerine daha hafif ve esnek ahşap ile bambu tercih edildi. Bu malzeme değişikliğinin arkasındaki asıl hedef sence ne olabilir?"},
            ],
            "Yasaktan ziyade daha esnek malzemeyle gelecekteki felaketin yıkımını azaltmak hedeflenmiş.",
            "İdari bir yasaktan ziyade yapı güvenliğini öne çıkarınca taş ocaklarıyla ilgili ifade geçersiz kalıyor; ahşap ve bambu gibi hafif malzemelerin kullanılmasındaki asıl hedef sence hangi seçenekte veriliyor?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıktı. Hafif malzeme kullanmanın amacı zaten deprem tekrarladığında ağır taş enkazının önüne geçmekmiş."},
                {"role": "assistant", "content": "Shaanxi Depremi'ndeki ağır yıkım sonrasında yetkililer gelecekte yaşanabilecek depremlerin vereceği zararı en aza indirgemek için yeni yapılarda taş yerine bambu ve ahşap gibi daha hafif malzemeler tercih etti. Depremi durdurma, maliyeti sıfırlama veya taş ocağı yasağı söz konusu olmadığından doğru cevap E şıkkıdır."},
            ],
            "Bugünkü deprem yönetmeliklerindeki hafif malzeme mantığının eski bir örneği gibiymiş.",
            "Shaanxi Depremi'ndeki büyük yıkımın ardından yeniden inşa edilen yapılarda ağır taş yerine daha yumuşak olan bambu ve ahşabın tercih edilmesi, doğal afet tekrarlandığında yaşanabilecek hasarı en aza indirgemeyi amaçladığından doğru cevap E şıkkıdır.",
        ),
    ],
    "authoring-111": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Kut'ül-Amâre yenilgisinden sonra İngilizler Irak Cephesi'nden çekildi mi yoksa savaşı sürdürdü mü?",
            "Selmân-ı Pâk ve Kut'ül-Amâre zaferlerinde Osmanlı kuvvetleri İngilizleri yenilgiye uğratsa da İngilizler Abadan petrol bölgesini koruma ve kuzeye çıkıp Rusya'yı destekleme hedefinden vazgeçmedi; 1917'de Bağdat'ı alana dek cepheyi ayakta tuttular. Yenilginin hemen ardından attıkları bu askerî adım sence hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Kut'ül-Amâre'de İngiliz ordusu teslim olduğuna göre İngilizler cepheyi kapatıp kuvvetlerini başka cepheye kaydırmıştır sandım."},
                {"role": "assistant", "content": "General Townshend'in birliğinin teslim olması elbette büyük bir Osmanlı zaferiydi ama İngiliz İmparatorluğu Irak'taki Basra ve Abadan petrol alanını hiç terk etmedi. Tam tersine 1917'de Bağdat'ı alabilmek için cephe üzerinde nasıl bir askerî hamle yaptılar?"},
            ],
            "1917'de Bağdat'ı alabildiklerine göre cepheyi kapatmamışlar, tam tersine yeni asker yığmışlar.",
            "Kut'ül-Amâre yenilgisinin ardından İngilizlerin Irak Cephesi'nden çekilmediğini görmen yerinde; Abadan petrolünü ve kuzey hedefini koruyup 1917'de Bağdat'a ilerleyebilmek için cepheye yönelik nasıl bir hamle yaptılar?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Petrol bölgesinden vazgeçmedikleri (B) ve Bağdat'ı sonradan kendileri aldıkları için Osmanlı'ya bırakmadıkları (A) belli; ama Rusya'ya desteğin durumu ne oldu emin olamadım."},
                {"role": "assistant", "content": "Petrol ve Bağdat bilgisinden yola çıkarak iki seçeneği doğru elemişsin. Cephe 1917'de Bağdat'ın İngilizlerce ele geçirilmesiyle kapandığına göre, İngilizler kuzeye ilerleme ve Rusya'yla birleşme hedefinden hemen 1916'da mı vazgeçti yoksa yeni taze birlikler gönderip taarruzu güçlendirdi mi?"},
            ],
            "Yeni birlikler yığarak taarruzu tazelemişler ve sonunda 1917'de Bağdat'a girmişler.",
            "İngilizlerin 1917'de Bağdat'a ilerleyebilmesi, Kut'ül-Amâre yenilgisinin ardından Irak Cephesi'nden çekilmediklerini, tersine bölgeye taze birlikler sevk ederek taarruzu sürdürdüklerini gösterir; bu askerî takviyeyi anlatan ifadeyi bulabilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Rusya'yla bağlantı kuramadılar diye vazgeçtiler mi yoksa yeni birlikler mi getirdiler diye C ve D arasında kaldım."},
                {"role": "assistant", "content": "Rusya'nın savaştan çekilmesi 1917 sonundaki Bolşevik İhtilali iledir; Kut'ül-Amâre ise Nisan 1916'da yaşandı. 1916 yaz ve kışında İngilizler henüz hedeflerinden vazgeçmek bir yana, Bağdat'a yeniden yürümek amacıyla cepheye hangi askerî desteği sağladı?"},
            ],
            "1916'da henüz Rusya çekilmemişti; aksine İngilizler cepheyi takviye edip tekrar saldırmış.",
            "Rusya'daki çekilme sürecinden önce İngilizlerin 1917'de Bağdat'ı ele geçirebilmesi cepheden vazgeçmediklerini gösteriyor; Irak hattındaki yenilginin ardından dengeyi lehlerine çeviren bu askerî tepki hangisinde anlatılıyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Osmanlı Kut'ül-Amâre'yi alınca Bağdat'ın çevresini tamamen temizlemiştir ve İngilizler Abadan petrolünü bırakmıştır diye B'yi işaretledim."},
                {"role": "assistant", "content": "İngiltere'nin I. Dünya Savaşı'nda Irak'a çıkarma yapmasının bir numaralı ekonomik sebebi bizzat Abadan petrolleriydi ve Basra körfezi İngiliz kontrolünde kalmaya devam etti. Petrol alanından çekilmek yerine cephede dengeyi tersine çevirmek için ne yaptılar?"},
            ],
            "Petrol alanı İngilizler için en kritik sebepse onu bırakıp çekilmeleri imkânsızmış; taze birlik göndermişler.",
            "Abadan bölgesinin İngiltere açısından taşıdığı stratejik önemi hesaba katınca geri çekilme ihtimali zayıflıyor. Irak hattındaki yenilginin ardından güç dengesini yeniden kurmak için attıkları o takviye adımına odaklan.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm C çıktı. Yani İngilizler Kut'ül-Amâre yenilgisini telafi edip 1917'de Bağdat'a kadar ilerlemiş."},
                {"role": "assistant", "content": "Selmân-ı Pâk ve Kut'ül-Amâre yenilgilerinin ardından İngilizler Abadan petrolü ve kuzeye açılma hedeflerinden vazgeçmedi; aksine Irak'a yeni birlikler sevk ederek cepheyi güçlendirdi ve 1917'de Bağdat'ı ele geçirdi. Diğer dört şık geri çekilmeyi savunduğu için doğru yanıt C şıkkıdır."},
            ],
            "Cephenin 1917'deki gidişatını bilince soru kendiliğinden çözülüyormuş.",
            "Selmân-ı Pâk ve Kut'ül-Amâre yenilgilerinin ardından İngilizler Abadan petrol bölgesinden ve kuzey hedeflerinden vazgeçmeyip Irak'a yeni birlikler sevk ederek cepheyi güçlendirdiği, ardından 1917'de Bağdat'ı ele geçirdiği için doğru cevap C şıkkıdır.",
        ),
    ],
    "authoring-113": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Megali İdea kavramı tarihsel olarak Yunanistan'ın hangi büyük hayalini tanımlıyor?",
            "Megali İdea, Yunan milliyetçiliğinin benimsediği yayılmacı ülküdür ve temelinde Doğu Roma İmparatorluğu ile Pontus Rum Devleti'ni yeniden canlandırarak geniş bir coğrafyada hâkimiyet kurma hedefi yatar. Seçenekler arasında bu ülkünün kapsamıyla örtüşen ifade sence hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Yunanistan yeni kurulunca Bizans gibi eski imparatorluk dönemini geride bırakıp ortadan kaldırmayı amaçladı sandım ve D'yi seçtim."},
                {"role": "assistant", "content": "Doğu Roma yani Bizans zaten 1453'te tarih sahnesinden silinmişti; Megali İdea onu ortadan kaldırmayı değil, tam tersine yeniden diriltmeyi hayal eden bir ülküydü. Bu canlandırma ve birleştirme hedefiyle uyuşan seçeneği yeniden oku."},
            ],
            "Doğu Roma zaten yıkılmıştı hakikaten, Megali İdea onu ortadan kaldırmak değil diriltmek istiyormuş.",
            "Zaten tarih sahnesinden silinmiş Doğu Roma'yı ortadan kaldırmanın anlamsız olduğunu fark ettin; Megali İdea'nın onu ve Pontus'u canlandırarak ulaşmak istediği asıl siyasal hedef hangi seçenekte yer alıyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Osmanlı'yla ekonomik iş birliği (A) ya da Anadolu'da Türk devleti kurmak (B) olamayacağı açık; diğer şıkların ikisi de tarihi tersine çeviriyor gibi."},
                {"role": "assistant", "content": "Türk yanlısı veya iş birlikçi olamayacak iki seçeneği hızla elemişsin; ayrıca D ve E de Doğu Roma'yı ortadan kaldırmaktan ve Pontus'tan vazgeçmekten söz ederek Megali İdea'nın tam tersini söylüyor. Buna göre idealin bizzat savunduğu yayılmacı hedef hangisidir?"},
            ],
            "Doğu Roma ve Pontus'tan vazgeçmiyorsa tam tersine geniş coğrafyadaki Rumları bir çatı altında toplamayı hedefliyormuş.",
            "Eski Doğu Roma ve Pontus'tan vazgeçmek yerine onları yeniden canlandırma iddiası, Megali İdea'nın yayılma mantığını özetler; Rum nüfusunu tek Yunan bayrağı altında toplama hedefini veren yargı aradığımız yanıttır.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Büyük idealde Pontus da geçtiği için C ile E arasında kelimeyi yanlış okumuş olabilir miyim diye tekrar durdum."},
                {"role": "assistant", "content": "Pontus ile ilgili seçeneğin son kelimesine dikkatle bakalım: 'Pontus Rum Devleti'ni Yunanistan'a bağlamaktan vazgeçmek' diyor. Megali İdea bundan vazgeçmek miydi yoksa İstanbul, Batı Anadolu ve Karadeniz'i Yunanistan sınırları içinde birleştirmek miydi?"},
            ],
            "Sonundaki 'vazgeçmek' kelimesi cümleyi tamamen ters çeviriyormuş!",
            "Cümle sonundaki olumsuz yüklemi fark etmen anlamı tersine çeviren tuzağı bozdu. Megali İdea'nın yayılma ve tek çatı altında birleşme ülküsünü doğrudan yansıtan ifadeyi şimdi daha rahat ayırt edebilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Pontus bölgesi ayrı devlet olarak kalacaktı, Yunanistan'a bağlanmaktan vazgeçilmişti diye E'yi işaretledim."},
                {"role": "assistant", "content": "Pontus Rum Cemiyeti gibi yapılar da Megali İdea doğrultusunda Doğu Karadeniz'i ayırıp Yunan yayılmacılığına katmayı amaçlıyordu; yani bağlanmaktan vazgeçilmedi, aksine tüm bu bölgelerin tek bayrak altında toplanması hedeflendi. Bu ortak çizgiye göre hangi yargı idealin gerçek kapsamını verir?"},
            ],
            "Pontus cemiyetleri de Yunanistan'ın büyük idealinden ayrılmıyormuş demek.",
            "Pontus Rum Devleti'ni canlandırma hedefinin Yunanistan'a bağlanmaktan vazgeçmek anlamına gelmediğini gördün; bütün bu bölgelerdeki nüfusu tek bayrak altında toplamayı ifade eden seçenek hangisi oluyor?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm C çıktı. 15 Mayıs 1919 İzmir işgali de zaten bu idealin adımlarından biriydi değil mi?"},
                {"role": "assistant", "content": "Megali İdea; eski Doğu Roma İmparatorluğu ile Pontus Rum Devleti'ni yeniden canlandırıp Rumların yaşadığı yerleri Yunanistan bayrağı altında birleştirme ülküsüdür ve İzmir'in işgali de bu doğrultuda atılmıştır. Diğer şıklar tarihî hedefin tam tersini söylediği için doğru cevap C şıkkıdır."},
            ],
            "Hem İzmir işgaliyle hem de azınlık cemiyetleriyle doğrudan bağlantılıymış.",
            "İzmir'in işgali ve ayrılıkçı cemiyetlerin faaliyetleri, eski Doğu Roma ile Pontus Rum Devleti'ni canlandırıp Rumların yaşadığı yerleri Yunanistan bayrağı altında birleştirme ülküsünün yansımasıdır; bu nedenle doğru cevap C şıkkıdır.",
        ),
    ],
    "authoring-121": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Tanzimat Dönemi'nde Mecelle gibi modern adımlar atıldığı hâlde hukuk birliği niye kurulamadı?",
            "Osmanlı'da geleneksel olarak şeri ve örfi hukuk ile gayrimüslim cemaatlerin kendi dinî mahkemeleri zaten uygulanıyordu. Tanzimat döneminde bunların yerine hepsini kaldıran tek bir yasa konmak yerine mevcutların yanına yeni Batı tarzı karma mahkemeler, ticaret mahkemeleri, konsolosluk mahkemeleri ve İslam hukukuna dayanan Mecelle eklendi. Bu şartlar altında hukuk birliğinin kurulamamasını doğrudan açıklayan temel neden sence hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Mecelle laik bir kanun olmayıp İslam hukukuna dayandığı için modern hukuk birliğini bozmuştur diye B'yi düşündüm; ama şıkta 'dayanmaması' yazıyormuş gerçi."},
                {"role": "assistant", "content": "Şıkkı tekrar okuyunca B'deki ters ifadeyi kendin yakaladın: Mecelle gerçekten İslam hukukuna dayanıyordu, yani 'dayanmaması' yargısı zaten yanlış. Üstelik hukuk birliğinin kurulamaması tek bir kanunun içeriğinden değil, eski mahkemeler kaldırılmadan yanlarına yenilerinin açılmasından doğdu; bu çok başlı yapının yarattığı durumu hangi ifade özetliyor?"},
            ],
            "Eskiler dururken yenilerin eklenmesi birden fazla yargı sistemini yan yana getirmiş.",
            "Tek bir yasa metnini sorumlu tutmak yerine eski düzenlemeler sürerken yenilerinin açılmasının yarattığı karmaşayı fark ettin. Bu çok başlı yargı ortamını özetleyen ifadeye yönelerek değerlendirmeni tamamlayabilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Şeri hukuk kaldırılmadı (A yanlış), Mecelle İslam hukukuna dayanıyordu (B yanlış), karma mahkemeler kuruldu (C yanlış), gayrimüslimler de kendi mahkemelerinde yargılandı (E yanlış)."},
                {"role": "assistant", "content": "Tarihsel olguların tersini söyleyen dört çeldiriciyi tek tek çürütmüşsün. Şeri, örfi, cemaat, konsolosluk ve karma mahkemelerin aynı devlet içinde aynı anda işlemesinin kaçınılmaz sonucu kalan hangi seçenekte özetleniyor?"},
            ],
            "Hepsi aynı anda yürürlükte olduğu için uygulama çeşitliliği birliği engellemiş.",
            "Eski yargı kurumları kaldırılmadan yanlarına yenilerinin eklenmesi aynı devlet içinde birden çok hukuk düzeninin yan yana işlemesine yol açtı; bu çok başlı yapıyı özetleyen yargıya odaklanabilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "D seçeneği ile E seçeneği arasında kaldım; cemaat mahkemeleri hep aynı değil miydi ki gayrimüslimlerin yargılanması durumu değiştirmiş olmasın?"},
                {"role": "assistant", "content": "Cemaat mahkemeleri gerçekten Osmanlı'da çok önceden beri vardı ve gayrimüslimler kendi din kurallarına göre yargılanırdı; yani gayrimüslimlerin yargılanmadığını öne süren ifade olguya aykırıdır. Hukuk birliğini imkânsız kılan asıl durum ise örfi, şeri, cemaat, konsolosluk ve yeni Batı mahkemelerinin birbirinin yerine değil, birbirinin yanında yaşamaya devam etmesiydi; bunu hangi şık veriyor?"},
            ],
            "Eski yargı düzenleri devam ederken yenileri de açılınca uygulama parçalanmış kalmış.",
            "Cemaat mahkemelerinin sürmesi gayrimüslimlerin kendi dinî kurallarıyla yargılanmadığı iddiasını boşa çıkarıyor; Tanzimat'ta hukuk birliğini önleyen asıl neden olan farklı yargı uygulamalarının bir arada yürümesini anlatan cümleyi tercih edebilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Tanzimat fermanıyla Avrupa hukuku alındığı için şeri hukuk tamamen yürürlükten kaldırılmıştır diye A'yı seçtim."},
                {"role": "assistant", "content": "Şeri hukukun yürürlükten tamamen kaldırılması Tanzimat Dönemi'nde değil, 1926'da Türkiye Cumhuriyeti'nde Türk Medeni Kanunu ile gerçekleşti. Tanzimat Dönemi'nde şeri ve örfi kurallar sürmüş, Mecelle İslam hukuku temelli olarak hazırlanmış ve aynı anda Batı tarzı mahkemeler de kurulmuştur. Eski ve yeni kurumların aynı anda yürümesi hukuk birliğini neden engellemiş olabilir?"},
            ],
            "Şeri hukukun kaldırılması 1926 Cumhuriyet devrindeymiş, Tanzimat'ta eskisi de duruyormuş.",
            "Şeri hukukun bütünüyle yürürlükten kalktığı 1926 düzenlemesiyle Tanzimat dönemindeki ikili yapıyı kronolojik olarak yerli yerine oturttun. Geleneksel ve yeni mahkemelerin yan yana işlemesinin doğurduğu temel soruna odaklan.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm D çıktı. Eskisini kaldırmadan yenisini açmak Osmanlı ıslahatlarının genel özelliğiymiş galiba."},
                {"role": "assistant", "content": "Tanzimat Dönemi'nde şeri ve örfi hukuk ile gayrimüslim cemaat mahkemeleri sürerken, bir yandan da İslam hukukuna dayanan Mecelle, karma mahkemeler, konsolosluk mahkemeleri ve Batı tarzı yeni yargı kurumları oluşturuldu. Bu farklı hukuk uygulamalarının bir arada bulunması hukuk birliğinin kurulmasını engellediği için doğru yanıt D şıkkıdır."},
            ],
            "Eğitimde de hukukta da ikilik Cumhuriyet döneminde tek çatıya alınmış oluyor böylece.",
            "Tanzimat Dönemi'nde şeri, örfi ve cemaat mahkemelerinin yanına Mecelle, karma ve konsolosluk mahkemeleri eklenip yabancılara adli imtiyazlar tanındığından farklı hukuk uygulamalarının bir arada bulunması hukuk birliğini engellemiştir; bu nedenle doğru cevap D şıkkıdır.",
        ),
    ],
    "authoring-124": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "1923 Türkiye İktisat Kongresi neden özel sektör ağırlıklı olsa da devletçi ilkelerle de anılıyor?",
            "İzmir İktisat Kongresi (1923) ilk yıllarda özel girişimi desteklese de yerli üretimin korunması, ekonomik bağımsızlık, ulusal sermayenin teşviki ve kaynakların planlı-verimli kullanılarak halkın kalkındırılması hedeflerini koydu. Kongre kararları hem ekonomideki ulusal bağımsızlığı hem de kamu öncülüğünde verimliliği temsil eden hangi iki ilkeyle bağdaştırılır?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Kongrede çiftçi, işçi ve tüccar aynı masaya oturduğu ve tasarruf dendiği için Halkçılık ve inkılapçılık şıkkına gittim."},
                {"role": "assistant", "content": "Farklı meslek gruplarının bir arada olması eşitlik fikrini çağrıştırsa da soru kökündeki iki anahtar kavrama bak: 'ekonomide millîleşme ve tasarruf bilinci / ülke kaynaklarının verimli kullanılması'. Burada siyasal değişimden çok, ekonomiyi dışa bağımlılıktan kurtaran ve devletin yönlendiriciliğiyle yerli kaynakları değerlendiren hangi iki ilke eşleşir?"},
            ],
            "Dışa bağımlılığı azaltan millî ekonomi ile ülke kaynaklarını yöneten ilke eşleşiyormuş.",
            "Ekonomide millîleşme vurgusu ulusal bağımsızlığı, kaynakların verimli kullanımı ve tasarruf bilinci ise kalkınmadaki yönlendirici ekonomi yaklaşımını gösterir. İktisat Kongresi kararlarıyla doğrudan örtüşen bu iki ilkeyi birlikte düşünerek kararını ver.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Ekonomide millîleşme dediği için içinde kesin millî olan ilke vardır diye baktım, o da sadece C seçeneğinde geçiyor."},
                {"role": "assistant", "content": "Soru kökündeki 'millîleşme' kavramının doğal olarak bağlı olduğu ilkeyi tespit etmen zaten seni çözüme çok yaklaştırmış. İkinci ilkenin neden ekonomide kaynak verimliliği ve dışa bağımlılığı azaltmayla birleştiğini de düşününce elinde hiçbir şüphe kalıyor mu?"},
            ],
            "Dışa bağımlılığı azaltma ve kamu öncülüğü de doğrudan ekonomi ilkesiyle birleşiyor.",
            "Millî ekonomi anlayışı ulusal bağımsızlık ilkesiyle, kaynakların verimli kullanılması ve dışa bağımlılığın azaltılması da iktisat politikasıyla örtüşür; bu iki ilkeyi bir araya getiren ifadeye bakabilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B seçeneği ile C seçeneği arasında kaldım; halkın tasarrufu halkçılık değil mi?"},
                {"role": "assistant", "content": "Tasarruf elbette topluma fayda sağlar ama Atatürk ilkeleri sınıflandırılırken ekonomide dışa bağımlılığı azaltma, yerli malı-millîleşme ve ülke kaynaklarının devlet güvencesinde verimli işletilmesi doğrudan iki ilkeyle eşleştirilir: biri millî ekonomi bilincini, diğeri iktisadi kalkınma politikasını ifade eder. İkisini birlikte veren şık hangisidir?"},
            ],
            "Birinde doğrudan millîleşme, diğerinde iktisat ve kaynak yönetimi var.",
            "Ülke kaynaklarının verimli kullanımıyla ekonomik kalkınma boyutunu, ekonomideki millîleşme ve dışa bağımlılığı azaltmayla da ulusal bağımsızlık yönünü ayırdın; bu iki vurguyu birleştiren Atatürk ilkeleri hangileri oluyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Kongre Türkiye Cumhuriyeti ilanı sürecinde yeni ekonomik inkılaplar yaptığı için Cumhuriyetçilik ve inkılapçılık seçilir dedim."},
                {"role": "assistant", "content": "Cumhuriyetçilik seçimler ve yönetim rejimiyle ilgilidir; Türkiye İktisat Kongresi ise daha Cumhuriyet ilan edilmeden Şubat 1923'te ekonomik bağımsızlık ve yerli kalkınma kararları almak için toplandı. Yönetim biçimi yerine doğrudan kaynak verimliliği ve ekonomide millîleşmeyi öne çıkaran iki ilke sence hangisidir?"},
            ],
            "Rejim veya yönetim biçimi değil, tamamen yerli üretim ve ekonomi ilkeleri soruluyormuş.",
            "Yönetim rejimine dair ilkeleri bir kenara bırakıp tasarruf bilinci ile ekonomide millîleşme kararlarına odaklandığında, dışa bağımlılığı azaltmayı hedefleyen bu iki temel ilke hangisi olarak öne çıkıyor?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm C imiş, devletçilik ve milliyetçilik. Dışa bağımlılığı azaltmak ikisini de bağlıyor demek ki."},
                {"role": "assistant", "content": "Türkiye İktisat Kongresi'nde alınan ülke kaynaklarının verimli kullanımı, tasarruf bilinci ve ekonomide millîleşme kararları Türkiye'nin dışa bağımlılığını azaltmayı hedeflediği için doğrudan milliyetçilik ve devletçilik ilkeleriyle ilişkilidir. Diğer şıklar ekonomik bağımsızlık ve millîleşme vurgusunu birlikte vermediğinden doğru cevap C şıkkıdır."},
            ],
            "Şıklardan sadece birinde ikisi birden buluştuğu için ayırt etmek de kolaymış.",
            "Türkiye İktisat Kongresi kararlarının ülke kaynaklarının verimli kullanılmasını, tasarruf bilincini ve ekonomide millîleşmeyi sağlayarak dışa bağımlılığı azaltması devletçilik ve milliyetçilik ilkeleriyle doğrudan örtüştüğü için doğru cevap C şıkkıdır.",
        ),
    ],
    "authoring-126": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Osmanlı'daki hanedan-kul ilişkisiyle Cumhuriyet'in kurduğu yeni ilişki arasındaki temel fark neydi?",
            "Osmanlı Devleti'nde ülke hükümdar ailesinin sayılır, insanlar da yöneten veya yönetilen konumda hanedanın tebaası yani kulu kabul edilirdi. Millî devletin kurulmasıyla birlikte egemenlik hanedandan alınıp millete verildi ve bireyler hak ile ödevlere sahip eşit bireyler olarak devletle bağ kurdu; seçenekler arasında bu yeni siyasal bağı adlandıran kavram sence hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Millî değerler etrafında birleşildiğine göre hanedan-kul anlayışı hanedan-millet anlayışına dönüşmüştür sanıp E şıkkını işaretledim."},
                {"role": "assistant", "content": "Dikkat et: o ifadede hâlâ 'hanedan' kelimesi korunuyor; oysa Türkiye Cumhuriyeti ile saltanat ve hanedan egemenliği kaldırılıp halkın kendi egemenliğine dayalı bir hukuk bağı kuruldu. Hanedanın yerini tamamen devletin, kulun yerini de hak sahibi eşit bireyin aldığı ilişki hangisidir?"},
            ],
            "Cumhuriyette artık hanedan kalmadığına göre yeni bağın içinde 'hanedan' kelimesi olamazmış.",
            "Saltanatın kaldırılmasıyla siyasal egemenlik bir aileden alınıp millete geçtiği için artık hanedana dayalı bir bağ söz konusu değildir; kulun yerini hak sahibi eşit bireyin aldığı ilişki aradığımız cevaptır.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Kabile, cemaat ve toprak-sınıf anlayışları feodal ya da eski yapılara ait diye B, C, D'yi eledim."},
                {"role": "assistant", "content": "Çağdaş ulus devlet yapısına uymayan üç arkaik seçeneği pürüzsüz biçimde elemişsin. Kalan iki şık içinde biri hâlâ hanedan kavramını yaşatıyor, diğeri ise modern anayasal hukuk devletinin temel bağını kuruyor; yeni Türkiye'yi tanımlayan hangisidir?"},
            ],
            "Hanedanın yeri olmadığına göre kul yerine vatandaşlık temelini koyan ilk şık kalıyor.",
            "Tebaa konumundan eşit hak ve ödevlere sahip yurttaş konumuna geçiş, yeni kurulan millî devletin hukuki temelini oluşturur; hanedan kavramını dışarıda bırakan bu vatandaşlık tanımına yönelebilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Cemaat anlayışı ile ilk şık arasında kaldım; halkın değerleri deyince geleneksel topluluk bağı da sürdü mü diye düşündüm."},
                {"role": "assistant", "content": "Toplumsal geleneklerin sürmesi ayrı, devlet ile birey arasındaki hukuki ve siyasal ilişkinin adı ayrıdır. Millî devletin inşasında birey artık bir cemaat mensubu ya da padişahın kulu değil, doğrudan kanun önünde eşit anayasal haklara sahip bir yurttaştır. Bu siyasal bağı hangisi adlandırır?"},
            ],
            "Hukuki ve siyasal bağdan söz ediliyorsa dinî cemaat değil yurttaşlık bağı kuruluyormuş.",
            "Geleneksel topluluk aidiyeti ile bireyin devlet karşısındaki eşit hukuki statüsünü ayırman meseleyi netleştiriyor. Hanedan ve kul düzeninin yerini alan bu yeni yurttaşlık ilişkisini ifade eden seçeneğe yönelebilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Anadolu'da eskiden beylikler ve aşiretler olduğu için yeni devlet kabile-dayanışma anlayışıyla birleşti deyip B'yi seçtim."},
                {"role": "assistant", "content": "Kurtuluş Savaşı bölgesel aşiret veya kabile yapılarıyla değil, ortak tarih, dil, kültür ve ulusal egemenlik iradesiyle yeni bir Türk milleti bilinci üzerinde yükseldi. Aşiret ya da kabileye değil, doğrudan eşit hukuk sahibi birey ile cumhuriyet kurumuna dayanan kavram hangisidir?"},
            ],
            "Yeni devlet aşiretlere değil eşit bireylere ve ulus bilincine dayanıyormuş.",
            "Ulus devlet yapısı kabile ya da aşiret bağları yerine ortak kültür ve hukuk önünde eşitlik iradesi üzerine yükselir. Birey ile devlet arasındaki bu yeni siyasal bağı karşılayan kavrama odaklan.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A çıktı, devlet-yurttaş anlayışı. Hanedanın kulu olmaktan hak sahibi yurttaşa geçiş tam Cumhuriyeti anlatıyor."},
                {"role": "assistant", "content": "Millî devletin kuruluş sürecinde Türk dili, tarihi ve çağdaş değerler esas alınarak Osmanlı Devleti'ndeki hanedan-kul anlayışı terk edilmiş, yerine eşit hak ve ödevlere dayalı devlet-yurttaş anlayışı benimsenmiştir. Diğer seçenekler hanedan veya cemaat-kabile temelli eski yapıları koruduğu için doğru cevap A şıkkıdır."},
            ],
            "Kuldan yurttaşa geçiş cümlesi sorunun bütün mantığını özetliyor zaten.",
            "Millî devlet inşa edilirken Türk dili, tarihi ve çağdaş değerler etrafında birleşen yeni siyasal sistemde hanedana bağlı kul statüsü sona erip yerini devlet-yurttaş anlayışına bıraktığı için doğru cevap A şıkkıdır.",
        ),
    ],
    "authoring-127": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Kurucu Meclis ile normal yasama yapan sıradan bir meclis arasında nasıl bir fark vardır?",
            "Olağan meclisler mevcut anayasa çerçevesinde günlük yasaları yapar ve hükûmeti denetler. Kurucu Meclis ise yeni bir devlet kurulurken ya da köklü anayasa değişikliği dönemlerinde doğrudan millet adına yeni bir anayasa yapma gücüne ve kurucu iktidar yetkisine sahip özel meclistir. Seçenekler arasında kurucu iktidar niteliğini doğrudan yansıtan tanım hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Meclis görevi gereği hükûmeti denetlediği için yalnızca yürütme organını denetlemekle görevlidir deyip A'yı seçtim."},
                {"role": "assistant", "content": "Yürütmeyi denetlemek olağan bir parlamentonun rutin işlerinden sadece biridir; kaldı ki seçenekteki 'yalnızca yürütme organını denetlemek' ifadesi yasa ve anayasa yapma gücünü tamamen yok sayıyor. 'Kurucu' sıfatı bir meclise sıradan denetim dışında hangi temel ve belirleyici yetkiyi verir?"},
            ],
            "'Kurucu' kelimesi mevcut sistemi denetlemek değil, temel anayasayı bizzat kurup yazmak anlamındaymış.",
            "Olağan bir parlamentonun denetim işleviyle anayasal düzeni baştan oluşturan iktidar gücünü birbirinden ayırdın. Bu ayırt edici anayasa yapma yetkisini merkeze alan ifadeyi seçenekler arasında görebilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Belediye işleri (C), tüm üyelerin padişahça atanması (B) ve yalnızca yargıyı kullanma (E) kurucu meclisle ilgisiz deyip üçünü eledim."},
                {"role": "assistant", "content": "Kurucu meclis tanımına ters düşen üç seçeneği çok yerinde ayıklamışsın. Kalan iki seçenekten biri meclisi yalnız hükûmet denetimine hapsederken öbürü doğrudan yeni anayasa oluşturma ve kurucu iktidar kullanma yetkisinden söz ediyor; adı üzerindeki temel özellik hangisidir?"},
            ],
            "Yeni anayasa yapma ve kurucu iktidar yetkisi doğrudan ismini açıklayan özellik oluyor.",
            "Olağan yasama veya yalnızca hükûmet denetimi mevcut anayasanın içinde kalırken, millet adına yeni anayasa oluşturmak kurucu iktidarın ayırt edici yetkisidir; bu tanımı veren ifade sorudaki ölçütü karşılar.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "D seçeneği ile E seçeneği arasında kaldım; 1921'deki Birinci TBMM'de kuvvetler birliği varken yargı yetkisi de onda değil miydi?"},
                {"role": "assistant", "content": "Birinci TBMM İstiklal Mahkemeleri üzerinden yargı yetkisine de sahip olmuştu ama 'Kurucu Meclis' genel kavramının temel tanımı sadece yargı yetkisini kullanmak değildir; bir meclisi 'kurucu' yapan temel nitelik, millet adına yeni bir anayasal düzeni kurma ve anayasayı bizzat yapma gücüdür. İkisinden hangisi genel kurumsal tanımdır?"},
            ],
            "İstiklal Mahkemeleri özel bir yetkiymiş; bir meclisi kurucu yapan şey yeni anayasa yapma yetkisiymiş.",
            "İstiklal Mahkemeleri gibi dönemsel bir yargı aracını Kurucu Meclis kavramının temel tanımından ayırman yerinde; bir meclise 'kurucu' niteliğini kazandıran asıl anayasal yetki hangisi oluyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Osmanlı Meclisi'ndeki Ayan Meclisi padişahça atandığı için kurucu meclis üyelerinin de tamamını padişah atar sanıp B'yi seçtim."},
                {"role": "assistant", "content": "Ayan Meclisi üyelerinin padişah tarafından atanması monarşik meşrutiyet meclisinin bir özelliğiydi ve Ayan Meclisi yeni bir anayasa yapan kurucu meclis değildi; tam aksine Kurucu Meclis yetkisini padişahtan değil milletten alarak yeni anayasayı oluşturur. Yetkisini milletten alan bu özel meclis tanımını seçeneklerde nasıl ayırt edebilirsin?"},
            ],
            "Ayan Meclisi atamalı üst meclismiş, Kurucu Meclis ise milletten aldığı güçle anayasa yaparmış.",
            "Atamayla oluşan Ayan Meclisi meşrutiyet düzeninin bir organıydı; Kurucu Meclis ise yetkisini doğrudan milletten alarak temel yasayı şekillendirir. Bu kurucu niteliği açıkça yansıtan tanımı gözden geçir.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm D çıktı. Birinci TBMM de 1921 Teşkilât-ı Esasiye'yi yaptığı için kurucu meclis sayılıyor değil mi?"},
                {"role": "assistant", "content": "Kurucu Meclis, millet adına yeni bir anayasa yapma gücü ve kurucu iktidar yetkisine sahip özel meclisi ifade eder; nitekim 1921 Anayasası'nı yapan Birinci TBMM bu özelliği taşır. Diğer şıklar yürütme denetimiyle sınırladığı veya yargı, belediye ve padişah ataması gibi ilgisiz görevler verdiği için doğru yanıt D şıkkıdır."},
            ],
            "Kavram doğrudan kendi adını açıklayan cümleyle verilmiş zaten.",
            "Kurucu Meclis, mevcut yasaları işleten olağan meclislerden farklı olarak millet adına yeni anayasa yapma gücüne ve kurucu iktidar yetkisine sahip özel meclis olduğundan doğru cevap D şıkkıdır.",
        ),
    ],
    "authoring-178": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Pembe Cami tam olarak nerede bulunuyor ve hangi mimari geleneği yansıtıyor?",
            "Pembe Cami, 1795 yılında Almanya'daki Schwetzingen Sarayı'nın bahçesinde Fransız mimar Nicolas de Pigage tarafından Osmanlı mimarisinden esinlenerek yapılmış ünlü bir kültürel etkileşim eseridir. Seçenekler arasında yapının bulunduğu ülkeyi ve esin kaynağını doğru veren ifade sence hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Fransız mimar tasarladığı için bu yapı Fransa'da bir sarayın ana binası olarak yapılmıştır deyip E'yi seçtim."},
                {"role": "assistant", "content": "Mimarı gerçekten Nicolas de Pigage adlı Fransız bir mimardı ama yapı Fransa'da değil, komşu ülkedeki Schwetzingen Sarayı'nın ana binası yerine bahçesine yapılmış bir bahçe camiidir ve esin kaynağı doğrudan Osmanlı mimarisidir. Ülke ve esinlenme bilgisine göre seçeneklere tekrar bak."},
            ],
            "Mimar Fransız olsa da yapı Fransa'daki ana saray binası değil, Almanya'daki bahçedeymiş.",
            "Tasarımcının Fransız kökeni ile yapının inşa edildiği ülkeyi ve bahçe köşkü işlevini ayrı yere koyman önemliydi. Schwetzingen Sarayı'nın bulunduğu coğrafyayı ve mimari esinlenmeyi birlikte veren ifadeye bak.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Mimar Sinan çok daha önce 1500'lerde yaşadığı için C olamaz, Osmanlı toprağında da değil diye B'yi eledim."},
                {"role": "assistant", "content": "Mimar Sinan dönemini ve Osmanlı coğrafyası dışındaki konumunu çok yerinde elemişsin. Avrupa'da Osmanlı sanatına duyulan hayranlık ('Turquerie' akımı) sonucu bir saray bahçesinde Osmanlı mimarisinden esinlenilerek inşa edilen bu yapının hangi ülkede bulunduğunu hatırlayabiliyor musun?"},
            ],
            "Schwetzingen Sarayı Almanya'daydı, doğrudan Osmanlı mimarisinden esinlenilmişti.",
            "Avrupa'daki Osmanlı sanat ilgisinin somut bir örneği olan bu yapıyı hem ülke hem de esin kaynağı bakımından yerli yerine koydun. Bu iki bilgiyi birleştiren yargıyı ayırabilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Almanya'da olduğunu biliyorum ama tarih olarak 1795 yılı XIX. yüzyıldan önce mi yoksa değil mi diye ikilemde kaldım."},
                {"role": "assistant", "content": "Sorudaki tarih ve mekânı birlikte düşünelim: aslında hem Almanya'daki Schwetzingen Sarayı'nda Osmanlı mimarisinden esinlenilerek yapıldığı kesin olgudur hem de soru özellikle kültürel etkileşim başlığı altında bu caminin nerede ve hangi mimariden esinlenerek kurulduğunu ölçmektedir. Doğrudan bu etkileşimi ve ülkeyi açıkça söyleyen ifadeye odaklan."},
            ],
            "Konunun kültürel etkileşim ünitesinden geldiğini düşününce Almanya ve Osmanlı mimarisi esinlenmesi asıl vurguymuş.",
            "Kültürel etkileşim çerçevesini merkeze aldığında hem yapının bulunduğu ülke hem de ilham aldığı mimari gelenek net biçimde birleşiyor. Bu doğrultuda değerlendirmeni sonuçlandırabilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Osmanlı mimarisinden esinlendiğine ve cami olduğuna göre kesinlikle Osmanlı topraklarında inşa edilmiştir diye B'yi işaretledim."},
                {"role": "assistant", "content": "Osmanlı topraklarında yapılan bir cami için zaten 'Osmanlı mimarisinden esinlenerek inşa edildi' demeye gerek kalmazdı; bu eseri özel kılan yönü, Avrupa'daki bir saray bahçesine bu mimari tarzdan esinlenilerek yapılmış olmasıdır. 1795'te Schwetzingen Sarayı bahçesinde yer alan bu yapı hangi ülkededir?"},
            ],
            "Avrupa'da Osmanlı tarzı merakından dolayı bir saray bahçesine yapıldığı için ilginçmiş zaten!",
            "Osmanlı topraklarındaki bir yapıda zaten kendi mimari geleneği sürerdi; bu eseri kültürel etkileşim örneği kılan nokta, bir Avrupa sarayının bahçesinde Osmanlı üslubundan esinlenilerek kurulmuş olmasıdır.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A çıktı. Avrupalıların İznik çinileri yanında Osmanlı mimarisinden de etkilenmesine güzel bir örnekmiş."},
                {"role": "assistant", "content": "Pembe Cami, 1795 yılında Fransız mimar Nicolas de Pigage tarafından Almanya'daki Schwetzingen Sarayı'nın bahçesinde Osmanlı mimarisinden esinlenerek inşa edilmiştir. Bu nedenle doğrudan kültürel etkileşim olgusunu veren A şıkkı doğru yanıt olarak öne çıkar."},
            ],
            "Demek ki XVIII. yüzyılda Avrupa saray bahçelerinde bile Osmanlı tarzı binalar yapılıyormuş.",
            "Pembe Cami, 1795'te Fransız mimar Nicolas de Pigage tarafından Almanya'daki Schwetzingen Sarayı'nın bahçesinde Osmanlı mimarisinden esinlenerek inşa edildiği için kültürel etkileşim örneğidir; diğer şıklar yer, dönem veya mimarı yanlış verdiğinden doğru cevap A şıkkıdır.",
        ),
    ],
    "authoring-180": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "XIX. yüzyıldaki Osmanlıcılık fikir akımının İslamcılık ve Türkçülükten farkı neydi?",
            "Osmanlı Devleti dağılma tehlikesine karşı tüm tebaayı bir arada tutmak için çeşitli fikir akımları geliştirdi: İslamcılık Müslüman birliğini, Türkçülük ise Türk ulus bilincini merkeze alırken; Osmanlıcılık din, dil veya etnik köken ayırt etmeden devlet sınırları içindeki herkesi hak ve görevlerde eşitleyip ortak bir 'Osmanlı milleti' kimliği yaratmayı esas aldı. Osmanlıcılığın bu birleştirici ve eşitleyici yaklaşımını hangi seçenek tam olarak karşılıyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Milliyetçilik çağında ortaya çıktığı için her ulusun kendi bağımsız devletini kurmasını esas alır diye A şıkkını seçtim."},
                {"role": "assistant", "content": "Her ulusun kendi ayrı devletini kurması Fransız İhtilali sonrası ayrılıkçı milliyetçiliğin talebidir; oysa Osmanlı aydınları tam da bu ayrılma ve dağılmayı durdurmak amacıyla Osmanlıcılık fikrini ortaya atmışlardı. Parçalanmayı önlemek için tüm unsurları tek çatı altında nasıl bir arada tutmayı hedeflediler?"},
            ],
            "Her ulus ayrılırsa Osmanlı zaten dağılırdı; Osmanlıcılık herkesi içeride eşit tutup bir arada tutma çabasıymış.",
            "Ayrılıkçı akımlarla bu dağılmayı önlemeyi amaçlayan birleştirici devlet fikrini net biçimde ayırdın. Tüm tebaayı ortak haklar çevresinde eşitleyerek bir arada tutmayı hedefleyen ifadeye yönelebilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Sadece askerî yeniliklere kapanma (B), fikirlerden uzak durma (C) ve Batılıların iç işine karışmasını isteme (D) Osmanlıcılıkla ilgisiz diye üçünü eledim."},
                {"role": "assistant", "content": "Devleti korumaya çalışan bir fikir akımıyla taban tabana zıt üç seçeneği başarıyla elemişsin. Kalan iki seçenekten biri imparatorluğun ayrı devletlere bölünmesini savunuyor, öbürü ise dil, din ve ırk farkı gözetmeden bütün unsurları haklar ve ödevler önünde eşitlemeyi hedefliyor; Osmanlı'yı kurtarmak isteyen fikir hangisi olur?"},
            ],
            "Ayakta tutma amacı taşıyorsa ayrı devlet kurma değil, ortak eşit bir millet oluşturma hedeflenmiş.",
            "Osmanlıcılık ayrılıkçı hareketlerin devleti parçalamasını önlemek için geliştirildiğinden ayrı devletler kurulmasını değil, sınırlar içindeki herkesi hak ve ödevlerde eşitleyen ortak bir kimliği savunur; bu tanıma yönelebilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "D seçeneği ile E seçeneği arasında kaldım; Tanzimat ve Islahat süreçlerinde Batılıların baskısı da etkili olmamış mıydı?"},
                {"role": "assistant", "content": "Batılı devletlerin azınlıklar üzerinden baskı kurduğu doğrudur ama Osmanlıcılık fikir akımının amacı Batılı devletlerin iç işlerimize karışmasını sağlamak değil, aksine azınlıkları devlete bağlı eşit vatandaşlar kılarak yabancı devletlerin karışma bahanesini ortadan kaldırmaktı. Buna göre kendi hedefini hangi şık ifade eder?"},
            ],
            "Yabancıların karışmasını istemek değil, eşitlik sağlayarak ayrılığa ve dış müdahaleye engel olmakmış asıl hedef.",
            "Azınlıkları devlete bağlayarak dış müdahalenin bahanesini ortadan kaldırma amacı ile yabancı müdahalesi istemeyi birbirinden ayırdın; dil, din ve ırk ayrımı gözetmeyen bu ortak kimlik hedefi hangisinde anlatılıyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Osmanlı bu fikirle sadece askerî alandaki geri kalmışlığı kapatmak istedi diye yalnızca askerî yenilikleri seçtim."},
                {"role": "assistant", "content": "Yalnızca askerî yeniliklere yönelmek bu fikir akımının kapsamını daraltır; Tanzimat ve Meşrutiyet dönemlerinde devleti dağılmaktan korumak için ortaya atılan Osmanlıcılık doğrudan siyasal ve toplumsal bütünlüğü hedefliyordu. Tüm unsurları haklar ve ödevler bakımından eşitleyen bu yaklaşım hangi seçenekte yer alıyor?"},
            ],
            "XVIII. yüzyıl sadece askerî ıslahatlardı, XIX. yüzyıl fikir akımları toplumsal-siyasal birliği hedeflemiş.",
            "Askerî alanla sınırlı kalan önceki dönem ıslahatlarından farklı olarak XIX. yüzyıl fikir akımları devletin toplumsal ve siyasal bütünlüğünü korumayı amaçladı; eşit haklara dayalı birlik anlayışını veren yargıyı bulabilirsin.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıktı. Balkan Savaşları sonrası azınlıklar yine de ayrılınca bu fikir etkisini yitirmişti değil mi?"},
                {"role": "assistant", "content": "Tanzimat ve Meşrutiyet dönemlerinde devleti dağılmaktan kurtarmak için savunulan Osmanlıcılık fikri, Osmanlı topraklarındaki bütün ulusları dil, din ve ırk ayrımı gözetmeksizin hak ve ödevlerde eşitleyerek tek bir 'Osmanlı milleti' oluşturmayı esas alır; Balkan Savaşları'yla etkisini yitirmiştir. Diğer şıklar bu amacın tam tersi olduğundan doğru cevap E şıkkıdır."},
            ],
            "Baştan amacını ve sonraki kırılmasını da bağlayınca konu iyice oturdu.",
            "Tanzimat ve Meşrutiyet dönemlerinde devleti dağılmaktan kurtarmayı amaçlayan Osmanlıcılık, Osmanlı topraklarındaki bütün ulusları dil, din ve ırk ayrımı gözetmeden haklarda ve ödevlerde eşitleyerek tek bir 'Osmanlı milleti' oluşturmayı esas aldığı için doğru cevap E şıkkıdır.",
        ),
    ],
    "authoring-181": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Osmanlı Devleti I. Dünya Savaşı'nda kendi sınırları dışındaki Galiçya, Makedonya ve Romanya'da neden savaştı?",
            "I. Dünya Savaşı'nda Osmanlı yalnızca kendi topraklarını savunmadı; Avrupa'daki İttifak bloku ortakları olan Bulgaristan ve Avusturya-Macaristan'ı Rus ile İtilaf baskısına karşı rahatlatmak için sınır ötesine de kolordular gönderdi. Hatta Rusya savaştan çekilince bu cepheler kapandı. Osmanlı ordusunun sınır ötesine asker göndermesindeki bu temel gerekçe sence hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Oralar Balkan toprakları olduğu için Osmanlı Balkan Savaşları'nda kaybettiği yerleri geri alıp yeni topraklar kazanmak istedi diye D'yi seçtim."},
                {"role": "assistant", "content": "Makedonya ve Romanya sınırına yakınlığı bu çağrışımı yaptırmış ama Galiçya bugünkü Polonya-Ukrayna bölgesindedir ve zaten bu cephelerdeki müttefikimiz Bulgaristan da Makedonya üzerinde hak iddia eden ortaktı. Osmanlı buralara fetih için değil, Bulgaristan ve Avusturya-Macaristan'ın cephe yükünü hafifletmek için ne amacıyla asker gönderdi?"},
            ],
            "Galiçya Osmanlı'nın eski toprağı değildi zaten; Bulgaristan ve Avusturya'nın yanında cephe tutmakmış amaç.",
            "Galiçya örneğini de dikkate alınca meselenin eski toprakları geri almak olmadığı görülüyor; Osmanlı kuvvetlerinin Bulgaristan ve Avusturya-Macaristan'ı rahatlatmak için bu cephelerde bulunmasının asıl nedeni hangi seçenekte özetleniyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Boğazlar zaten elimizdeydi (A) ve iç isyan yoktu (E) deyip ikisini eledim; ama Rusya'ya karşı tek başımıza savaşmak mı yoksa ittifak yardımı mı arasında kaldım."},
                {"role": "assistant", "content": "Boğazlar ve iç isyan seçeneklerini doğru elemişsin. Galiçya ve Romanya hatlarında Osmanlı ordusu 'tek başına' mı savaştı, yoksa Avusturya-Macaristan ve Almanya/Bulgaristan birlikleriyle aynı siperlerde omuz omuza destek amacıyla mı çarpıştı?"},
            ],
            "Tek başına değil, Avusturya-Macaristan ve Bulgaristan cephelerini desteklemek için gidilmişti.",
            "Osmanlı Devleti bu sınır ötesi hatlarda kendi cephesini tek başına açmadı; İttifak grubundaki ortakları Bulgaristan ve Avusturya-Macaristan üzerindeki baskıyı hafifletmek için destek gönderdi, bu yardımı anlatan cümle öne çıkıyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B seçeneği ile C seçeneği arasında kaldım; Galiçya'da esas düşmanımız yine Rusya olduğu için Rusya'ya karşı savaşmış olmuyor muyuz?"},
                {"role": "assistant", "content": "Ruslara karşı savaşıldığı doğru ama dikkat edersen o seçenekte 'Rusya'ya karşı tek başına savaşmak' diyor. Oysa Osmanlı'nın kendi Rus cephesi Kafkas Cephesi'ydi; Galiçya, Romanya ve Makedonya ise Alman-Avusturya-Bulgar cepheleriydi ve Osmanlı oralara yalnızca kendi ittifak ortaklarını takviye etmek için asker yollamıştı. Bu durumda hangisi doğrudur?"},
            ],
            "Kendi Rus cephemiz Kafkas'tı; Balkan ve Galiçya hatlarına müttefik ordulara destek için gidilmiş.",
            "Osmanlı'nın doğrudan kendi sınır savunma hatlarıyla ittifak ortaklarını takviye etmek için asker gönderdiği cepheleri birbirinden ayırdın. Bu dayanışma amacını yansıtan yargıyı kalanlar arasından ayırt edebilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Rusların Romanya üzerinden İstanbul'a inip Boğazları almasını önlemek için asıl amaç Boğazları ele geçirmekti diye A'yı seçtim."},
                {"role": "assistant", "content": "I. Dünya Savaşı boyunca Boğazlar zaten Osmanlı egemenliğindeydi, yani Osmanlı'nın kendi Boğazlarını 'ele geçirmek' için Galiçya'ya asker göndermesi söz konusu olamaz. Bu sınır ötesi cephelerin ortak özelliği Almanya'nın kurduğu bloktaki hangi devletlere destek vermektir?"},
            ],
            "Boğazlar zaten Osmanlı'nın elindeymiş, oraya Avusturya ve Bulgaristan'a yardım için asker gönderilmiş.",
            "Boğazlar zaten Osmanlı kontrolünde olduğu için sınır dışındaki bu hatlara gidişin fetih amacı taşımadığı ortaya çıkıyor; Bulgaristan ve Avusturya-Macaristan cephelerindeki bu askerî varlığın gerekçesi sence hangisidir?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm C çıktı. Rusya'da 1917'de ihtilal çıkıp savaştan çekilince bu cepheler kendiliğinden kapanmış mıydı?"},
                {"role": "assistant", "content": "Galiçya, Makedonya ve Romanya cepheleri Osmanlı Devleti'nin kendi topraklarını savunduğu değil, müttefikleri Bulgaristan ve Avusturya-Macaristan'a yardım etmek amacıyla asker gönderdiği sınır ötesi cephelerdi ve Rusya'nın savaştan çekilmesiyle kapandı. Diğer dört seçenek coğrafi ve ittifak gerçekleriyle çeliştiği için doğru cevap C şıkkıdır."},
            ],
            "Savunma, taarruz ve yardım cepheleri diye üçe ayırınca bu üçü hep yardım grubundaymış.",
            "Galiçya, Makedonya ve Romanya cepheleri Osmanlı Devleti'nin toprak kazanmak veya kendi sınırlarını savunmak için değil, müttefikleri Bulgaristan ve Avusturya-Macaristan İmparatorluğu'na yardım etmek amacıyla asker gönderdiği cepheler olduğu için doğru cevap C şıkkıdır.",
        ),
    ],
}
