"""Hand-crafted 6-turn calibration scenarios for Batch 2 (questions B2.1..B2.12)."""
from __future__ import annotations

from typing import Any

from . import sc

BATCH_02: dict[str, list[dict[str, Any]]] = {
    "licensed-61f6fa7d896f8913396b": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Has arazi tam olarak kime veriliyordu, sadece padişaha ait topraklar mıydı?",
            "Has, yıllık geliri 100 bin akçeden fazla olan en üst düzey dirlik arazisidir ve yalnızca padişahla sınırlı değildir. Divân-ı Hümâyun üyeleri ve taşradaki en büyük mülki amirler de bu geliri alıyordu; üç görevlinin statüsünü bu ölçüte göre değerlendir.",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Beylerbeyi taşrada görev yaptığı için zeamet ya da tımar alır diye düşündüm, o yüzden sadece I ve II dedim."},
                {"role": "assistant", "content": "Taşradaki sipahilerin tımar aldığını bilmen doğru bir ayrım; ama beylerbeyi sıradan bir sipahi mi yoksa Osmanlı'nın en büyük idari birimi olan eyaletin başındaki yüksek dereceli yönetici mi?"},
            ],
            "Eyaletlerin başındaki en yüksek yöneticiymiş, başında bulunduğu alan sancaktan bile büyük.",
            "Bu görev ağırlığını düşündüğünde beylerbeyinin gelir sınıfı da aynı ölçüde yüksek olmalı; savaşta kapı halkı ve tımarlı sipahilerle sefere çıkan bu yöneticinin de dirlik hiyerarşisindeki yerini katıp tekrar bak.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Veziriazam ve vezirler Divân-ı Hümâyun üyesi oldukları için I ve II'yi kesin aldım."},
                {"role": "assistant", "content": "Divân üyelerinin üst düzey dirlik aldığını yakalaman sağlam bir çıkış noktası. Peki en büyük mülki idare biriminin başında bulunan ve hizmetleri karşılığında yüksek dirlik geliri alan taşra yöneticisi bu gruba girmez mi?"},
            ],
            "Taşra yöneticisi olduğu için gelirinin hazineden ya da daha küçük dirlikten ayrıldığını sanmıştım.",
            "Eyalet yönetimi hem idari hem askerî yükü en ağır görevlerden biriydi ve karşılığı en yüksek gelir diliminden verilirdi. Üçüncü görevliyi de divân üyeleriyle aynı gelir basamağında değerlendirip kararını ver.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "I ve II kesin var gibi geliyor ama III yüzünden D ile E arasında kaldım."},
                {"role": "assistant", "content": "Kararsızlığın yalnızca beylerbeyinin has alıp almadığına dayanıyor; dirlikler yıllık gelirine göre has, zeamet ve tımar olarak ayrılırken eyaletleri yöneten askerî sınıf amirleri hangi basamaktaydı?"},
            ],
            "Subaşı ve kadı gibi orta düzey görevliler zeamet alıyorsa beylerbeyi daha üstte olmalı sanki.",
            "Yetki sıralamasında sancak beyinin bile üstünde yer alan beylerbeyini düşününce tereddüdün netleşir. Üç öncülün hepsinin aynı gelir diliminde olup olmadığını buna göre kesinleştir.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Vezir sadece veziriazamın yardımcısı olduğu için onun geliri zeamettir diye Yalnız I'i işaretledim."},
                {"role": "assistant", "content": "Vezirlerin veziriazama bağlı çalışması gelir basamaklarını zeamete düşürmez; Osmanlı'da yıllık geliri 100 bin akçenin üzerindeki has araziler hangi yüksek devlet görevlilerine tahsis edilirdi?"},
            ],
            "Padişahın dışında divânın bütün büyük üyelerine veriliyorsa vezirler de alıyormuş demek.",
            "Ölçütün görevlerin ast-üst ilişkisi değil, yüksek dereceli devlet yöneticisi olmak olduğunu fark ettin. Şimdi sayılan üç makamın tamamını bu yüksek görevli sınıfı içinde yeniden gözden geçir.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıktı. Sancak beyi bile has alabiliyorsa üçünün birden alması normalmiş."},
                {"role": "assistant", "content": "Yıllık geliri 100 bin akçeden fazla olan has dirlikleri padişah ve hanedan üyelerinin yanı sıra Divân-ı Hümâyun üyeleri ile taşradaki yüksek dereceli yöneticilere verilirdi. Dolayısıyla veziriazam, vezir ve eyaletlerin başındaki beylerbeyinin tamamı hizmetleri karşılığında has geliri alırdı."},
            ],
            "Anlaşıldı, hem merkezdeki divân üyeleri hem de en üst taşra yöneticisi bu dilime giriyormuş.",
            "Has dirlikler Divân-ı Hümâyun üyeleri ile en üst taşra yöneticilerine verildiği için veziriazam, vezir ve beylerbeyi aynı gelir basamağında buluşur; dolayısıyla I, II ve III'ü kapsayan E şıkkı doğru yanıttır.",
        ),
    ],
    "licensed-0fc68ac2f78b1a0c7bd7": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Millet Mektepleri tam olarak ne amaçla açılmıştı, normal ilkokullardan farkı neydi?",
            "Millet Mektepleri, 1928'deki Harf İnkılâbı'nın ardından yeni Türk alfabesini halka kısa sürede öğretmek ve okuryazar oranını yükseltmek için açılan yaygın eğitim kurumlarıydı. Seçeneklerdeki üç kurumun ortak paydasının toplumun eğitim ve kültür seviyesini yükseltmek olup olmadığını incele.",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Türk Tarih Kurumu sadece tarihçilerin bilimsel araştırma yaptığı yer diye halkın kültür düzeyiyle ilgisi yok sandım, I ve II dedim."},
                {"role": "assistant", "content": "Türk Tarih Kurumu'nun akademik çalışmalar yaptığına katılıyorum; fakat toplumun kendi tarih bilincini kazanması ve ulusal kültürünü geliştirmesi bu kurumun amaçları dışında mı kalır?"},
            ],
            "Doğru, ulusal tarih bilinci ve konferanslar sonuçta toplumun kültür düzeyini de yükseltiyor.",
            "Üçüncü gelişmenin de okul dışındaki toplumsal kültür birikimine doğrudan katkı sunduğunu gördün. Eğitim birliğini sağlayan, okuryazarlığı yayan ve tarih kültürünü derinleştiren bu üç adımı birlikte değerlendir.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Tevhid-i Tedrisat eğitim birliğini getirdi, Millet Mektepleri de okuma yazma öğrettiği için I ve II kesin var."},
                {"role": "assistant", "content": "Eğitim ve okuryazarlık alanındaki ilk iki adımı sağlam biçimde ilişkilendirmişsin. Sorudaki 'bilgi ve kültür düzeyi' ifadesi yalnızca okuma yazmayla mı sınırlı yoksa tarih araştırmalarıyla toplumsal bilinci güçlendirmeyi de kapsar mı?"},
            ],
            "Kültür düzeyi deyince tarih bilincinin geliştirilmesi de işin içine giriyor aslında.",
            "Sorunun yalnızca temel okuma yazmayı değil toplumun genel bilgi ve kültür düzeyini sorduğunu fark ettin. Buna göre üçüncü gelişmeyi de kapsayıp kapsamadığını netleştir.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Cumhuriyet Dönemi'nde halkın eğitimine bakan I ve II mi yoksa hepsini alan III'lü seçenek mi arasında kaldım."},
                {"role": "assistant", "content": "Kararsızlığın Tevhid-i Tedrisat ve Millet Mektepleri yanında Türk Tarih Kurumu'nun yer alıp almayacağında toplanıyor. Sadece okul eğitimi verenler mi kültür düzeyini geliştirir, yoksa milli tarihi aydınlatıp yaygınlaştıran bir kurum da bu amaca hizmet eder mi?"},
            ],
            "Milli tarihi araştırıp yaymak da doğrudan toplumun bilgi ve kültür seviyesini artırmaya yönelikmiş.",
            "Okul çağındakileri, yetişkin okuryazarları ve tarihsel kültür birikimini ayrı ayrı hedefleyen bu üç adımın tamamı toplumun bilgi ve kültür düzeyini artırdığına göre hangileri birlikte alınmalıdır?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Millet Mektepleri yetişkinlere kurs verdiği için okul sayılmaz, o yüzden sadece I dedim."},
                {"role": "assistant", "content": "Millet Mekteplerinin yaygın eğitim kurumu olması, toplumun bilgi ve kültür düzeyini artırma etkisini azaltmaz; aksine 1925'te yüzde 10,5 olan okuryazarlık oranını 1935'te yüzde 20,4'e çıkarmış. Toplumun bilgi düzeyini doğrudan etkileyen bu kurumlar arasında hangilerini dışarıda bırakabilirsin?"},
            ],
            "Yüzde ondan yirmiye çıkmışsa toplumun okuryazarlığı doğrudan gelişmiş demektir, onu da katmalıyım.",
            "Soru yalnızca örgün okulları değil, toplumun bilgi ve kültür düzeyini yükselten tüm faaliyetleri soruyor. Hem eğitim birliğini hem okuryazarlık seferberliğini hem de tarih kurumunu aynı ölçüt altında tart.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E imiş, Millet Mekteplerinin 1928'de açıldığını tekrar hatırladım."},
                {"role": "assistant", "content": "Tevhid-i Tedrisat Kanunu ile öğretim kurumları tek çatı altında toplanıp ilköğretim zorunlu ve parasız hâle getirildi. 1928'de kurulan Millet Mektepleri yetişkinlere yeni alfabeyi öğreterek okuryazarlığı iki katına yaklaştırdı; Türk Tarih Kurumu da bilimsel tarih araştırmalarıyla toplumun kültür ufkunu genişletti."},
            ],
            "Üçü de farklı yaş ve alanlardan toplumu besleyen adımlarmış.",
            "Tevhid-i Tedrisat örgün eğitimi, Millet Mektepleri yaygın okuryazarlığı, Türk Tarih Kurumu ise tarih bilincini yükselterek toplumun bilgi ve kültür düzeyini artırdığı için I, II ve III'ü kapsayan E şıkkı doğru yanıttır.",
        ),
    ],
    "licensed-49697ad6b020cc10dcaf": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Pencik kelimesini ilk kez duyuyorum, devşirme sistemiyle aynı şey miydi?",
            "Farsçada 'beşte bir' anlamına gelen penç sözcüğünden türeyen pencik sistemi, devşirmeden önceki uygulamadır ve seferlerde ele geçirilen erkek esirler üzerinden işler. Seçenekler arasında özellikle savaş tutsaklarının beşte birlik oranını anlatan ifade hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Devlet arazilerinin askerlere bırakılması da kapıkulu ve askerlikle ilgili diye A şıkkına gittim."},
                {"role": "assistant", "content": "Toprak gelirlerinin hizmet karşılığı askerlere verilmesi tımar ya da dirlik sisteminin tanımıdır; oysa pencik doğrudan savaşta ele geçirilen insan kaynağının değerlendirilmesiyle ilgilidir. Bu farkı düşünerek seçenekleri tekrar oku."},
            ],
            "A şıkkı dirlik sistemiymiş o zaman, pencikte toprak geliri yok yani.",
            "Birinde toprak geliri sipahiye bırakılırken öbüründe savaş ganimeti olarak gelen tutsakların orduya kazandırılması söz konusudur. Tutsakların belli bir payının Acemi Ocağına alınmasını anlatan seçenek hangisidir?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Vergi ihalesi iltizam, mal el koyma da müsadere olduğu için C ve D'yi eledim."},
                {"role": "assistant", "content": "Mali ve hukuki kavramları isabetli biçimde ayırmışsın. Kalanlar arasında tarım arazilerinin sayımı tahrir, askerlere toprak geliri verilmesi de tımar olduğuna göre pencik sözcüğünün 'beşte bir' anlamına karşılık gelen seçenek hangisi?"},
            ],
            "Kayıt altına alma tahrir, toprak geliri de dirlikse pencik esirlerle ilgili olan kalıyor.",
            "Kullandığın eleme yolu seni doğrudan kavrama yaklaştırdı; tahrir toprak yazımı, dirlik ise hizmet karşılığı arazi geliri olduğuna göre 'penç-yek' yani beşte bir payın askerî eğitim ocağına aktarılmasını tarif eden seçenek hangisi kalıyor?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B seçeneğindeki tarım arazisi kaydıyla E seçeneği arasında kaldım, ikisi de kuruluş dönemi uygulaması gibi."},
                {"role": "assistant", "content": "Karamanlı Rüstem Paşa'nın da işaret ettiği üzere pencik kuralı tarım topraklarının yazımıyla değil, savaş alanındaki esirlerden devlete düşen beşte birlik payla ilgilidir. İki şıktan hangisi toprak tahririni, hangisi askerî esir payını anlatıyor?"},
            ],
            "Tarım arazisi kaydı tahrir defterleri oluyor, pencik tamamen esirlerin beşte birine dayanıyormuş.",
            "Tahrir defterlerini toprak yazımına ayırıp pencikteki beşte bir oranını hatırlaman iki uygulamayı net biçimde ayırıyor; savaş alanından elde edilen esir payını askerî eğitime bağlayan ifade zaten ortaya çıkıyor.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "İltizamda da devlet gelirinin bir kısmı başkasına devredildiği için pencik de beşte bir vergi toplamadır deyip C'yi seçtim."},
                {"role": "assistant", "content": "İltizamda mukataa denilen vergi gelirleri peşin bedel karşılığında mültezime ihale edilirdi; ancak pencikte para veya vergi ihalesi değil, fetihten elde edilen savaş esirlerinin beşte birinin devlet hizmetine alınması söz konusudur. Para-vergi odaklı seçenekleri buna göre yeniden ele."},
            ],
            "Yani pencik doğrudan nakit vergi değil, esirlerin bir kısmının orduya alınmasıyla ilgiliymiş.",
            "Mali sistemle orduya insan kaynağı sağlayan uygulamayı birbirinden ayırdığında soru sadeleşiyor. Savaş esirlerini ve Acemi Ocağını birlikte anan seçeneğe yönel.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıktı. I. Murad dönemindeki bu kuralı kimler önermişti?"},
                {"role": "assistant", "content": "Kaynaklarda Karamanlı Rüstem Paşa ile Kazasker Çandarlı Halil'in savaş esirlerinin beşte birinin devlete ait olduğu görüşünü dile getirdiği aktarılır. Böylece elde edilen esirler Acemi Ocağına alınarak kapıkulu ordusunun insan kaynağı oluşturulmuştur."},
            ],
            "Tımar, tahrir, iltizam ve müsadere de diğer dört şıkka dağılmış oldu.",
            "Farsçada 'beşte bir' anlamına gelen penç kökünden türeyen pencik sistemi, savaş esirlerinin beşte birinin Acemi Ocağına alınmasını ifade ettiği için diğer mali ve toprak kavramlarından ayrılarak E şıkkını doğru yanıt kılar.",
        ),
    ],
    "licensed-b2c818eb08b54ba64f6e": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Kutsal Yerler Sorunu tam olarak neyi ifade ediyordu, Rusya neyi bahane etmişti?",
            "Kutsal Yerler Sorunu, Kudüs ve çevresindeki Hristiyanlarca kutsal sayılan mekânların yönetimi konusunda Katolikler ile Ortodokslar arasında çıkan anlaşmazlıktı. 1853'te Rus elçisi Mençikof'un Ortodokslar lehine egemenlik ihlali sayılan isteklerinin reddedilmesi üzerine başlayan savaşın adını seçenekler arasında ara.",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Rusya ile XIX. yüzyıldaki büyük savaş 93 Harbi olduğu için B şıkkını işaretledim."},
                {"role": "assistant", "content": "İkisi de XIX. yüzyılda Rusya ile yapıldığı için birbirine yakındır; fakat 93 Harbi 1877-1878'de Balkan bunalımı ve Panslavizm etkisiyle çıktı. Oysa 1853'te Prens Mençikof'un Kudüs'teki kutsal yerler ve Ortodokslar bahanesiyle Eflak-Boğdan'ı işgal etmesiyle başlayan savaş hangisidir?"},
            ],
            "1853-1856 yılları arasındaki savaş olması gerekiyor o hâlde, 93 Harbi daha sonraki savaşmış.",
            "Tarihi ve çıkış bahanesini birbirinden ayırdığın an doğru dönem netleşiyor. İngiltere ve Fransa'nın da Osmanlı yanında yer aldığı o 1853-1856 savaşı seçeneklerden hangisi oluyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Prut 1711'de, Çehrin de daha eski yüzyılda olduğu için C ve E şıklarını XIX. yüzyıl dışına attım."},
                {"role": "assistant", "content": "Kronoloji üzerinden XVII ve XVIII. yüzyıl savaşlarını elemiş olman çok işlevsel. Kalan şıklarda Dömeke Yunanistan'la 1897'de yapıldığına göre, Rusya'yla 1853'te Kutsal Yerler Sorunu bahanesiyle yapılan savaşla 1877-78 savaşını tarih sırasına göre nasıl ayırırsın?"},
            ],
            "Dömeke'yi de elersem 1853'teki savaşla 1877-78'deki 93 Harbi kalıyor; Kutsal Yerler 1853'ün hemen öncesindeydi.",
            "Önceki yüzyılları ve Yunan savaşını dışarıda bıraktıktan sonra geriye sadece iki Osmanlı-Rus savaşı kaldı. 1853'te Mençikof kriziyle patlak verip Kutsal Yerler Sorunu'na dayanan o savaş iki seçenekten hangisidir?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A şıkkı ile B şıkkı arasında kaldım; ikisi de 1800'lerde Rusya ile yapılan savaş değil mi?"},
                {"role": "assistant", "content": "Her ikisi de aynı yüzyılda ve Rusya'ya karşı yapıldı; ancak birinde Balkanlardaki ulusçu ayaklanmalar ve Berlin'e giden süreç belirleyicidir, diğerinde ise 1853'te Kudüs'teki kutsal mekânlar krizi sonrasında Eflak-Boğdan işgal edilmiştir. Kutsal Yerler Sorunu hangisinin doğrudan bahanesidir?"},
            ],
            "1853-1856 yıllarındaki savaş Kudüs bahanesiyle çıkmıştı diye hatırlıyorum, diğeri Balkan isyanları sonrasıydı.",
            "İki savaşın başlangıç gerekçesini ayırman aradaki benzerliği ortadan kaldırıyor. 1853'teki Kudüs merkezli krizin ardından patlak veren o savaş iki seçenekten hangisiydi?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Ruslar önce Prut Nehri'ni geçip Eflak ve Boğdan'ı işgal ettiği için adı Prut Savaşı'dır diye E'yi işaretledim."},
                {"role": "assistant", "content": "1853'te Rus ordusunun Eflak ve Boğdan'a girmek için Prut Nehri'ni geçmesi doğrudur ama bu coğrafi geçiş, XVIII. yüzyıldaki 1711 Prut Savaşı ile karıştırılmamalıdır. Sorunun 'XIX. yüzyıl' ve 'Kutsal Yerler Sorunu' vurgusuna göre 1853'te başlayan XIX. yüzyıl savaşı hangisidir?"},
            ],
            "Nehir adına takılıp yüzyılı gözden kaçırmışım, 1711 Prut değilmiş demek.",
            "Aynı nehir adının geçmesi yanıltıcı olabiliyor ama yüzyıl bilgisi kesin bir ayraçtır. Kudüs krizi sonrasında 1853 yılında başlayan XIX. yüzyıl savaşı seçeneklerden hangisidir?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A çıktı, yani Kırım Savaşı'ymış. Mençikof krizi de 1853'ün hemen başında mı yaşanmıştı?"},
                {"role": "assistant", "content": "23 Şubat 1853'te İstanbul'a gelen Rus elçisi Prens Mençikof, Kutsal Yerler Sorunu üzerinden Osmanlı egemenliğini zedeleyen talepler öne sürdü. Osmanlı yönetimi bu istekleri reddedince Rus ordusu Eflak ve Boğdan'ı işgal etti ve böylece 1853-1856 Kırım Savaşı başladı."},
            ],
            "93 Harbi 1877-78, Prut 1711, Çehrin 17. yüzyıl, Dömeke de Yunanistan savaşıymış.",
            "1853'te Kudüs ve çevresindeki Kutsal Yerler Sorunu üzerinden çıkan kriz Rusya'nın Eflak-Boğdan'ı işgaline yol açtığı için XIX. yüzyıldaki bu Osmanlı-Rus mücadelesi A şıkkındaki Kırım Savaşıdır.",
        ),
    ],
    "licensed-967db177f75e4a059f61": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Müdâfaa-i Hukuk örgütlenmesi İzmir'in işgaliyle tam olarak nasıl bir bağ kuruyor?",
            "15 Mayıs 1919'da İzmir işgal edilip İstanbul Hükûmeti buna kayıtsız kalınca Türk halkı hem silahlı savunmaya geçti hem de haklarını savunan Müdâfaa-i Hukuk cemiyetlerini Anadolu genelinde yaygınlaştırdı. Seçenekler içinde İzmir işgaline doğrudan tepki olmayan ve Doğu Anadolu'daki kolorduya dayanan gelişmeyi ayır.",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Havza Genelgesi Mustafa Kemal'in kişisel çağrısı olduğu için İzmir'e tepki sayılmaz diye E'yi seçtim."},
                {"role": "assistant", "content": "Mustafa Kemal Paşa'nın 28 Mayıs 1919'da Havza Genelgesi'ni yayımlayarak mitingler ve protesto telgrafları istemesi tam da işgallere ve özellikle İzmir'in işgaline karşı millî tepkiyi örgütleme amacı taşımıyor muydu?"},
            ],
            "Tarihi 28 Mayıs olunca doğrudan İzmir'in işgalinin hemen arkasına denk geliyor aslında.",
            "Havza Genelgesi işgale karşı halkı harekete geçiren ilk resmî çağrılardan biriydi. Bu yüzden İzmir işgaline değil, Doğu Cephesi'ndeki bambaşka bir askerî sürece ait olan seçeneği aramaya devam et.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "İstanbul mitingleri ile Kuvay-ı Millîye'nin doğması İzmir'in işgaline doğrudan tepkiydi, B ve D'yi eledim."},
                {"role": "assistant", "content": "Mitingleri ve halkın silahlı direnişe geçmesini doğru biçimde İzmir işgaline bağlamışsın. Geriye kalan üç seçenekten hangisi Batı Anadolu'daki Yunan işgaline tepki değil de başka bir cephedeki kolordunun komutanıyla ilgilidir?"},
            ],
            "Doğu'daki 15. Kolordu'yu hatırladım, orada Yunan işgaline değil terhis edilmeyen birlikle Ermenilere karşı direniş vardı.",
            "Cephe ve muhatap farkını görmen bütün düğümü çözüyor; Doğu Anadolu'daki düzenli birliğin mücadelesi Batı'daki Yunan işgaline verilen doğrudan tepkilerden ayrı bir gelişmedir.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Bölgesel cemiyetlerin yaygınlaşmasıyla Doğu'daki 15. Kolordu arasında kararsız kaldım."},
                {"role": "assistant", "content": "İzmir'in işgali haberi 16 Mayıs'ta basına yansıyınca hem Müdâfaa-i Hukuk örgütlenmesi yaygınlaştı hem de Kuvay-ı Millîye birlikleri kuruldu. Öte yandan Erzurum merkezli 15. Kolordu doğrudan 15 Mayıs İzmir işgaline karşı oluşturulmuş bir tepki hareketi miydi?"},
            ],
            "15. Kolordu Osmanlı'dan kalma düzenli birlikti ve Doğu'da Ermeni tehlikesine karşı duruyordu.",
            "Müdâfaa-i Hukuk cemiyetlerinin yayılması İzmir işgaline karşı sivil-siyasi tepkiyken, terhis edilmeyen düzenli kolordu ile Doğu Anadolu'da Ermeni tehlikesine karşı durulması farklı bir cepheye aittir; bu durumda dışarıda kalan gelişme hangisidir?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "İstanbul Hükûmeti işgale sessiz kaldığı için İstanbul'da miting yapılamamıştır diye B'yi işaretledim."},
                {"role": "assistant", "content": "Hükûmetin kayıtsız kalması halkı susturmadı; tersine 16 Mayıs'tan itibaren Halide Edip, Hamdullah Suphi ve Nakiye Hanım gibi aydınların konuşma yaptığı büyük protesto mitingleri doğrudan İstanbul'da ve Anadolu'da düzenlendi. Dolayısıyla yanlış seçeneği İstanbul mitinglerinde değil, Batı'daki bu işgale tepki olmayan gelişmede ara."},
            ],
            "Demek Sultanahmet ve diğer mitingler tam da hükûmete rağmen İstanbul'da yapılmış.",
            "Halkın hükûmetten bağımsız verdiği miting tepkisini gördüğüne göre diğer dört seçeneğe yeniden bak. Bu açıdan baktığında İzmir'in işgaliyle doğrudan ilgisi bulunmayan Doğu merkezli askerî gelişme hangisi oluyor?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm C çıktı. 15 Mayıs sonrasında tam olarak neler tepki olarak doğmuş oldu?"},
                {"role": "assistant", "content": "İzmir'in Yunanlarca işgaline karşı İstanbul'da ve Anadolu'da büyük protesto mitingleri düzenlendi, Kuvây-ı Milliye birlikleri kurularak silahlı direniş başladı, Müdâfaa-i Hukuk örgütlenmesi yayıldı ve Mustafa Kemal Paşa Havza Genelgesi'yle bu bilinci ülke çapına yaydı."},
            ],
            "15. Kolordu ise Doğu'da dağıtılmayan düzenli birlik olarak ayrı bir cephedeydi.",
            "İstanbul ve Anadolu mitingleri, Kuvay-ı Millîye, Müdâfaa-i Hukuk örgütlenmesi ve Havza Genelgesi İzmir işgaline doğrudan tepkiyken Doğu Cephesi'nde 15. Kolordu ile verilen direniş ayrı bir cepheye ait olduğundan doğru yanıt C şıkkıdır.",
        ),
    ],
    "licensed-39db1b8d98a04dff0d10": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Anadolu ve Rumeli Müdâfaa-i Hukuk Grubu tam olarak neydi, neden sonradan adı değişti?",
            "Anadolu ve Rumeli Müdâfaa-i Hukuk Grubu, Birinci TBMM içinde Mustafa Kemal'in öncülüğünde örgütlenen ana meclis grubuydu. İkinci Meclis seçimleri öncesinde dokuz ilkeli bir program açıklandı ve 9 Eylül 1923'te bu grup yeni Türk devletinin ilk siyasi partisine dönüştürüldü; dokuz ilkeli programla kurulan o ilk parti seçenekler arasında hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Birinci Meclisteki gruplardan biri olduğu için Tesanüt Grubu'na dönüştü diye D'yi seçtim."},
                {"role": "assistant", "content": "Tesanüt Grubu, Halk Zümresi ve Islahat Grubu Birinci TBMM döneminde var olan gruplardı; fakat İkinci Meclis seçimleri sonrasında mevcut Müdâfaa-i Hukuk Grubu bir başka meclis grubuna mı yoksa Türkiye Cumhuriyeti'nin ilk siyasi partisine mi dönüştürüldü?"},
            ],
            "İlk siyasi partiye dönüştüyse diğer meclis gruplarından tamamen farklı bir kurum oluyor.",
            "Meclis içi bir gruptan kalıcı bir siyasi partiye geçildiğini fark etmen seçenekleri hemen daraltıyor; Birinci TBMM'deki grupların aksine 9 Eylül 1923'te kurulan ve Cumhuriyet'in ilanından önce dokuz ilkeli programla örgütlenen bu ilk fırka hangisi oluyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "İkinci Grup Birinci Mecliste Mustafa Kemal'e karşı olan muhalefetti, o yüzden A kesin değil."},
                {"role": "assistant", "content": "Birinci Grup ile İkinci Grup arasındaki muhalefet ayrımını yerinde kurmuşsun. Mustafa Kemal'in dokuz umde dediği programla İkinci Meclis döneminde Anadolu ve Rumeli Müdâfaa-i Hukuk Grubunu dönüştürdüğü o yeni siyasi teşkilat kalanlardan hangisidir?"},
            ],
            "Dokuz ilke deyince Halk Fırkası programını hatırladım, Cumhuriyetten önce sadece o adla kurulmuştu.",
            "Dokuz umdeli programla birlikte o ilk partinin adını da hatırlamış oldun; ilk kurulduğunda henüz başına Cumhuriyet unvanının eklenmediğini bilmen tereddüdü bitiriyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B şıkkı ile C şıkkı arasında kaldım, ikisinin adında da Halk kelimesi geçiyor."},
                {"role": "assistant", "content": "İsim benzerliği yanıltıcı olabiliyor; ancak Halk Zümresi Birinci TBMM içinde sol-sosyalist eğilimli ayrı bir gruptu, oysa sorudaki kurum 9 Eylül 1923'te İkinci Meclis çatısı altında kurulan iktidar partisidir. İkisinden hangisi bir grup değil fırka adını taşır?"},
            ],
            "Fırka sözcüğü parti anlamına geliyor, dokuz ilkeli olan da sonradan CHP adını alanmış.",
            "Halk Zümresi Birinci TBMM içinde ayrı bir düşünce grubuyken, İkinci Meclis sürecinde dokuz ilkeli programla kurulan yeni siyasi teşkilat hem 'fırka' adını taşır hem de sonraki CHP'nin temelidir; bu partiyi hangi seçenek karşılıyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Seçimler sonrası yenilik yapılacağı için adına Islahat Grubu denmiştir diye E'yi işaretledim."},
                {"role": "assistant", "content": "Kelime anlamıyla yenilikten yola çıkmışsın ama Islahat Grubu Birinci TBMM'deki eski bir gruptu. İkinci Meclis seçimleri öncesi hazırlanan dokuz ilkenin ardından Mustafa Kemal'in kurduğu yeni siyasi parti hangisiydi?"},
            ],
            "Yani isimdeki 'ıslahat' kelimesinden tahmin yürütmek yanlışmış, ilk parti adını aramam gerekiyormuş.",
            "Kavramı kelime tahminine değil tarihî partileşme sürecine bağladığında tablo netleşiyor. Cumhuriyet ilan edilmeden önce kurulan ve Birinci Meclis grubu olmayan o ilk fırka seçeneklerden hangisidir?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B imiş, Halk Fırkası 9 Eylül 1923'te kurulmuştu değil mi?"},
                {"role": "assistant", "content": "İkinci Meclis seçimleri öncesinde dokuz ilkeli bir program açıklayan Mustafa Kemal, seçimlerin ardından Ankara'da toplanan mebuslara Anadolu ve Rumeli Müdâfaa-i Hukuk Grubunun Halk Fırkasına dönüştürüleceğini bildirdi. 9 Eylül 1923'te kurulan bu ilk siyasi parti, Cumhuriyet'in ilanından sonra Cumhuriyet Halk Fırkası adını aldı."},
            ],
            "İkinci Grup, Halk Zümresi, Tesanüt ve Islahat hep Birinci Meclis döneminin gruplarıymış.",
            "İkinci Grup, Halk Zümresi, Tesanüt ve Islahat Birinci TBMM içi gruplar olduğundan, İkinci Meclis seçimleri sonrası Anadolu ve Rumeli Müdâfaa-i Hukuk Grubunun dönüştüğü ilk siyasi parti B şıkkındaki Halk Fırkasıdır.",
        ),
    ],
    "licensed-a174d14302622dc4a1e8": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "1820'li yıllarda Mora'da başlayan Yunan İsyanı sırasında Osmanlı ordusu niçin tek başına bastıramadı?",
            "II. Mahmud döneminde Yeniçeri Ocağı artık etkinliğini yitirmiş ve henüz düzenli yeni ordu güçlenmemişti; bu yüzden Osmanlı kuvvetleri Mora'daki isyanı kendi imkânlarıyla bastıramadı. Padişahın Girit ve Mora valiliklerini vadetmek pahasına donanma ve asker istediği güçlü Osmanlı valisini seçeneklerde ara.",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "II. Mahmud döneminde dış destek arandığı için Hünkâr İskelesi ile Rusya'dan yardım alındı diye B'yi işaretledim."},
                {"role": "assistant", "content": "Hünkâr İskelesi Antlaşması 1833'te bambaşka bir krizde, yani Mısır Valisi'nin Osmanlı'ya karşı isyan ettiği süreçte imzalanmıştı. Oysa 1820'lerde Mora'daki Yunan İsyanı'nda Osmanlı henüz dış devletten değil, kendi güçlü bir eyalet yöneticisinden yardım istemişti; hangi seçenekten söz ettiğimi çıkarabilir misin?"},
            ],
            "1833 ile 1820'lerin ortasını karıştırmışım; 1820'lerde henüz Mısır valisiyle ortak hareket ediliyormuş.",
            "İki olayı kronolojik sıraya koyduğunda her şey yerine oturuyor: önce 1825'te Mora'ya oğlu İbrahim Paşa ile donanma gönderen o vali yardım etti, sonraki anlaşmazlıkta ise 1833 krizi yaşandı. Bu zaman sırasına göre 1825'te Mora için istenen ilk yardım talebi hangi seçenekte yer alıyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "İngiltere ve Fransa zaten Navarin'de donanmamızı yaktığı için onlardan yardım istemiş olamayız deyip A'yı eledim."},
                {"role": "assistant", "content": "Batılı devletlerin Mora İsyanı'ndaki Yunan yanlısı tutumunu bilerek A'yı elemen gayet tutarlı. Yunan isyancıları 1825-1826'da bastıran, ama karşılığında Girit ve Mora valiliklerini talep eden o güçlü Osmanlı paşası seçeneklerden hangisinde yer alıyor?"},
            ],
            "Oğlu İbrahim Paşa'yı donanmayla gönderen Mısır Valisi vardı, isyanı da o bastırmıştı.",
            "İbrahim Paşa'nın donanma ve orduyla Mora'ya gönderilmesini hatırlaman meselenin merkezini yakaladığını gösteriyor; üstelik aynı destek sonradan valilik talepleri yüzünden Osmanlı'nın başına yeni bir sorun da açacaktır.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "İsyanı bastırmak için hak tanıyan bir ferman mı yayınlandı yoksa Mısır Valisi'nden mi yardım istendi diye C ile D arasında kaldım."},
                {"role": "assistant", "content": "Azınlıklara hak tanıyan Islahat ya da Tanzimat fermanları 1820'lerde değil 1839 ve 1856'da ilan edildi. Mora İsyanı sırasında askerî yetersizlik karşısında II. Mahmud doğrudan donanması olan güçlü bir validen destek istemişti; iki şıktan hangisi 1825'teki fiili askerî yardımı anlatır?"},
            ],
            "Fermanlar daha geç tarihliymiş, 1825'teki askeri çözüm doğrudan Mısır'dan gelen donanmaymış.",
            "Fermanların daha geç dönemlere ait olduğunu görmek kronoloji karmaşasını ortadan kaldırıyor. Osmanlı yönetiminin Mora'daki ayaklanmayı bastırmak için donanma desteğine başvurduğu o taşra yöneticisi iki seçenekten hangisidir?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Mora'da halk ayaklandığı için oradaki yerel Türklerden milis gücü kuruldu diye E'yi seçtim."},
                {"role": "assistant", "content": "Yerel milis düşüncesi akla yatkın görünse de Mora'daki isyan çok yaygınlaştığı ve Osmanlı ordusu yetersiz kaldığı için içeriden milis toplamayla çözülemedi. Sultan II. Mahmud güçlü donanması bulunan ve karşılığında Girit ile Mora valiliklerini isteyen hangi taşra yöneticisine başvurmuştu?"},
            ],
            "Donanma gerektiğine göre deniz gücü olan Mısır valisine başvurmuş olmalı.",
            "Mora bir yarımada olduğu için deniz gücü olmadan isyanı bastırmak mümkün değildi. II. Mahmud'un hem ordu hem donanma desteği için başvurduğu bu valiyi hatırlamak, aranan çareyi netleştiriyor.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm C çıktı. Mehmet Ali Paşa ne karşılığında yardım göndermişti?"},
                {"role": "assistant", "content": "Osmanlı ordusu Mora'daki Yunan İsyanı'nı bastıramayınca II. Mahmud Mısır Valisi Kavalalı Mehmed Ali Paşa'dan yardım istedi. Mehmed Ali Paşa da Girit ve Mora valiliklerinin kendisine verilmesi şartıyla oğlu İbrahim Paşa komutasındaki Mısır donanmasını Şubat 1825'te Mora'ya gönderdi ve 1826'da isyan bastırıldı."},
            ],
            "Daha sonra bu vaatlerin yerine getirilmemesi de Mısır Sorunu'nu başlatmıştı değil mi?",
            "Osmanlı ordusu Mora'daki Yunan İsyanı'nı bastırmakta yetersiz kalınca II. Mahmud 1825'te güçlü donanması bulunan Mısır Valisi Kavalalı Mehmet Ali Paşa'dan yardım talep ettiği için doğru yanıt C şıkkıdır.",
        ),
    ],
    "licensed-d7a36140c17afe542c5a": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "16. Kolordu Komutanı olarak Mustafa Kemal'in I. Dünya Savaşı'nda gönderildiği bölge hangi cephe sınırındaydı?",
            "Çanakkale Savaşı'nın ardından miralay rütbesiyle 16. Kolordu Komutanlığına atanan Mustafa Kemal, 1916 yılında Rus işgaline uğrayan Muş ve Bitlis'i geri almak üzere görevlendirildi. I. Dünya Savaşı'nda Ruslarla savaştığımız bu ana cephenin resmî adı seçenekler arasında hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Muş ve Bitlis doğuda olduğu için bu mücadeleyi Doğu Cephesi sanıp D şıkkını seçtim."},
                {"role": "assistant", "content": "Coğrafi yön bakımından doğuda görünse de I. Dünya Savaşı'nda Rus Çarlığı'na karşı savaşılan cephenin adı 'Doğu' değil bambaşka bir bölge adıdır; 'Doğu Cephesi' ise Kurtuluş Savaşı sırasında Ermenilere karşı Kazım Karabekir komutasında açılmıştır. Bu dönem farkına göre 1916'da Ruslara karşı savaşılan cephenin adı neydi?"},
            ],
            "Kurtuluş Savaşı'ndaki Doğu Cephesi ile I. Dünya Savaşı'ndaki cephenin adını karıştırmışım.",
            "Soru 16. Kolordu Komutanı sıfatıyla 1916'da Ruslara karşı kazanılan başarıdan söz ettiği için Kurtuluş Savaşı'nı değil I. Dünya Savaşı cephesini bulmalısın.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Sina, Irak ve Güney zaten Muş ile Bitlis'ten uzak olduğu için B, C ve E'yi eledim."},
                {"role": "assistant", "content": "Coğrafi konum üzerinden uzak cepheleri başarıyla elemişsin. Kalan iki seçenekten biri I. Dünya Savaşı'nda 1916'da Mustafa Kemal'in görev yaptığı cephe, diğeri ise Millî Mücadele dönemindeki cephedir; telgraftaki 16. Kolordu vurgusuna göre hangisi doğru döneme ait?"},
            ],
            "16. Kolordu 1916'da I. Dünya Savaşı içindeydi, yani Ermenistan cephesi olan Doğu olamaz.",
            "Kolordu numarasıyla 1916 yılını I. Dünya Savaşı bağlamına yerleştirince Millî Mücadele dönemindeki cepheyle karışıklık ortadan kalkıyor. Muş ve Bitlis'in Ruslardan geri alındığı o cephe hangisiydi?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Kafkas ile Doğu arasında kaldım, sonuçta Muş ve Bitlis aynı bölgede."},
                {"role": "assistant", "content": "İki adın aynı coğrafyaya denk gelmesi çok sık karıştırılan bir nokta. Ancak I. Dünya Savaşı'nda Ruslarla savaştığımız cephe 1914-1918 arasında Kafkas adıyla anılırken, Doğu Cephesi 1920'de TBMM döneminde Ermenilere karşı açıldı. Mustafa Kemal bu telgrafı hangi savaşta 16. Kolordu komutanıyken çekti?"},
            ],
            "Çanakkale'den sonra 1916'da gittiğine göre I. Dünya Savaşı sırasındaki Rus cephesiymiş.",
            "Çanakkale sonrasındaki 1916 görevini ayırman isim benzerliğinden doğan tuzağı boşa çıkarıyor. I. Dünya Savaşı'nda Rus ordularına karşı mücadele verilen bu cephe hangisiydi?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Karargâh Silvan'da kurulup aşağıya baktığı için Irak Cephesi'nin kuzey koludur diye C'yi işaretledim."},
                {"role": "assistant", "content": "Silvan'ın güneye yakın konumundan çıkarım yapmışsın ama Irak Cephesi Kut'ül-Amâre ve Bağdat hattında İngilizlere karşı savaşılan cephedir. Oysa 5 ve 8. tümenlerle Muş ve Bitlis'i geri alma harekâtı doğrudan Rus ilerleyişini durdurmak için hangi cephede yürütülmüştü?"},
            ],
            "Ruslara karşı yürütüldüyse İngiliz cephesi olan Irak değil, Rus cephesiymiş.",
            "Irak Cephesi'nde İngilizlerle savaşılırken Muş ve Bitlis'i geri alma harekâtı 1916'da Ruslara karşı yürütüldüğü için bu mücadele I. Dünya Savaşı'nın hangi cephesine aittir?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A çıktı, yani Kafkas Cephesi'ymiş. Mustafa Kemal buraya Çanakkale'den hemen sonra mı geçmişti?"},
                {"role": "assistant", "content": "Çanakkale'deki komutanlığının ardından miralay rütbesiyle 16. Kolordu Komutanı olarak Silvan'da konuşlanan Mustafa Kemal, Mart 1916'dan sonra yürüttüğü harekâtla Rus işgalindeki Muş ve Bitlis'i geri aldı. Bu görev I. Dünya Savaşı'ndaki Kafkas Cephesi içinde gerçekleştiği için Kurtuluş Savaşı'ndaki Doğu Cephesi'yle karıştırılmaz."},
            ],
            "Demek ki hem tarih hem muhatap devlet bu iki doğu harekâtını ayırıyor.",
            "Mustafa Kemal 1916'da 16. Kolordu Komutanı olarak Muş ve Bitlis'i I. Dünya Savaşı'nda Ruslara karşı geri aldığı için bu başarı Kurtuluş Savaşı'ndaki Doğu Cephesi'ne değil, A şıkkındaki Kafkas Cephesi'ne aittir.",
        ),
    ],
    "licensed-2809519a845e37226e03": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Devlet sisteminde var olan ikilik ifadesiyle tam olarak ne kastediliyor?",
            "Saltanat 1922'de kaldırılıp 1923'te Cumhuriyet ilan edilmesine rağmen İstanbul'da hâlâ halife unvanıyla devlet başkanı gibi görülen bir makamın ve hanedanın kalması, yönetim yapısında iki başlılık oluşturuyordu. 3 Mart 1924 kanunuyla bu iki başlılığı sona erdiren adımlar öncüllerden hangileri oluyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Osmanlı hanedanı yurt dışına çıkarılınca ikilik biter ama kadınlara seçme hakkı da demokrasiyi tamamladığı için I, II ve III dedim."},
                {"role": "assistant", "content": "Kadınlara seçme ve seçilme hakkının verilmesi demokratikleşme ve halkçılık açısından çok önemlidir; fakat bu adım devletin başında iki ayrı otorite varmış gibi duran çift başlı yapıyı ortadan kaldırmak için mi yapıldı yoksa seçmen kapsamını genişletmek için mi?"},
            ],
            "Seçmen kapsamını genişletmek içinmiş, iki başlılığı kaldıran bir kanun değilmiş yani.",
            "Her önemli inkılap doğrudan devlet sistemindeki iki otorite ikiliğini hedeflemez. Cumhuriyetle birlikte hâlâ siyasi merkez gibi algılanabilen kurum ve aileyi kaldıran öncüllere odaklan.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Halifeliğin kaldırılması kesinlikle ikiliği bitirdi diye II'yi aldım ama III bunun sonucu gibi göründüğü için almadım."},
                {"role": "assistant", "content": "Halifelik makamının kaldırılmasını merkeze alman çok yerinde; fakat halife Abdülmecit Efendi ya da diğer şehzadeler ülkede kalsaydı eski rejim yanlıları için alternatif bir odak olma riski sürmez miydi?"},
            ],
            "O zaman hanedanın yurt dışına çıkarılması da aynı 3 Mart 1924 kanununun parçasıymış.",
            "Devlet sistemindeki ikiliği tamamen bitirmek amacıyla iki karar aynı gün aynı kanunla birlikte uygulanmıştır. Bunu göz önünde tutarak iki öncülü bir arada değerlendir.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Yalnız II ile II ve III arasında kaldım; ikisi de halifelik merkezli geliyor."},
                {"role": "assistant", "content": "Karar vermeni kolaylaştıracak bilgi şu: 3 Mart 1924'te çıkarılan aynı kanunda yalnızca halifelik kaldırılmakla kalmadı, Halife Abdülmecit Efendi ile birlikte bütün Osmanlı hanedanı da devlet düzenindeki ikiliği gidermek adına yurt dışına çıkarıldı. Bu durumda üçüncü öncülü nasıl değerlendirirsin?"},
            ],
            "Aynı kanunla devlet ikiliğini bitirmek için birlikte çıkarılmışlarsa ikisini de almam gerekir.",
            "İki kararın aynı yasanın birbirini tamamlayan parçaları olduğunu görmen meseleyi netleştiriyor. Siyasi katılım hakkıyla ilgili ilk maddeyi dışarıda bıraktığında devlet ikiliğini gideren ikili zaten ortaya çıkıyor.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Halifelik zaten saltanattan ayrıldığı için ikilik doğurmazdı, asıl sorun hanedanın içeride kalmasıydı diye Yalnız III'ü seçtim."},
                {"role": "assistant", "content": "Hanedanın yurt dışında tutulması önemli bir güvenlik tedbiriydi ama içeride halifelik makamı sürdükçe muhalif çevreler halifeyi hâlâ TBMM ve Cumhurbaşkanlığı karşısında ikinci bir baş olarak görmeye devam ediyordu. O makamı resmen kaldırmadan iki başlılık tamamen biter miydi?"},
            ],
            "Makam devam ettikçe başka bir şehzadenin etrafında yine iki başlılık sürerdi hakikaten.",
            "Halifelik makamı hukuken kaldırılmadığı sürece başka bir şehzade üzerinden iki başlılık tartışması sürebilirdi. Bu yüzden 1924'te hem makamın kaldırılması hem de hanedanın yurt dışına çıkarılması birbirini tamamlayan iki adım sayılır.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm D imiş. Demek kadınların siyasal hakları bu başlık altında sayılmıyor."},
                {"role": "assistant", "content": "3 Mart 1924'te kabul edilen kanunla hem halifelik makamı kaldırıldı hem de devlet sistemindeki iki başlılığı bütünüyle sona erdirmek için Halife Abdülmecit Efendi ile Osmanlı hanedanı yurt dışına çıkarıldı. Kadınlara seçme ve seçilme hakkının verilmesi ise 1930-1934 arasında demokratik katılımı genişleten bir düzenlemedir."},
            ],
            "İkisi de 3 Mart 1924'ün aynı amaca hizmet eden maddeleriymiş.",
            "Devlet yönetimindeki iki başlılığı sona erdirmek için 3 Mart 1924'te hem halifelik kaldırılmış hem de Osmanlı hanedanı yurt dışına çıkarılmıştır; kadın hakları seçmen katılımıyla ilgili olduğundan doğru yanıt II ve III (D şıkkı) olur.",
        ),
    ],
    "licensed-7ff4c9b0744ad4435cb0": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Çaldıran Savaşı 1514'te yapıldıktan sonra Osmanlı doğuda hangi bölgeleri kontrol altına aldı?",
            "1514 Çaldıran Savaşı'nın ardından Diyarbekir, Bitlis, Harput, Urfa, Mardin ve Musul dolaylarına kadar Güneydoğu ve Doğu Anadolu toprakları Osmanlı idaresine geçti; ayrıca Şiî propagandasının yayılması ve Safevî tehdidi geçici de olsa durduruldu. Seçenekler içinde bu tarihî sonuca tam uyan, abartılı genelleme içermeyen kazanım hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Yavuz Tebriz'e kadar girdiğine göre Azerbaycan tamamen fethedilmiştir diye A şıkkını işaretledim."},
                {"role": "assistant", "content": "Yavuz Sultan Selim savaş sonrasında Tebriz'e girdi ama kış şartları ve askerî dengeler yüzünden orada kalıcı olarak tutunulmadı, geri dönüldü. Kalıcı Osmanlı idaresi kurulan yerler Tebriz değil hangi Anadolu şehirleriydi?"},
            ],
            "Diyarbekir, Bitlis, Urfa ve Mardin gibi Doğu ve Güneydoğu Anadolu şehirleri kalıcı olmuş o zaman.",
            "Tebriz'e yapılan geçici girişle Anadolu'daki kalıcı egemenliği ayırman çok yerinde. Sınırları Hazar'a veya Irak'a taşıyan abartılı yargılar yerine yalnızca bu kalıcı sonucu anlatan ifadeye odaklanabilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Bağdat'ı Kanuni fethettiği için E olamaz, Hazar Denizi de çok doğuda kaldığı için D olamaz dedim."},
                {"role": "assistant", "content": "Kanuni dönemi Irakeyn Seferi ile Hazar sınırını eleyerek dönemin gerçek coğrafyasını çok iyi belirlemişsin. Kalan seçenekler arasında 'bir daha tehdit oluşturmaması' gibi kesinlik taşıyan ifadeyi düşündüğünde, İran ile Osmanlı savaşlarının Kanuni döneminde de sürüp sürmediğini hatırlıyor musun?"},
            ],
            "Kanuni döneminde de Safevi seferleri ve Amasya Antlaşması yapıldığına göre tehdit tamamen bitmemiş.",
            "Kanuni döneminde de İran seferlerinin sürmesi 'bir daha hiç tehdit kalmadığı' iddiasını zaten çürütüyor. Böylece abartısız, somut Anadolu sonucunu dile getiren tek yargı geriye kalıyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B seçeneği ile C seçeneği arasında kaldım; ikisi de doğu tehlikesinin azalmasını anlatmıyor mu?"},
                {"role": "assistant", "content": "İkisi de aynı cephedeki rahatlamaya işaret ediyor ama aralarında önemli bir kesinlik farkı var: kaynaklar Çaldıran'dan sonra Safevî tehlikesinin 'geçici de olsa' durdurulduğunu söyler, yani Kanuni ve sonraki padişahlar döneminde İran savaşları devam etti. Öte yandan Diyarbekir ve çevresinin alınması hangi kalıcı sonucu getirdi?"},
            ],
            "O zaman 'bir daha tehdit oluşturmaması' ifadesi tarihsel olarak yanlış kalıyor, kalıcı kazanım Anadolu'nun güvenliğiymiş.",
            "Safevi tehdidinin tamamen değil geçici olarak durdurulduğunu, buna karşılık Diyarbekir ve çevresindeki şehirlerin kalıcı biçimde Osmanlı yönetimine geçtiğini düşündüğünde hangi kazanım doğrulanıyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Şah İsmail ağır yenilgi alınca Safevi Devleti bir daha toparlanamamıştır diye C şıkkını seçtim."},
                {"role": "assistant", "content": "Çaldıran büyük bir Osmanlı zaferiydi ama Şah İsmail sonrasında oğlu Şah Tahmasp ve sonraki hükümdarlar döneminde de Safevi-Osmanlı savaşları onlarca yıl sürdü. Bu yüzden kesin bitiş belirten o şıkkı bırakıp Çaldıran sonrası Osmanlı'ya geçen şehirlerin yarattığı somut güvenlik sonucuna bak."},
            ],
            "Amasya ve Ferhat Paşa antlaşmaları da sonradan yapıldığına göre Safevi tehdidi bitmemiş hakikaten.",
            "Sonraki dönem antlaşmalarını hatırlaman Safevilerin 'bir daha tehdit oluşturmaması' yargısını çürütüyor; bu durumda Çaldıran sonrası Doğu Anadolu şehirlerinin alınmasının sağladığı gerçek sonuç hangisi olur?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B imiş. Çaldıran sonrası hangi şehirlerin bağlanmasında İdrîs-i Bitlisî de rol oynamıştı?"},
                {"role": "assistant", "content": "Çaldıran Savaşı'nın ardından Bıyıklı Mehmed Paşa'nın Diyarbekir beylerbeyliğine getirilmesi ve İdrîs-i Bitlisî'nin çabalarıyla Harput, Bitlis, Urfa, Mardin ve Musul dolayları Osmanlı yönetimine geçti. Böylece Anadolu birliği sağlanıp Doğu Anadolu'nun güvenliği güvenceye alındı; Safevi tehdidi ise kalıcı değil geçici olarak durduruldu."},
            ],
            "Azerbaycan kalıcı olmadı, Hazar'a ulaşılmadı, Bağdat da Kanuni'ye kalmış oldu.",
            "1514 Çaldıran Savaşı sonrası Diyarbekir ve çevresindeki şehirlerin Osmanlı yönetimine geçmesiyle Anadolu birliği pekişip Doğu Anadolu'nun güvenliği sağlandığı için doğru yanıt B şıkkıdır; Safevi tehdidi ise kalıcı değil geçici olarak durdurulmuştur.",
        ),
    ],
    "licensed-860427a7fe3cb864487c": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Darülfünun tam olarak ne anlama geliyor, Tanzimat'tan önce böyle bir kurum var mıydı?",
            "Kelime anlamı 'fenler evi' olan Darülfünun, Tanzimat Dönemi devlet adamlarının modern bilimleri yaymak amacıyla kurduğu Osmanlı'nın ilk sivil üniversitesidir ve 1933'te İstanbul Üniversitesi adını almıştır. Seçenekler arasında bu kurumun eğitim basamağını doğrudan ifade eden amaç hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Darülfünun öğretmen yetiştiren kurum olan Darülmuallimin ile aynı şey sandım, o yüzden B dedim."},
                {"role": "assistant", "content": "Osmanlıcadaki 'Darül-' ön eki birçok kurumu birbirine benzetiyor; ama Darülmuallimin öğretmen okuluyken 'fenler evi' anlamına gelen Darülfünun 1933'te İstanbul Üniversitesi'ne dönüşen ilk sivil kurumdur. Üniversite hangi öğretim kademesine karşılık gelir?"},
            ],
            "İstanbul Üniversitesi'ne dönüştüyse kesinlikle yüksek öğretim kurumudur, öğretmen okulu değilmiş.",
            "1933'teki dönüşümü düşününce öğretmen yetiştiren Darülmuallimin ile arasındaki fark netleşiyor. Osmanlı'nın ilk sivil üniversitesi olarak kurulan bu kurum hangi eğitim kademesine hizmet etmek için açılmıştır?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Tanzimat'tan önceki Batılı okullar genelde askerî olduğu ve bunun ilk sivil kurum olduğu için C şıkkını eledim."},
                {"role": "assistant", "content": "Önceki Batı tarzı okulların askerî niteliğiyle Tanzimat dönemindeki sivil açılımı çok iyi ayırmışsın. Bilimsel çalışmaları ve modern bilimleri üst düzeyde okutmak için kurulan, daha sonra İstanbul Üniversitesi adını alan bu kurum seçeneklerdeki hangi amaç için açıldı?"},
            ],
            "İlk sivil üniversiteyse ilkokul, meslek ya da yaşlı bakımından ziyade yüksek öğretime girer.",
            "Kurumun ilk sivil üniversite niteliğini yakaladığında ilkokul, askerî eğitim ve meslek okulu zaten dışarıda kalıyor. Doğrudan bu yüksek düzeydeki öğrenimi tanımlayan ifade hangisi?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneği ile D seçeneği arasında kaldım; fenler evi deyince mesleki teknik okul da olabilir mi?"},
                {"role": "assistant", "content": "Tanzimat Dönemi'nde meslek okulları ayrı olarak açılmıştı; 'fenler evi' anlamındaki Darülfünun ise 1933 Üniversite Reformu ile İstanbul Üniversitesi'ne dönüşen ilk sivil üniversiteydi. Meslek okulu mu yoksa üniversite basamağı mı doğrudan yüksek öğrenim kategorisine girer?"},
            ],
            "İstanbul Üniversitesi'ne dönüştüğüne göre kesinlikle üniversite düzeyindeki yüksek öğretim kurumuymuş.",
            "Tarihî devamlılığı İstanbul Üniversitesi'yle kurunca teknik okul ihtimali kendiliğinden düşüyor; burada amaçlanan şey doğrudan en üst düzeydeki sivil öğrenimi vermektir.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Darülaceze yaşlılara baktığı için Darülfünun da benzer sosyal yardım kurumu sandım ve E dedim."},
                {"role": "assistant", "content": "Sözcük başındaki 'Darül-' ifadesinden hareket etmişsin; oysa 'acizler evi' anlamındaki Darülaceze sosyal yardım kurumuyken 'fünun' kelimesi bilimler-fenler anlamına gelir. 1846'dan başlayarak bilimleri öğretmek ve sivil bir üniversite oluşturmak için kurulan bu kurumun hedeflediği eğitim düzeyi hangisidir?"},
            ],
            "'Fünun' bilimler demekse bu tamamen akademik ve üniversite düzeyinde bir eğitimmiş.",
            "Kelime kökündeki bilim anlamını fark edince sosyal yardım kurumu olan Darülaceze'den ayrımı belirginleşiyor. Tanzimat Dönemi'nde açılan bu ilk sivil üniversite girişiminin amacını artık akademik düzey üzerinden değerlendirebilirsin.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A çıktı. Darülfünun hep aynı binada kesintisiz devam edememiş miydi?"},
                {"role": "assistant", "content": "Tanzimat Dönemi'nde modern bilimleri öğretmek için kurulan ilk sivil üniversite olan Darülfünun, yangın ve ekonomik nedenlerle birkaç kez ara verip yer değiştirdikten sonra 1900'de düzenli öğretime geçti ve 1933'te İstanbul Üniversitesi adını aldı. Bu niteliğiyle doğrudan yüksek öğretim sağlamak amacıyla açılmıştır."},
            ],
            "Darülmuallimin öğretmen, Darülaceze sosyal yardım; burası doğrudan yüksek öğretimmiş.",
            "Tanzimat Dönemi'nde modern bilimleri öğretmek amacıyla kurulan ve 1933'te İstanbul Üniversitesi adını alan Darülfünun, Osmanlı'nın ilk sivil üniversitesi olarak doğrudan yüksek öğretim sağlamak için açıldığından doğru yanıt A şıkkıdır.",
        ),
    ],
    "licensed-dfc619134af984cd5c06": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "1936'da Montrö Boğazlar Sözleşmesi toplanırken dünyada hangi uluslararası gerginlikler vardı?",
            "1936 öncesinde Almanya'nın Versay Antlaşması'nı çiğneyerek Ren bölgesine asker sokması, İtalya'nın 1935'te Habeşistan'a saldırması ve Japonya'nın Mançurya'yı işgali dünyada yeni bir savaş tehlikesi yaratmıştı; SSCB de Karadeniz güvenliğinden endişeliydi. Seçenekler arasında 1936'dan çok sonra, II. Dünya Savaşı içinde gerçekleşen olay hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "SSCB Montrö'ye imza atmadığı için onların güvenlik endişesi etkili değildir deyip D şıkkını seçtim."},
                {"role": "assistant", "content": "Aslında Sovyetler Birliği hem Türkiye'nin Boğazlar başvurusunu olumlu karşıladı hem de 20 Temmuz 1936'da Montrö Boğazlar Sözleşmesi'ni imzalayan devletler arasında yer aldı; hatta Boğazların statüsünde Karadeniz'e kıyıdaş devlet güvenliği temel gündemiydi. Tersine, sözleşmeden yıllar sonra 1941'de yaşanan gelişme hangisidir?"},
            ],
            "SSCB imzacılar arasındaymış demek ki; konferansa başta katılmayıp sonra imzalayan İtalya'ymış.",
            "Başlangıçta konferansa katılmayan İtalya ile sözleşmeyi imzalayan Sovyetler'i ayırdın; 20 Temmuz 1936'dan beş yıl sonra II. Dünya Savaşı sırasında yaşandığı için Montrö'ye zemin hazırlayamayan olay hangisi?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Almanya'nın silahlanması ve İtalya'nın Akdeniz'de yayılması 1936 öncesinde savaş tehlikesini büyüttüğü için B, C ve E kesin etkilidir."},
                {"role": "assistant", "content": "Avrupa ve Akdeniz'deki gerilim zincirini kronolojiye tam uygun biçimde sıralamışsın. Kalan iki seçenek arasında Sovyetler'in Karadeniz kıyısı nedeniyle sözleşmeye katıldığı biliniyor; öbür olay ise hangi yılda yaşandı?"},
            ],
            "Pearl Harbor saldırısı II. Dünya Savaşı başlarken değil, 1941 sonunda ABD'nin savaşa girişiyle olmuştu.",
            "1936 ile 1941 arasındaki bu beş yıllık fark her şeyi açıklıyor; Montrö imzalandıktan yıllar sonra yaşanan bir saldırının o sözleşmeye zemin hazırlaması kronolojik olarak mümkün değil.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Japonya'nın saldırganlığı o dönemde de var diye A seçeneği ile B arasında kararsız kaldım."},
                {"role": "assistant", "content": "Japonya 1936 öncesinde gerçekten Mançurya'yı işgal ederek Milletler Cemiyeti ilkelerini bozmuştu; ancak ABD'ye ait Pearl Harbor deniz ve hava üssüne yapılan saldırı hangi tarihte gerçekleşti?"},
            ],
            "Pearl Harbor Aralık 1941'deydi; yani Montrö'den beş yıl sonraymış, Mançurya işgaliyle karıştırmışım.",
            "Mançurya işgali ile 1941'deki Pearl Harbor baskınını zaman sırasına koyunca karışıklık dağılıyor. 1936 tarihli Montrö Boğazlar Sözleşmesi'nden yıllar sonra yaşanan bu gelişmenin sözleşmeye zemin hazırlaması beklenemez.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Montrö barış zamanı yapıldığı için Avrupa'da yeni savaş tehlikesi daha yoktu diye E'yi işaretledim."},
                {"role": "assistant", "content": "Lozan sonrası nispi yumuşama 1930'ların ortasında bozulmuştu; tam da Almanya'nın Ren bölgesine girmesi ve İtalya'nın Habeşistan saldırısı dünyayı yeni bir savaşın eşiğine getirdiği için Türkiye Boğazların silahsızlandırılmasının tehlikeli olacağını gördü. O eşikte henüz yaşanmamış, çok sonraki bir II. Dünya Savaşı olayını seçeneklerde ara."},
            ],
            "Türkiye zaten yaklaşan savaş tehlikesini gördüğü için Boğazları yeniden görüşmeye açmış.",
            "Savaş tehlikesinin bizzat Montrö'nün temel gerekçesi olduğunu gördün; Almanya ve İtalya'nın 1936 öncesi adımları o atmosfere girerken henüz yaşanmamış olan 1941 tarihli gelişme hangisidir?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A imiş, Pearl Harbor 7 Aralık 1941'deymiş. Montrö ise 20 Temmuz 1936'da imzalanmış."},
                {"role": "assistant", "content": "Montrö Boğazlar Sözleşmesi; Almanya'nın Versay'ı ihlal ederek Ren bölgesine girmesi, İtalya'nın Habeşistan saldırısı ve Akdeniz'deki yayılmacı politikalarıyla büyüyen yeni savaş tehlikesi ile Karadeniz güvenliğini önemseyen Sovyetler'in desteği sayesinde 20 Temmuz 1936'da imzalandı. Japonya'nın Pearl Harbor saldırısı ise 7 Aralık 1941'de gerçekleştiği için 1936 sürecini etkileyemezdi."},
            ],
            "Diğer dört maddenin tamamı 1936 atmosferini oluşturuyormuş.",
            "Avrupa ve Akdeniz'deki savaş tehlikesi ile Sovyetlerin güvenlik endişesi 20 Temmuz 1936 Montrö Boğazlar Sözleşmesi'ne zemin hazırlarken, Japonya'nın Pearl Harbor saldırısı 7 Aralık 1941'de gerçekleştiği için doğru yanıt A şıkkıdır.",
        ),
    ],
}
