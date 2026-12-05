"""Hand-crafted 6-turn calibration scenarios for Batch 5 (questions B5.1..B5.12)."""
from __future__ import annotations

from typing import Any

from . import sc

BATCH_05: dict[str, list[dict[str, Any]]] = {
    "ai-reviewed-a96af47a4e9805c0856d": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Site ve ziggurat kavramlarını hangi Mezopotamya uygarlığına bağlayacağım karıştı, hepsi aynı bölgede değil mi?",
            "Güney Mezopotamya'da kurulan uygarlıklar arasında MÖ 3200 dolaylarında çivi yazısını icat eden, 'site' denen bağımsız şehir devletleri hâlinde örgütlenen ve Urkagina kanunlarıyla ilk yazılı hukuku oluşturan öncü bir toplum vardır. Ay yılı takvimi ve ziggurat tapınaklarıyla da bilinen bu uygarlık hangisiydi?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "İlk büyük yazılı kanunları Hammurabi yaptığı için bu özelliklerin hepsi Babillere aittir diye C şıkkını seçtim."},
                {"role": "assistant", "content": "Babillerin ziggurat geleneğini sürdürdüğü ve Hammurabi Kanunlarını yaptığı doğrudur; fakat yazıyı icat eden ve şehir devletlerinden oluşan Lagaş'ın kralı Urkagina ile tarihteki ilk yazılı kanunları çıkaran uygarlık Hammurabi'den çok daha erken dönemde yaşadı. O ilk kurucu Mezopotamya uygarlığı hangisiydi?"},
            ],
            "Urkagina Kanunları ve yazının icadı Hammurabi'den yüzyıllar önceyse Babillerden önceki ilk uygarlıkmış.",
            "Hammurabi Kanunları ile Lagaş Kralı Urkagina'nın çıkardığı ilk yazılı hukuk metinlerini ve yazının icadını ayırman yerinde. Babillerden daha erken dönemde Güney Mezopotamya'da site adı verilen şehir devletlerini kuran bu uygarlık hangisidir?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Hititler Anadolu'daydı, Elamlar da İran tarafında kaldığı için D ve E'yi eledim; Akadlar ilk imparatorluktu sanki."},
                {"role": "assistant", "content": "Anadolu ve İran merkezli uygarlıkları, ayrıca imparatorluk aşamasına geçen Akadları doğru biçimde ayırmışsın. Geriye yazıyı ilk bulan, Urkagina kanunlarını çıkaran ve site şehir devletleri hâlinde yaşayan kurucu toplumla Babiller kaldı; listedeki bütün ilkler hangisine aittir?"},
            ],
            "Yazıyı icat eden ve site şehir devletleri kuran en eski toplumsa Babil olamaz.",
            "Yazının icadını ve 'site' adı verilen şehir devletlerini bir araya getirince, Babillerden çok daha erken dönemde Güney Mezopotamya'da yaşamış ilk kurucu uygarlığa ulaşıyorsun. Urkagina kanunları da bu eski katmana ait.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneği ile B seçeneği arasında kaldım; ikisi de Güney Mezopotamya'nın en eski toplumları değil mi?"},
                {"role": "assistant", "content": "Coğrafya bakımından aynı bölgedeler ancak aralarında önemli bir siyasal fark var: Akadlar Kral Sargon ile tarihî ilk merkezi imparatorluğu ve düzenli orduyu kurdu. Buna karşılık her kenti birer krallık gibi yöneten 'site' şehir devletlerini kuran, ay takvimini yapan ve çivi yazısını bulan uygarlık hangisidir?"},
            ],
            "Akadlar şehir devleti değil ilk merkezi imparatorluktu, site şehir devletleri önceki uygarlığa aitmiş.",
            "Akadların merkezi krallık ve imparatorluk yapısıyla erken şehir devletleri dönemini ayırman çok yerinde. Güney Mezopotamya'da site adı verilen kent devletleri hâlinde yaşayıp yazıyı ve ay yılı takvimini geliştiren uygarlık bu ayrıma göre hangisi oluyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Hititlerde pankuş ve güneş yılı takvimiyle hukuk gelişmiş olduğu için belki bu listede de Hititler anlatılıyordur dedim ve D'yi seçtim."},
                {"role": "assistant", "content": "Hititlerin hukukta ve güneş yılı takviminde ileri olduğu doğrudur; ancak sorudaki maddelere tek tek bakalım: ay yılı esaslı takvim, ziggurat tapınağı, site şehir devletleri ve yazının bizzat icadı Anadolu'daki Hititlere değil, MÖ 3200 dolaylarında Güney Mezopotamya'da ortaya çıkan ilk uygarlığa aittir. Hangisidir?"},
            ],
            "Hititler hem Anadolu'daydı hem güneş takvimi kullanırdı; ay yılı ve ziggurat Mezopotamya özelliğiymiş.",
            "Güneş yılı takvimini kullanan Anadolu uygarlığının ay yılı takvimi ve zigguratlarla örtüşmediğini görmen doğru. Mezopotamya'da site şehir devletlerini kuran, yazıyı icat eden ve ilk yazılı kanunları oluşturan toplum sence hangisidir?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A çıktı, Sümerler. Urkagina Kanunları Lagaş şehir devletinde çıkarılmıştı değil mi?"},
                {"role": "assistant", "content": "MÖ 3200 dolaylarında çivi yazısını icat eden Sümerler, Güney Mezopotamya'da site adı verilen şehir devletleri kurdu, zigguratlar inşa etti, ay yılı takvimini geliştirdi ve Lagaş Kralı Urkagina ile tarihin ilk yazılı kanunlarını oluşturdu. Akadlar imparatorluk, Babiller sonraki devlet, Hititler Anadolu, Elamlar ise İran uygarlığı olduğundan doğru cevap A şıkkıdır."},
            ],
            "Tüm beş maddenin tek bir kurucu Mezopotamya toplumunda toplanması işi netleştirdi.",
            "Doğru yanıt A şıkkındaki Sümerlerdir. MÖ 3200 dolaylarında çivi yazısını icat eden Sümerler, Güney Mezopotamya'da site adı verilen şehir devletleri kurmuş, zigguratlar inşa etmiş, ay yılı esaslı takvimi geliştirmiş ve Lagaş Kralı Urkagina ile tarihin ilk yazılı kanunlarını oluşturmuştur.",
        ),
    ],
    "ai-reviewed-d3849c6f7faa52763e1c": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Dört Halife Dönemi'ne neden 'Cumhuriyet Dönemi' deniyor, o zaman cumhuriyet kavramı var mıydı?",
            "Elbette modern anlamda bir cumhuriyet rejimi yoktu ama yöneticinin babadan oğula saltanatla değil, Medine halkının seçimi, istişare ve şûra ile belirlenip ümmetin biatına dayanması sebebiyle tarihçiler bu dönemi cumhuriyetçi bir gelenekle benzeştirir. Yöneticinin başa geliş usulünü hangi seçenek doğrudan ifade ediyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Hakem olayı Sıffin Savaşı'ndan sonra siyasi bir çözüm arayışıydı diye D şıkkını işaretledim."},
                {"role": "assistant", "content": "Hakem Olayı Hz. Ali döneminde yaşanan özel bir kriz çözümüdür ve aksine iç bölünmelerin ardından hanedanlık sistemine giden yolu açan olaylardan biridir. Oysa bir dönemin 'Cumhuriyet Dönemi'ne benzetilmesi kriz hakemliğiyle değil, dört halifenin hiç birinin yerine kendi oğlunu bırakmayıp göreve hangi usulle gelmesiyle açıklanır?"},
            ],
            "Saltanat olmaması ve halifelerin danışma ile seçilmesi cumhuriyete benzetilmesinin asıl nedeniymiş.",
            "Hakem Olayı gibi tekil bir kriz çözümüyle genel yönetim biçimini ayırınca asıl sebep ortaya çıkıyor. Dört Halife devrinde iktidarın babadan oğula geçmeyip seçim ve şûra ile belirlenmesi bu benzetmenin temelini oluşturur.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Din serbestliği (C) ve sınırların genişlemesi (E) sonraki imparatorluklarda da olduğu için cumhuriyete özgü değildir deyip onları eledim."},
                {"role": "assistant", "content": "Sonraki saltanat devletlerinde de görülen özellikleri ayıklaman çok mantıklı. Kalan şıklar arasında Emevilerle başlayan babadan oğula saltanatın aksine, Dört Halife devrinde halifelerden hiçbirinin kendi ailesinden birini varis bırakmayıp halkın seçimi ve şûra ile göreve gelmesini anlatan madde hangisidir?"},
            ],
            "İktidarın kaynağının seçim ve biat olması onu sonraki hanedanlardan ayıran tek nokta oluyor.",
            "Sonraki hanedan yönetimleriyle aradaki temel farkı kendi cümlenle netleştirdin. Devlet başkanının şûra ve biat iradesiyle belirlenmesini doğrudan yansıtan ifadeyi şıklarda görebilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneğindeki din ve devlet başkanlığını birlikte yürütme ile B seçeneği arasında kaldım."},
                {"role": "assistant", "content": "Din işleriyle devlet başkanlığının tek elde toplanması Emeviler ve Abbasiler gibi saltanat dönemlerinde de devam eden bir uygulamadır; üstelik kuvvetler/yetkiler birliği cumhuriyet benzetmesinin gerekçesi sayılmaz. Cumhuriyet benzetmesini doğuran asıl fark, Emevilerle bozulacak olan hangi iktidar devri yöntemidir?"},
            ],
            "Saltanat döneminde de halifelik ve devlet başkanlığı birleşikti; fark sadece halifenin seçimle belirlenmesindemiş.",
            "Din ve devlet başkanlığının birleşik olması sonraki hanedanlarda da sürdüğü için belirleyici ölçüt bu değil. Asıl fark, Emevilerle birlikte saltanat başlamadan önce halifenin halkın seçimi ve biatıyla göreve gelmesiydi.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Gayrimüslimlere hoşgörü gösterilmesi demokratik bir cumhuriyet özelliği olduğu için C şıkkını seçtim."},
                {"role": "assistant", "content": "Hoşgörü önemli bir yönetim erdemidir ama Osmanlı, Emevi ve Abbasi gibi monarşilerde de zımmi hukuku gereği inanç özgürlüğü uygulanıyordu; dolayısıyla bu özellik bir yönetimi 'cumhuriyet' olarak nitelemek için ayırıcı değildir. Cumhuriyet sözcüğünün doğrudan yönetici seçimiyle kurduğu bağ hangi şıkta veriliyor?"},
            ],
            "Yani sadece hoşgörü değil, devlet başkanının saltanat yerine seçim ve şûra yoluyla belirlenmesi esas kriter.",
            "Diğer yönetimlerde de görülebilen bir uygulamayı bırakıp yöneticinin göreve geliş biçimine odaklandın. Cumhuriyet benzetmesini doğrulayan bu belirlenme yöntemini anlatan yargı hangisi oluyor?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B imiş. Halifeler tam olarak aynı yöntemle mi yoksa seçim, bırakma ve şûra gibi yollarla mı seçilmişti?"},
                {"role": "assistant", "content": "Hz. Ebu Bekir ile Hz. Ali Medine halkının seçimiyle, Hz. Ömer istişare sonrası bırakma suretiyle, Hz. Osman ise şûra yoluyla halife oldu ve ardından tüm vilayetlerin biati alındı; hiçbiri kendi ailesinden birini halife bırakmayıp iktidar kaynağının ümmet olduğunu kabul etti. Bu saltanat dışı belirlenme usulü nedeniyle dönem Cumhuriyet Dönemi olarak nitelendirilir; doğru cevap B şıkkıdır."},
            ],
            "Emevilerde Muaviye'nin Yezid'i veliaht yapmasıyla bu gelenek sona ermişti böylece.",
            "Doğru yanıt B şıkkındaki halifelerin seçim yoluyla belirlenmesidir. Dört Halife Dönemi'nde hiçbir halife kendi ailesinden birini varis bırakmamış, iktidarın kaynağının ümmet olduğu kabul edilerek halifeler Medine halkının seçimi, istişare ve şûra ile belirlenip biatla göreve gelmiştir.",
        ),
    ],
    "ai-reviewed-e2dcbd39169d0d24e19c": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Büyük Selçuklu'da verasetin 'kesin kurallarla belirlenmesi' derken kastedilen tam olarak ne?",
            "Kesin veraset kuralı, örneğin mutlaka en büyük oğlun ya da yaşça en büyük şehzadenin tahta çıkacağının önceden sabit bir yasaya bağlanmasıdır. Ülke hanedanın ortak malı sayıldığı ve bütün erkek üyelere eşit hak tanındığı sistemde tahta geçiş açık bırakıldığına göre hangi öncüller parça ile örtüşüyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Ülke hükümdar ailesinin ortak malı kabul edildiğine göre bu da veraset kuralıdır deyip III'ü de doğru saydım."},
                {"role": "assistant", "content": "Bu güzel bir tuzak: 'ülkenin hanedanın ortak malı olması' bir gelenektir ama hanedan içindeki hangi şehzadenin tahta geçeceğini belirleyen kesin bir kural mıdır, yoksa tam tersine bütün erkek üyelere eşit hak tanıyıp taht kavgalarını açık bırakan belirsiz bir sistem midir?"},
            ],
            "Bütün erkek üyelere eşit hak veriyorsa kimin geçeceği kesin kurallara bağlanmamış demektir; aksine taht kavgası çıkarıyordu.",
            "Ortak mal anlayışının kesin bir veraset sırası getirmediğini, aksine taht rekabetine yol açtığını fark etmen önemli. Bu durumda sultanın töre ve yasayla sınırlandırılması ile Hun ve Kök Türk geleneğinin sürdürülmesini birlikte içeren öncül grubu hangisi olur?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Hun ve Kök Türklerde olduğu gibi ifadesinden II'yi, kesin kural olmadığından da III'ün yanlışlığını çıkardım; ama I'de tereddüt ettim, çünkü 'mutlak hâkim' diyor."},
                {"role": "assistant", "content": "Soru cümlesinin başındaki şartı tekrar okuyalım: 'Töre ve yasaya aykırı olmamak şartıyla mutlak hâkim olan sultan, hiçbir zaman kutsal ve sorumsuz değildir.' Burada 'töre ve yasaya aykırı olmamak şartı' ve 'sorumsuz olmaması' sultanın yetkisini sınırsız mı kılar yoksa hukukla sınırlar mı?"},
            ],
            "'Töre ve yasaya aykırı olmamak şartı' koyuyorsa otoritesi yine kanunla sınırlandırılmış oluyormuş.",
            "Metindeki şart ifadesine dikkat ettiğinde görünüşteki çelişki ortadan kalktı. Hem kanun sınırını hem de eski Türk devlet geleneğinin devamını kapsayan öncüller hangileri oluyor?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Yalnız II ile I ve II arasında kaldım; sultan töreye uysa da kim denetliyordu ki kanunla sınırlanmış sayalım?"},
                {"role": "assistant", "content": "Modern meclis denetimi elbette yoktu ama parça açıkça iki ilke koyuyor: sultanın kararları 'töre ve yasaya aykırı olmamak şartına' bağlı ve kendisi 'hiçbir zaman kutsal ve sorumsuz değildir'. İslam-Türk hukuk geleneğinde hükümdarı töre ve şeri hukuk üstünlüğüne tabi kılan bu ifade I numaralı yargıyı doğrudan çıkarmaz mı?"},
            ],
            "Parçada açıkça 'töre ve yasaya aykırı olmamak şartıyla' yazıyorsa sorunun ölçüsüne göre I kesin çıkarılırmış.",
            "Metin sorularında 'töre ve yasaya aykırı olmamak şartıyla' gibi açık bir kayıt varsa hükümdarın yetkisini bu hukuk sınırıyla birlikte okumak gerekir. Buna eski Türk hanedan geleneğinin devamı da eklendiğinde iki yargı öne çıkıyor.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "'Devletin tek temsilcisi sultandır' dediği için eski Türk devlet geleneği değişmiştir ve sultan kanun üstüdür deyip yalnızca farklı bir şık düşündüm, Yalnız III mü?"},
                {"role": "assistant", "content": "İlk cümlenin tam başını kaçırmış olabiliriz: 'Hun ve Kök Türklerde olduğu gibi Büyük Selçuklu Devleti'nde de ülke, hükümdar ailesinin ortak malı kabul edilmiştir.' Bu cümle eski Türk veraset geleneğinin aynen sürdüğünü gösterirken, kut inancı nedeniyle tahtın kime kalacağı kesin kurallara da bağlanamamıştı. Hangi iki çıkarım parçayla birebir örtüşüyor?"},
            ],
            "Hun ve Kök Türklerle aynı ortak mal anlayışı sürüyormuş ve sultan da töreyle sınırlıymış; kesin veraset kuralı ise hiç yokmuş.",
            "Ülkenin hanedanın ortak malı sayılması hem Hun ve Kök Türk geleneğinin sürdüğünü gösterir hem de kesin veraset sırasının kurulmasını engeller. Sultanın töreyle sınırlandırılmasıyla birleştiğinde parçayla uyuşan iki çıkarım belirginleşiyor.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm D çıkmış, I ve II. Demek ki Selçuklularda kutsal olmamak ve ortak mal geleneği bir arada yürüyor."},
                {"role": "assistant", "content": "Hun ve Kök Türklerden gelen 'ülkenin hanedanın ortak malı sayılması' anlayışının Büyük Selçuklularda devam etmesi eski Türk devlet geleneğinin sürdüğünü gösterir (II), ancak tüm erkek üyelerin eşit hakka sahip olması yüzünden veraset kesin kurallara bağlanamamıştır (III yanlış). Sultanın töre ve yasaya aykırı olmamak şartıyla yetki kullanıp sorumsuz sayılmaması da otoritesinin kanunla sınırlandığını (I) kanıtladığı için doğru yanıt D şıkkıdır."},
            ],
            "Mutlak hâkim ifadesi töre şartıyla dengelenmiş ve belirsiz veraset geleneği sürmüş.",
            "Doğru yanıt D şıkkındaki I ve II'dir. Büyük Selçuklularda sultanın töre ve yasaya bağlı kalması otoritesinin kanunla sınırlandığını, Hun ve Kök Türklerdeki ortak mal anlayışının sürmesi ise eski Türk devlet geleneğinin devam ettiğini gösterir; bu nedenle veraset kesin kurallara bağlanamamıştır.",
        ),
    ],
    "ai-reviewed-0775820e969d3755fe6a": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Tarih biliminin neden 'tekrarlanabilir sonuçlara' dayanmadığını tam anlayamadım, aynı hatalar tekrarlanmıyor mu?",
            "Günlük dilde 'tarih tekerrür eder' dense de bilimsel anlamda her tarihsel olay kendi zamanı, kişileri ve şartlarıyla biriciktir; bir laboratuvar deneyi gibi aynı şartları kurup bir olayı yeniden test edemezsin. Fizik veya kimya gibi deney bilimlerine özgü olup tarihe uymayan özellik hangisi?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Değişim ve süreklilik kavramı sürekli değişen şeyler anlatıyor, bilimsel kural olamaz diye E'yi işaretledim."},
                {"role": "assistant", "content": "Tam aksine, 'değişim ve süreklilik' tarih biliminin temel inceleme ilkelerindendir; çünkü toplumların zaman içinde neleri değiştirdiğini ve neleri koruduğunu neden-sonuç ilişkisiyle analiz eder. Buna karşılık aynı şartlar sağlanınca her defasında tıpatıp aynı sonucun laboratuvar deneyi gibi üretilmesi tarihte mümkün müdür?"},
            ],
            "Laboratuvar deneyi gibi tekrarlanabilirlik doğa bilimlerininmiş; değişim ve süreklilik ise tarihin kendi kavramıymış.",
            "Değişim ve süreklilik içinde neden-sonuç ilişkisi kurmanın tarihin kendi inceleme yöntemi olduğunu görmen doğru. Geçmişteki biricik olaylar laboratuvar deneyi gibi yeniden üretilemeyeceğine göre, doğa bilimlerine özgü kalıp tarih bilimine ait olamayacak özellik hangisidir?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Belgeler, arkeolojik bulgular, çağ-yüzyıl ölçütleri ve neden-sonuç ilişkisi kesin tarihin yöntemidir deyip A, B, D, E'yi eledim."},
                {"role": "assistant", "content": "Tarih metodolojisinin dört temel direğini tek tek belirlemişsin. Sosyal bir insan ve geçmiş bilimi olan tarihte olaylar bir kez yaşanıp bittiğine göre, dışarıda bıraktığın o tek özellik neden tarihe uymaz?"},
            ],
            "Çünkü geçmişi laboratuvarda yeniden deneyip aynı koşullarda tekrarlayamıyoruz.",
            "Her tarihsel olay kendi zamanı ve şartlarıyla biricik olduğu için laboratuvar deneyi gibi aynı koşullarda yeniden üretilemez. Kaynaklara ve nedenselliğe dayanan tarih yönteminin dışında kalan ifade, bu deney tekrarını öne süren yargıdır.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B seçeneğindeki arkeolojik bulgulara öncelik verme ile C arasında kaldım; arkeoloji ayrı bir bilim değil mi?"},
                {"role": "assistant", "content": "Arkeoloji tarihe yardımcı ayrı bir bilim olmakla birlikte tarihçinin bilgiye ulaşmada yazılı ve arkeolojik birinci el bulgulara öncelik vermesi tarih yönteminin temel kuralıdır. Buna karşılık aynı sıcaklık ve basınçta aynı tepkimeyi veren deneylerdeki gibi 'aynı koşullarda tekrarlanabilir sonuç' hangi bilim alanına özgüdür?"},
            ],
            "Tarihçi yazılı ve arkeolojik kaynaklara dayanır ama olayları deney gibi tekrarlayamazmış.",
            "Tarihçinin kaynak incelemesi ile deneysel tekrarlanabilirlik arasındaki sınırı doğru çizdin. Şıklar içinde tarih disiplinine değil doğa bilimlerine özgü kalan ifade hangisi?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Tarihte her şeyin kesin tarihi bilinemez, çağ ve yüzyıl bölmek tarihçinin uydurmasıdır diye D'yi seçtim."},
                {"role": "assistant", "content": "Çağ ve yüzyıl ayrımları öğrenmeyi kolaylaştıran uzlaşımlar olsa da olay ve olguları niceliksel zaman içinde çağ ve yüzyıl ölçütleriyle incelemek tarihin temel çalışma biçimlerinden biridir. Oysa tarihte deney ve gözlemle aynı şartlarda yeniden üretilebilecek bir laboratuvar sonucu bulunmadığına göre tarihe uymayan yargı hangisidir?"},
            ],
            "Zaman ölçütü tarihçinin yöntemiymiş ama deneyle tekrar edilebilir sonuç üretmek tarih için imkânsızmış.",
            "Çağ ve yüzyıl ayrımları tarihçinin olayları düzenlerken başvurduğu bir zaman ölçütüdür; buna karşılık aynı şartlarda tekrarlanabilir sonuç üretmek doğa bilimlerinin deney yöntemine özgüdür ve tarih araştırmalarında geçerli değildir.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm C çıktı. Yani birinci el kaynak, arkeoloji, çağ-yüzyıl ve değişim-süreklilik tarihin kendi yöntemleriymiş."},
                {"role": "assistant", "content": "Tarih bilimi geçmişteki insan faaliyetlerini birinci el yazılı kaynaklar ve arkeolojik bulgular üzerinden inceler, olay ve olguları çağ-yüzyıl gibi zaman ölçütlerine göre ele alır ve değişim-süreklilik içinde neden-sonuç ilişkisi kurar. Aynı koşullarda tekrarlanabilir sonuçlara dayanma ise deney ve gözleme dayalı doğa bilimlerinin özelliği olduğundan doğru cevap C şıkkıdır."},
            ],
            "Tarihin tekil olayları incelemesi bu sayede fen bilimlerinden net olarak ayrılıyormuş.",
            "Doğru yanıt C şıkkındaki aynı koşullarda tekrarlanabilir sonuçlara dayanmasıdır. Tarih bilimi geçmişe ait birinci el kaynakları ve arkeolojik bulguları çağ-yüzyıl ölçütleri ile değişim-süreklilik içinde inceler; ancak her tarihsel olay biricik olduğundan doğa bilimlerindeki gibi deneyle tekrarlanabilir sonuçlar üretmez.",
        ),
    ],
    "ai-reviewed-a3be6db5693308e7c862": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Skolastik düşüncenin tam olarak neyi engellediğini ve feodaliteyle nasıl bir ilişkisi olduğunu anlayamadım.",
            "Skolastik düşünce Orta Çağ Avrupası'nda kilise öğretisini mutlak doğru sayan, kitap ve üstat sözünü sorgulamayan dogmatik bir anlayıştı. Bu yüzden bilimsel araştırmayı ve özgür düşünceyi boğdu; fakat yönetim yapısı olan feodal düzenle çatışmak yerine onunla birlikte yükseldi. Bu durumda skolastik düşüncenin engellemediği alan hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Kilise yönetimde de tek otoriteyse kralların ve derebeylerin yönetimine engel olmuştur diyerek II'nin engel olduğunu düşündüm."},
                {"role": "assistant", "content": "İlk bakışta ikisi otorite yarışı içinde gibi görünebilir ama Orta Çağ'da kilise feodal düzene karşı çıkmadı; tam tersine piskoposlar aracılığıyla kralların ve yerel senyörlerin yanında yer alıp muazzam toprak mülklerine sahip bir feodal kurum gibi işledi ve 'feodal sistem ile skolastik düşünce birlikte güç kazandı'. O hâlde II'ye engel olmuş mudur?"},
            ],
            "Kilise zaten toprak sahibi ve feodal düzenin ortağıymış, birbirlerini beslemişler demek.",
            "Kilisenin piskoposlar ve toprak mülkiyeti üzerinden feodal düzenle iç içe güçlendiğini fark etmen önemli. Deney-gözlem ve yeni fikirler dogmatik yapı nedeniyle baskılanırken, skolastik düşüncenin engel oluşturmadığı toplumsal yapı bu çerçevede hangi öncülde kalıyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Dogmatik olduğu için deney-gözlemi ve yeni fikirleri kesinlikle engellemiştir diye I ve III'ü eledim."},
                {"role": "assistant", "content": "Doğayı doğrudan gözlemlemeyi ve yeni görüş üretmeyi engellediğini çok doğru belirlemişsin. Geriye feodal yönetim anlayışının görülmesi kaldı; skolastik düşünce ile feodal sistem Orta Çağ Avrupası'nda aynı dönemde birlikte var olmadı mı?"},
            ],
            "Birlikte güç kazanmışlarsa II'ye engel oluşturmamış oluyor; yani sadece II söylenemez.",
            "Skolastik düşünce doğa gözlemini ve yeni fikir üretimini baskılarken, feodal düzenle çatışmak yerine aynı Orta Çağ yapısı içinde birbirini beslemişti. Bu eşzamanlılık nedeniyle engel oluşturmadığı yargı yalnız ikinci maddede kalıyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Yalnız II ile II ve III arasında kaldım; skolastik dönem içinde de bazı fikirler çıkmıyor muydu?"},
                {"role": "assistant", "content": "Skolastik anlayış içinde Aristo mantığına dayalı dinî şerhler yapılsa bile kaynakların açıkça belirttiği üzere skolastik düşünce tabiatın doğrudan gözlemlenmesini ve yeni bir dünya görüşü arayışını dışlar; yani yeni fikirlerin ortaya çıkmasına engel oluşturur. Buna karşılık feodal yönetim anlayışı skolastik dönemde zayıfladı mı yoksa onunla birlikte mi gelişti?"},
            ],
            "Skolastik dönem aynı zamanda feodalizmin en güçlü çağıysa II'ye engel olmuş sayılamaz; yeni fikirleri ise bizzat engellemiş.",
            "Soru kökündeki olumsuz ifadeyi esas alarak skolastik düşüncenin hangi toplumsal yapıyla birlikte var olduğunu ayırdın. Bu durumu tek başına karşılayan öncül hangisi?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Skolastik düşüncede Aristo mantığı kullanıldığı için deney ve gözleme yer vardır deyip Yalnız I'i seçtim."},
                {"role": "assistant", "content": "Aristo mantığının kullanılması aldatıcı olabiliyor: skolastik düşünürler Aristo'nun mantığını kendi hazır kitap ve kilise dogmalarını kanıtlamak için kullandılar, ancak doğayı bizzat deney ve gözlemle araştırmak skolastik anlayışta yoktu ve yasaklanıyordu. Dolayısıyla skolastik düşüncenin engel oluşturmadığı şey deney-gözlem değil, aynı çağın hangi siyasi düzenidir?"},
            ],
            "Hazır kitap bilgisine dayanmak zaten deney ve gözlemin engellenmesi demekmiş.",
            "Skolastik düşüncede Aristo mantığının doğrudan doğa gözlemi için değil hazır kilise öğretilerini savunmak için kullanıldığını ayırman doğru. Deney ve yeni fikirlerin önünü kesen bu anlayışın engellemek bir yana birlikte güç kazandığı yönetim düzeni sence hangi öncüldür?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B çıktı, Yalnız II. Yani skolastik düşünce ile feodal sistem Orta Çağ'ın iki uyumlu parçasıymış."},
                {"role": "assistant", "content": "Skolastik düşünce kilise öğretisini ve üstat kitaplarını mutlak kabul ettiği için doğanın gözlemlenmesini (I) ve yeni fikirlerin doğmasını (III) engellemiştir. Ancak feodal yönetim anlayışına engel olmamış, aksine Orta Çağ Avrupası'nda feodal sistem ile skolastik düşünce birbirini destekleyerek birlikte güç kazandığından doğru cevap B şıkkıdır."},
            ],
            "Deney ve yeni fikirleri engelleyip feodalizmle bir arada yaşaması soru mantığını tam oturttu.",
            "Doğru yanıt B şıkkındaki Yalnız II'dir. Skolastik düşünce kilise öğretisi ile üstat bilgilerini mutlak saydığı için deney ve gözlemi (I) ve yeni fikirlerin doğmasını (III) engellemiştir; ancak Orta Çağ Avrupası'nda feodal sistem ve skolastik düşünce birbirini besleyerek birlikte güç kazanmıştır.",
        ),
    ],
    "ai-reviewed-564cc92c1a123a14e86f": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Kırım Savaşı sırasında Osmanlı'nın yanında savaşan Avrupalı devletler hangileriydi, Prusya katılmış mıydı?",
            "1853-1856 Kırım Savaşı'nda Rusya'nın Boğazlar'a ve Akdeniz'e inmesinden endişelenen İngiltere, Fransa ve Piyemonte Krallığı donanma ve asker göndererek Osmanlı yanında savaştı. Buna karşılık 1856 Paris Barış Antlaşması konferansında masada yer alan Prusya, savaş sırasında Osmanlı'ya askerî ve siyasi destek veren müttefikler arasında yer almış mıydı?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "1856 Paris Barış Antlaşması'nı imzalayan devletler içinde Prusya da olduğu için Kırım Savaşı'nda bize destek vermiştir sanıp farklı şıklar düşündüm; hangisini yok saymalıyım?"},
                {"role": "assistant", "content": "Prusya'nın 1856 Paris Barış Kongresi'ne büyük devletlerden biri olarak katıldığı bilgisi çok yerinde, tam da burası karıştırılıyor. Ancak Paris'teki büyük devletler kongresine katılmakla 1853'ten itibaren fiilen Boğazlar'a filo ve Kırım'a asker çıkarıp Rusya'ya karşı Osmanlı yanında savaşmak aynı şey değildir; savaşta Osmanlı'nın müttefiki olan ikili hangileriydi?"},
            ],
            "İngiltere ve Fransa 1853 Ekim'inde hemen donanma göndermişler, Prusya ise savaşa asker göndermeyip sadece barış kongresine katılmış.",
            "Paris Barış Kongresi'ne büyük devlet sıfatıyla katılmakla 1853'te Boğazlar'a donanma gönderip fiilen savaşmayı ayırman doğru. İngiltere ve Fransa Osmanlı safında yer alırken, cephede destek vermeyip yalnızca barış masasında görünen tek devlet hangi öncülde kalıyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "İngiltere ve Fransa Rusya'nın Boğazlara inmesini istemediği için destek vermiştir; ama bunların dışında kalan Prusya yok mu yoksa başka biri mi tereddütte kaldım."},
                {"role": "assistant", "content": "İngiltere ve Fransa'nın 23 Ekim 1853'te filolarını İstanbul'a gönderip Osmanlı yanında savaşa girdiğini doğru belirlemişsin. Soru 'hangileri yoktur?' diye sorduğuna göre İngiltere ve Fransa dışında listede kalan üçüncü devlet Kırım Savaşı'nda fiilî destek vermiş miydi?"},
            ],
            "İngiltere ve Fransa kesin destek verdiyse listede dışarıda kalan tek devlet Prusya oluyor.",
            "İngiltere ve Fransa 1853'te Boğazlar dengesi için fiilen Osmanlı yanında savaşa girerken, Prusya cepheye asker göndermeyip yalnızca 1856 Paris Konferansı'nda masada yer almıştı. Savaş desteği vermeyen taraf bu ayrımla netleşiyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Yalnız II ile II ve III arasında kaldım; Fransa da Katolik-Ortodoks meselesinden savaşa biraz geç ya da tereddütlü girmedi mi?"},
                {"role": "assistant", "content": "Kutsal Yerler Sorunu zaten Katoliklerin koruyucusu Fransa ile Ortodoksların koruyucusu Rusya arasındaki çekişmeyle alevlenmişti ve 23 Ekim 1853'te İngiliz filolarıyla birlikte Fransız filoları da İstanbul'a ulaşıp Kırım'a asker çıkardı. Öyleyse hem askerî hem siyasi destek veren Fransa yok sayılabilir mi?"},
            ],
            "Fransa başından beri Kutsal Yerler krizinde ve İngiltere'yle aynı filoda yanımızdaymış, o zaman yalnızca II kalıyor.",
            "Fransa'nın İngiltere ile birlikte Osmanlı'ya filo gönderdiğini hatırlayınca üçüncü öncüle dair tereddüdün giderildi. Kırım Savaşı'nda destek vermeyen tek devleti gösteren ifadeye yönelebilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Prusya Bismarck zamanında Osmanlı dostuydu, İngiltere ise sonradan Kıbrıs ve Mısır'ı aldığı için bize destek vermemiştir deyip Yalnız I dedim."},
                {"role": "assistant", "content": "İngiltere'nin Osmanlı'nın toprak bütünlüğünü koruma siyasetini bırakıp Mısır'a yönelmesi 1878-1882 sonrasındadır; oysa 1853 Kırım Savaşı'nda İngiltere Boğazları Rus tehdidine karşı korumak için Osmanlı'yı fiilen destekledi. Prusya ise savaşta tarafsız kalıp yalnızca 1856 Paris Konferansı'na katıldığına göre listede dışarıda kalan devlet hangisidir?"},
            ],
            "XIX. yüzyılın sonundaki İngiliz politikasını 1853'e taşımışım yanlışlıkla; o dönemde İngiltere yanımızdaymış.",
            "İngiltere'nin Osmanlı toprak bütünlüğünden vazgeçmesi 1878-1882 sonrası döneme aittir; 1853 Kırım Savaşı'nda Rus yayılmasına karşı Osmanlı'yı fiilen desteklemişti. Bu kronolojiyi düzeltince savaşta tarafsız kalan tek güç ayrışıyor.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B imiş, Yalnız II. İngiltere ve Fransa dışında Sardinya-Piyemonte de katılmıştı ama Prusya savaşta yoktu değil mi?"},
                {"role": "assistant", "content": "1853-1856 Kırım Savaşı'nda Rus tehdidi karşısında Boğazları korumak isteyen İngiltere ve Fransa filoları ile kara birlikleriyle Osmanlı'ya hem askerî hem siyasi destek verdi; sonradan Sardinya-Piyemonte de katıldı. Prusya ise savaşa girmeyip yalnızca 1856 Paris Barış Konferansı'na katıldığı için destek verenler arasında yer almaz; doğru cevap B şıkkıdır."},
            ],
            "Konferansa katılmakla savaşa katılmanın farklı olması sorunun ince noktasıymış.",
            "Doğru yanıt B şıkkındaki Yalnız II'dir. 1853-1856 Kırım Savaşı'nda Rus tehdidi karşısında Boğazları korumak isteyen İngiltere ve Fransa Osmanlı'ya hem askerî hem siyasi destek vermiştir; Prusya ise savaşa girmeyip yalnızca 1856 Paris Barış Antlaşması kongresinde masada yer almıştır.",
        ),
    ],
    "ai-reviewed-84c3fedbc013647189fc": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Hz. Ali'nin ardından Muaviye halife olunca neden ayrı bir dönem başlamış sayılıyor?",
            "Dört Halife devrinde halifeler seçim, biat ve şûra ile belirleniyordu. 661'de Muaviye'nin Şam merkezli olarak halifeliğe geçmesi ve sonrasında halifeliği babadan oğula geçen bir hanedan saltanatına dönüştürmesiyle İslam tarihinin ilk hanedan devleti başladı. Bu dönemi adlandıran hanedan hangisiydi?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "İslam tarihindeki en meşhur uzun hanedanlık Abbasiler olduğu için Muaviye ile Abbasiler başlamıştır sanıp B'yi seçtim."},
                {"role": "assistant", "content": "Abbasiler 750 yılında ihtilalle iktidara gelen ve beş yüz yıl süren sonraki hanedandır. Oysa 661'de Dört Halife Dönemi biterken Şam'ı merkez yapıp ilk İslam hanedanını kuran Muaviye hangi sülaleye adını vermiştir?"},
            ],
            "Abbasiler 750'de sonradan gelmiş, 661'de Şam merkezli ilk hanedan başkaymış.",
            "Abbasilerin 750 yılında iktidara gelen sonraki hanedan olduğunu hatırlaman önemli. Dört Halife Dönemi'nin ardından 661'de Şam merkezli kurularak 750'ye kadar hüküm süren ve İslam tarihinde saltanatı başlatan bu ilk hanedan hangisi oluyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Dört Halife Muaviye'den önceydi, Abbasiler de Şam merkezli hanedanı yıktı diye B ve D'yi eledim."},
                {"role": "assistant", "content": "Öncesini ve sonrasını tam sırasına oturtmuşsun. Kalan seçenekler içinde Fatımiler Kuzey Afrika-Mısır'da kurulan Şiî bir devlet, Büveyhiler ise İran-Irak merkezli emirlikti; 661'de Şam'da ilk İslam hanedanlığını kuran hangisidir?"},
            ],
            "Şam'daki ilk hanedanın adı Muaviye'nin soyundan geliyor.",
            "Fatımilerin Kuzey Afrika-Mısır, Büveyhilerin ise İran-Irak çizgisindeki daha geç dönemlerde ortaya çıkması diğer olasılıkları dışarıda bırakıyor. 661'de Şam merkezli olarak Muaviye'nin başlattığı ilk hanedan doğrudan o sülalenin adını taşır.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Emeviler ile Abbasiler arasında gidip geliyorum; ikisinin merkezini ve sırasını karıştırıyorum."},
                {"role": "assistant", "content": "Sırayı çok kolay aklında tutabilirsin: Dört Halife'nin ardından 661'de Şam'da Muaviye'nin başlattığı ilk hanedan devri 750'ye kadar sürdü; bu devri yıkarak 750'de Bağdat'ı kuran ikinci hanedan ise Abbasilerdir. Buna göre 661'de Muaviye ile başlayan ilk hanedan hangisi olur?"},
            ],
            "Şam 661 ilk hanedan, Bağdat 750 sonraki hanedanmış.",
            "661'deki Şam merkezli kuruluşla 750 sonrasındaki Bağdat merkezli dönemi kronolojik sıraya koyman farkı açıkça ortaya çıkarıyor. Dört Halife'nin ardından Muaviye ile başlayıp yaklaşık doksan yıl süren bu ilk İslam hanedanı hangisidir?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Muaviye'nin oğlu Yezid Kerbela olayında olduğu için Muaviye devri Dört Halife içinde devam eder, sonrası ayrıdır deyip D'yi seçtim."},
                {"role": "assistant", "content": "Dört Halife Dönemi Hz. Ebubekir, Hz. Ömer, Hz. Osman ve Hz. Ali'nin şehadetiyle 661'de sona erer; Muaviye Dört Halife'den biri değildir, aksine 661'de Şam merkezli kendi hanedanını kurarak seçim usulünden saltanata geçişin temelini atmıştır. Bu ilk İslam hanedanlığının adı hangisiydi?"},
            ],
            "Dört Halife Hz. Ali'nin ölümüyle bitiyormuş, Muaviye zaten yeni hanedan devrini başlatıyormuş.",
            "Hz. Ali'nin 661'de şehadetiyle Dört Halife Devri kapandığı için Muaviye o dönemin devamı sayılmaz. Aksine Şam'ı merkez yapıp halifeliği saltanata dönüştürmesiyle İslam tarihinin ilk hanedan dönemi başlamış oldu.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm C imiş, Emeviler. Türkistan'da Buhara ve Semerkant'a akınlar da bu dönemde mi başlamıştı?"},
                {"role": "assistant", "content": "661'de Muaviye'nin halifeliği Şam merkezli olarak üstlenmesiyle ilk İslam hanedanı olan Emeviler Dönemi (661-750) başladı ve ordular Türkistan'dan Kuzey Afrika'ya uzanan fetihlere girişti. Dört Halife öncesi dönem, Abbasiler 750 sonrası, Fatımiler ile Büveyhiler ise daha geç devletlerdir; doğru cevap C şıkkıdır."},
            ],
            "632-661 Dört Halife, 661-750 Emeviler ve 750 sonrası Abbasiler diye akılda kalıcıymış.",
            "Doğru yanıt C şıkkındaki Emevilerdir. 661 yılında Muaviye'nin Şam merkezli olarak halifeliğe geçmesiyle Dört Halife Dönemi sona ermiş, 750 yılına kadar sürecek olan ve halifeliğin babadan oğula geçtiği ilk İslam hanedanı yani Emevi Devleti başlamıştır.",
        ),
    ],
    "authoring-001": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "1939 Erzincan depreminin ardından ülkede nasıl bir toplumsal seferberlik yaşandı?",
            "27 Aralık 1939'daki büyük Erzincan depremi Türkiye'nin yaşadığı en yıkıcı felaketlerden biri oldu ve felaketin hemen ertesinde afetzedelere yardım eli uzatmak için tüm ülkeyi kapsayan toplumsal bir dayanışma harekete geçti. Bu ülke çapındaki dayanışma adımını hangi seçenek yansıtıyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Böyle büyük bir deprem sonrası devletin koordinasyon için özel bir afet bakanlığı kurması gerekir diye C şıkkını işaretledim."},
                {"role": "assistant", "content": "Büyük afetlerin kurumsal düzenlemelere yol açması modern dönemden bildiğimiz bir reflekstir; ancak 1939 Erzincan depreminin hemen ardından yaşanan ve kaynakların özellikle vurguladığı gelişme yeni bir bakanlık kuruluşu değildi. Depremzedelerin acil yaralarını sarmak için bütün yurtta doğrudan hangi toplumsal adım atıldı?"},
            ],
            "Yeni bir bakanlık kurulmasından değil, halkın ve ülkenin topyekûn yardım seferberliğinden söz ediliyormuş.",
            "Afet yönetimine ilişkin ayrı bakanlık ve kurumsal müdürlükler çok daha sonraki dönemlerde ortaya çıktı. 27 Aralık 1939 Erzincan depreminin hemen ertesinde yaşanan ise afetzedeler için bütün yurdu kapsayan acil bir yardım seferberliğiydi.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Depremden hemen sonra sanayi tesisi, yurt dışı göçü veya tarım reformu gibi ilgisiz işlerin yapılmayacağı belli diyerek B, D, E'yi eledim."},
                {"role": "assistant", "content": "Yıkım sonrası acil önceliklerle bağdaşmayan üç seçeneği çok yerinde ayıklamışsın. Kalan iki seçenekten biri kurumsal yeni bir bakanlık kurulduğunu iddia ediyor, diğeri ise afetzedelere yardım eli uzatmak için ülke çapında başlatılan büyük dayanışmayı anlatıyor; tarihî gerçek hangisidir?"},
            ],
            "Acil ihtiyaçta ilk olarak ülke çapında büyük bir yardım kampanyası başlatılmış olmalı.",
            "Ağır yıkımın hemen ardından sanayi ya da tarım reformu gibi adımlar söz konusu olamayacağından, ülke genelinde afetzedelere yönelik büyük bir yardım kampanyası başlatılması tarihsel gerçeklikle tam örtüşüyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneğindeki yardım kampanyası ile C seçeneğindeki bakanlık oluşturma arasında kaldım."},
                {"role": "assistant", "content": "Türkiye'de afet yönetimiyle ilgili kurumsal müdürlük veya bakanlık yapıları çok daha sonraki on yıllarda şekillendi; buna karşılık 27 Aralık 1939 depreminin ardından toplum ve devlet eliyle doğrudan afetzedelere ulaşmak için bütün yurtta ne başlatılmıştı?"},
            ],
            "1939'da hemen ayrı bakanlık kurulmamış, ülke genelinde büyük bir yardım seferberliği başlatılmış.",
            "Ayrı bakanlık gibi kurumsal düzenlemelerin daha sonraki dönemlere ait olduğunu görüp 1939'daki acil seferberliğe yönelmen doğru. Büyük yıkımın hemen ardından depremzedelere yardım eli uzatmak üzere ülke genelinde başlatılan o toplumsal girişim hangisi oluyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Şehir tamamen yıkıldığı için Erzincan halkı yurt dışına göç ettirilmiştir diye D şıkkını seçtim."},
                {"role": "assistant", "content": "Büyük yıkım ve geçici iç barınma zorlukları yaşansa da devlet vatandaşlarını yurt dışına göç ettirme gibi bir yola başvurmadı; aksine 1939'da II. Dünya Savaşı başlamış durumdaydı ve halkın bütün yurdu kapsayan yardım eli Erzincan'a uzandı. İçeride başlatılan bu dayanışma adımı hangisidir?"},
            ],
            "Hem II. Dünya Savaşı varken yurt dışına göç ettirme mantıksızmış hem de içeride dayanışma yapılmış.",
            "II. Dünya Savaşı'nın başladığı 1939 koşullarında yurt dışına göç ettirme gibi bir seçeneğin gerçekçi olmadığını görmen yerinde. Afet sonrasında depremzedelerin ihtiyaçlarını karşılamak amacıyla ülke genelinde harekete geçirilen dayanışma adımı hangisidir?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A imiş, bütün yurtta büyük bir yardım kampanyası başlatılması."},
                {"role": "assistant", "content": "27 Aralık 1939 Erzincan depremi Türkiye tarihinin en yıkıcı depremlerinden biri olmuş, ardından depremzedelere yardım eli uzatmak üzere bütün yurtta büyük bir yardım kampanyası başlatılmıştır. Yeni sanayi tesisi, ayrı bakanlık, yurt dışına göç ya da tarım reformu bu sürecin gelişmesi olmadığından doğru yanıt A şıkkıdır."},
            ],
            "Deprem sonrası toplumsal dayanışma tarih kitaplarında da bu yönüyle anılıyormuş.",
            "Doğru yanıt A şıkkındaki bütün yurtta büyük bir yardım kampanyası başlatılmasıdır. 27 Aralık 1939 Erzincan depremi Türkiye'de yaşanan en yıkıcı depremlerden biri olmuş, felaketin hemen ardından depremzedelere yardım ulaştırmak amacıyla tüm ülkeyi kapsayan büyük bir yardım kampanyası başlatılmıştır.",
        ),
    ],
    "authoring-004": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "1918 İspanyol gribinin ilk görüldüğü askerî hastane neden İspanya'da değil de başka bir yerde?",
            "Hastalığa 'İspanyol gribi' denmesinin sebebi I. Dünya Savaşı sansürü olmayan İspanya basınının salgını açıkça yazmasıydı; ancak bilinen en erken askerî hastane vakaları ve görsel kayıtları ABD'nin orta kesimindeki bir eyalette bulunan büyük bir askerî eğitim kampındaki hastaneden gelir. Bu ABD eyaleti ve kampı hangisiydi?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "ABD'den Avrupa'ya asker ve göçmen hep New York üzerinden gittiği için hastane Ellis Adası'ndadır deyip B'yi işaretledim."},
                {"role": "assistant", "content": "New York'taki Ellis Adası göçmen kabul istasyonu olması bakımından çok ünlüdür ve ABD bağlantısını doğru kurmuşsun; fakat 1918 İspanyol gribi hastalarının yattığı ve salgının erken dönem fotoğraflarının çekildiği ünlü askerî hastane göçmen adası değil, I. Dünya Savaşı askerî eğitim kampının adıydı. ABD'nin iç kesimindeki o eyalet ve kamp adını hatırlıyor musun?"},
            ],
            "Ellis Adası sivil göçmen adasıydı hakikaten, burası bir eyaletteki askerî kamp hastanesiymiş.",
            "New York'taki Ellis Adası'nın sivil göçmen kabul merkezi olduğunu hatırlaman iki Amerikan yerini ayırmanı sağlıyor. I. Dünya Savaşı askerî eğitim kampı niteliği taşıyan ve 1918 İspanyol gribi hastalarının tedavi gördüğü o askerî hastane bu durumda hangisidir?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Avrupa başkentlerindeki hastaneler olan C, D, E'yi eledim çünkü I. Dünya Savaşı Amerikan kampında başlamıştı diye hatırlıyorum; ama New York mu Kansas mı emin olamadım."},
                {"role": "assistant", "content": "Avrupa şıklarını eleyip ABD içinde iki seçenek bırakman çok isabetli. İkisinden Ellis Adası askerî bir eğitim kampı değil limandaki sivil göçmen karantina merkeziydi; oysa Camp adını taşıyan ünlü I. Dünya Savaşı askerî kamp hastanesi hangi eyaletteydi?"},
            ],
            "Adında 'Camp' geçtiğine göre askerî eğitim üssü olan yer Kansas'takiymiş.",
            "Ellis Adası deniz yoluyla gelen sivil göçmenlerin kabul edildiği bir merkezken, Camp Funston doğrudan I. Dünya Savaşı askerlerinin toplandığı eğitim üssüydü. 1918 salgınının bilinen erken askerî hastane kayıtları bu kamptan geliyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneği ile B seçeneği arasında kaldım; ikisi de ABD'de yer alıyor."},
                {"role": "assistant", "content": "Soru kökünde 'hastaların yattığı askerî hastane' vurgusuna bakalım: Ellis Adası ABD'ye denizden gelen göçmenlerin kayıt edildiği sivil bir ada kapısıydı, oysa 'Camp Funston' doğrudan Amerikan askerlerinin toplandığı askerî eğitim kampı ve hastanesiydi. Bu nitelik farkına göre hangisi doğrudur?"},
            ],
            "'Askerî hastane' ifadesi doğrudan askerî eğitim kampı olan ilkiyle örtüşüyor.",
            "Sivil göçmen limanı ile askerî eğitim kampı arasındaki nitelik farkı sorudaki 'askerî hastane' kaydını doğrudan karşılıyor. Avrupa cephesinden önce ABD içindeki sevkiyat üssünde çekilen koğuş kayıtları bu noktada belirleyici oluyor.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Avrupa cephesinde I. Dünya Savaşı sürerken en yoğun asker hastanesi Paris'tedir diye D şıkkını seçtim."},
                {"role": "assistant", "content": "Savaşın merkezinin Avrupa olması öyle düşündürmüş ama 1918 salgınının tarih ders kitaplarında özellikle fotoğrafıyla yer alan en bilinen askerî koğuşu Avrupa cephesinde değil, ABD'de askerlerin sevk öncesi eğitim aldığı bir kamptaydı. ABD içindeki bu askerî kamp hastanesi hangisiydi?"},
            ],
            "Cephedeki değil, ABD içindeki sevkiyat kampı hastanesi kastediliyormuş.",
            "Avrupa cephe hastaneleri yerine ABD içindeki sevkiyat kampına yönelmen karışıklığı gideriyor. New York'taki göçmen adasından farklı olarak doğrudan askerî eğitim üssü ve hastanesi olarak kayıtlara geçen merkez sence hangisi?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A çıkmış, Kansas'ta Camp Funston. Fotoğrafıyla birlikte ders kitabında da bu yer geçiyordu değil mi?"},
                {"role": "assistant", "content": "1918 yılında İspanyol gribi tedavisi gören hastaların yattığı ve salgın tarihinin simge görsellerinden birine konu olan askerî hastane ABD'nin Kansas eyaletindeki Camp Funston üssündedir. Ellis Adası göçmen merkezi, Woolwich, Val-de-Grâce ve Charité ise farklı ülke ve kurumlara ait olduğundan doğru yanıt A şıkkıdır."},
            ],
            "Adının Camp Funston olması askerî niteliğini de doğruluyormuş.",
            "Doğru yanıt A şıkkındaki Kansas'ta Camp Funston'dır. 1918 yılında İspanyol gribi tedavisi gören hastaların yattığı ve kaynaklarda fotoğrafıyla yer alan askerî hastane, ABD'nin Kansas eyaletindeki Camp Funston askerî üssünde bulunmaktadır.",
        ),
    ],
    "authoring-006": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Klasik mimaride mezar taşı dışında sınır ve zafer anıtı olarak da dikilen dikey taş levhaya ne denir?",
            "Antik Yunan ve Klasik çağ mimarisinde üzerine yazıt veya kabartma işlenen, öncelikle mezar taşı olarak kullanılan ama aynı zamanda kent veya mülkiyet sınırlarını belirlemek ve kazanılan askerî zaferleri anmak amacıyla da dikilen dikey taş levhaların özel bir terimi vardır. Bu mimari terim ve ikili işlevi hangi seçenekte birlikte verilmiştir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Taş bloklar üzerine oyulup zafer sahnelerini gösterdiği için Kabartma deyip B şıkkını seçtim."},
                {"role": "assistant", "content": "Kabartma (rölyef), taşın yüzeyine uygulanan bir heykel tekniğinin adıdır; burada ise bizzat dikey olarak dikilen taş levhanın mimari türü ve mezar taşı dışındaki işlevi soruluyor. Antik Çağ'da sınır işareti ve zafer anıtı olarak dikilen bu dikey taş levha hangisidir?"},
            ],
            "Kabartma bir süsleme tekniğiymiş, mezar ve sınır dikili levhasının ayrı adı varmış.",
            "Kabartma taşın yüzeyine uygulanan bir oyma tekniğiyken, soru doğrudan mezar taşı, sınır belirteci ve zafer anıtı olarak dikilen müstakil dikey taş levhayı soruyor. Klasik mimaride bu levha özel bir adla anılır.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Sütun çatı taşır, mozaik zemin döşer diye C ve E'yi eledim; ama Obelisk ile Stel arasında tam ayırımı yapamadım."},
                {"role": "assistant", "content": "Taşıyıcı mimari öğe olan sütunla kaplama olan mozaiği doğru elemişsin. Kalan iki terimden Obelisk daha çok Antik Mısır'da tek parça hâlinde göğe sivrilen dört köşeli anıtsal dikilitaşlara verilir; oysa Klasik mimaride dikdörtgen dikey levha biçimindeki mezar taşı hangisidir?"},
            ],
            "Obelisk Mısır dikilitaşıysa, mezar taşı ve sınır taşı olarak kullanılan yassı dikey taş levha Stel oluyor.",
            "Antik Mısır geleneğindeki dört köşeli dikilitaşlarla Klasik mimarideki mezar levhasını ayırman düğümü çözüyor. Mezar taşı olmasının yanında sınır belirtme ve askerî zaferleri anma amacıyla da dikilen dikey taş levha eşleşmesi bu durumda hangisi olur?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneğindeki Obelisk de dikey taş değil mi? Onunla D seçeneği arasında kaldım."},
                {"role": "assistant", "content": "İkisinin de dikey taş olması benzetmeyi kolaylaştırıyor ama klasik mimari sözlüğünde doğrudan 'mezar taşı olarak kullanılan dikey taş levha' tanımını karşılayan ve aynı zamanda sınır belirleme ile zafer anma işlevini taşıyan kavram Obelisk değildir. Hangisi mezar taşının bizzat klasik mimari adıdır?"},
            ],
            "Mezar taşının adı doğrudan Stelmiş, Obelisk farklı bir anıtmış.",
            "Dikey mezar taşı tanımını merkeze alarak iki anıt türü arasındaki karışıklığı çözdün. Bunun yanında sınır çizme ve zafer anma işlevlerini birleştiren ifade hangisi?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Zaferleri göstermek için tapınak girişine iki tane dikildiği için Obelisk ve tapınak sütunu eşleşmesi doğrudur diye A'yı seçtim."},
                {"role": "assistant", "content": "Tapınak sütunu ve çeşme yapımı hem işlev olarak soru kökündeki 'mezar taşı dışındaki kullanım alanıyla' uyuşmuyor hem de klasik mezar levhası Obelisk değildir. Mezarların başına konulan ve gerektiğinde sınır ya da askerî zafer işareti yapılan bu dikey levha hangisidir?"},
            ],
            "Tapınak sütunu ile mezar taşı işlevi uyuşmuyor; mezar taşının sınır ve zafer için kullanıldığı tek şık D kalıyor.",
            "Hem mezar taşı olma niteliğini hem de sınır ve zafer anma işlevlerini birlikte kontrol edince tapınak sütunu gibi öğeler dışarıda kalıyor. Klasik mimarideki bu dikey taş levha tanımı tek bir kavrama çıkıyor.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm D çıktı, Stel. Yani mezar taşı dışında sınır ve zafer taşı olarak da dikiliyormuş."},
                {"role": "assistant", "content": "Klasik mimaride genellikle mezar taşı olarak kullanılan dikey taş levhalara 'stel' adı verilir; steller mezarların yanı sıra sınır belirtmek ve kazanılan askerî zaferleri anmak için de dikilirdi. Obelisk, kabartma, sütun ve mozaik farklı mimari veya sanat kavramları olduğundan doğru yanıt D şıkkıdır."},
            ],
            "Müzelerde gördüğümüz yazılı antik mezar taşlarının adı da buradan geliyormuş.",
            "Doğru yanıt D şıkkındaki \"Stel – sınır belirtmek ve askerî zaferleri anmak\" eşleşmesidir. Klasik mimaride genellikle mezar taşı olarak kullanılan dikey taş levhalara stel adı verilmiş, bu levhalar ayrıca sınırları belirtmek ve askerî zaferleri anmak için de dikilmiştir.",
        ),
    ],
    "authoring-007": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Mezopotamya kanunlarında temel ceza anlayışı nasıldı, sadece bedensel ceza mı uygulanırdı?",
            "Kaynağını dine dayandıran ve Hammurabi gibi metinlerle bilinen Mezopotamya kanunlarında suçlunun işlediği fiilin aynısıyla karşılık bulması esası (göze göz, dişe diş) yaygındı; ancak her durumda bu uygulanmaz, bazı durumlarda ekonomik bir yaptırıma da başvurulurdu. Bu ikiliyi hangi seçenek sırasıyla veriyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Modern ceza hukuku gibi düşünüp ağır suçlara hapis, hafiflerine para cezası verilir deyip C'yi seçtim."},
                {"role": "assistant", "content": "Günümüz hukukunda hapis cezası temel yaptırımdır ama Eski Çağ Mezopotamya toplumlarında uzun süreli modern hapishane sistemi merkezde değildi; bunun yerine 'göze göz, dişe diş' biçiminde bilinen karşılık ilkesi esastı. İlk sıraya bu temel ilkeyi koyduğunda hangi ikili kalıyor?"},
            ],
            "Eski Çağ'da hapis yerine dişe diş karşılık ilkesi esastı, o da kısasa kısas oluyormuş.",
            "Eski Çağ Mezopotamya hukukunda modern hapishane sisteminin değil karşılık esasının belirleyici olduğunu fark etmen doğru. Genel ilke yanında bazı durumlarda suçlulara bedensel ceza yerine maddi bir karşılık olarak hangi yaptırımın uygulandığını düşünebilirsin.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Mezopotamya hukuku deyince genel ilkenin kesinlikle kısasa kısas olduğunu biliyorum ama ikinci kısım hapis mi para cezası mı çıkaramadım."},
                {"role": "assistant", "content": "Genel ilkeyi 'kısasa kısas' olarak kesin belirlemen sorunun yarısını çözdü. İlk Çağ Mezopotamya kanunlarında kısas uygulanmayan veya uzlaşılan durumlarda suçlular modern anlamda uzun süreli hapishanelere mi konuyordu, yoksa mağdura ya da devlete mal/para ödemeye mi mahkûm ediliyordu?"},
            ],
            "Uzun süreli hapis yerine tazminat veya gümüş olarak para cezası veriliyormuş o çağda.",
            "Modern hapishane sisteminin bulunmadığı İlk Çağ Mezopotamya kanunlarında, 'göze göz' anlamındaki kısasa kısas ana ilke olsa da statü farkı ya da uzlaşı durumlarında gümüş üzerinden maddi para cezasına başvuruluyordu.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B seçeneği ile E seçeneği arasında kaldım; kısasa kısas tamam da diğeri para mıydı hapis miydi?"},
                {"role": "assistant", "content": "Urkagina ve Hammurabi metinleri incelendiğinde kısasa kısas yanında özellikle bazı malî ya da alt/farklı statülere ilişkin durumlarda suçluya belirli ölçüde gümüş/para cezası kesildiği görülür; o dönemlerde kapsamlı bir hapsetme rejimi ana yaptırım değildi. Buna göre iki seçenekten hangisi doğrudur?"},
            ],
            "Hapis bugünün ceza biçimiymiş, Mezopotamya'da istisnai yaptırım para cezasıymış.",
            "Mezopotamya hukukundaki yaygın cezalandırma biçimi ile modern hapis cezasını birbirinden ayırdın. Genel ilkeyi ve istisnai yaptırımı bu sırayla karşılayan ikiliye bakabilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Önemli olan sıralamadır, önce ağır ceza olarak sürgün, yetmezse kısasa kısas yapılır diye A'yı işaretledim."},
                {"role": "assistant", "content": "Soru iki ayrı yaptırımı ağırlık sırasına göre değil, 'genellikle uygulanan ilke ile bazı durumlarda başvurulan yaptırım' olarak soruyor. Mezopotamya hukukunda asıl yaygın ve bilinen genel ilke sürgün müydü yoksa kısasa kısas mıydı?"},
            ],
            "Genel ilke kesinlikle kısasa kısasmış; zaten sıralamayı ters okumuşum.",
            "Soru kökündeki sıralamayı düzelttiğinde ilk başta yaygın ilkenin, ardından istisnai yaptırımın gelmesi gerektiği açığa çıkıyor. Bu düzeni doğru sırayla veren eşleşmeyi gözden geçirebilirsin.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B imiş, kısasa kısas ve para cezası. Sümerlerden Babillere ikisi de görülüyor muydu?"},
                {"role": "assistant", "content": "Mezopotamya kanunlarında genel hukuk ilkesi olarak kısasa kısas uygulanmış, ancak bazı durumlarda suçlulara para cezası da verilmiştir. Modern hapis ve sürgün düzenlemeleri buradaki genel-özel ikiliğini karşılamadığından doğru yanıt B şıkkıdır."},
            ],
            "Özel mülkiyet ve aile hükümlerinin yanında bu iki ceza biçimi temelmiş.",
            "Doğru yanıt B şıkkındaki \"Kısasa kısas – para cezası\"dır. Kaynağını dine dayandırıp insanı ve mülkiyeti esas alan Mezopotamya kanunlarında genellikle suçun işlendiği fiille karşılık gördüğü kısasa kısas ilkesi uygulanmış, bazı durumlarda ise suçlulara para cezası verilmiştir.",
        ),
    ],
    "authoring-009": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Asya Hunlarından beri keçe çadırın arabaya konması göçebe yaşamda neyi kolaylaştırıyordu?",
            "Türkistan bozkırlarında konargöçer yaşayan Türkler yazlık ve kışlık otlaklar arasında sürekli yer değiştiriyordu; her konaklamada çadırı söküp yeniden kurmak yerine çadırı doğrudan arabanın üzerine yerleştirmek barınma sorununa pratik bir çözüm getirdi. Hareket hâlindeki bu barınma kolaylığını hangi ifade anlatıyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Ev formu yapıldığına göre artık tarıma ve yerleşik hayata geçmeye başlamışlardır diye B şıkkını seçtim."},
                {"role": "assistant", "content": "Keçe çadırın tekerlekli araba üzerine konması evi toprağa sabitlemek için mi yapılır, yoksa tam tersine konargöçerlerin hareket hâlindeyken de evlerini yanlarında taşıyabilmesi için mi?"},
            ],
            "Tekerlekli arabanın üstündeyse yerleşik olmak için değil, hareket edebilmek için yapılmıştır elbette.",
            "Tekerlekli bir araba üzerine çadır kurmanın toprağa yerleşmekten çok hareketliliği desteklediğini fark etmen yerinde. Konargöçer Türklerin yaylak ve kışlak arasında yer değiştirirken barınma ihtiyaçlarını nasıl pratik biçimde çözdüğünü anlatan ifade sence hangisi?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Yerleşik tarım (B), hayvanları otlaktan uzak tutma (D) ve şehir töreni (E) konargöçerliğe ters olduğu için onları eledim."},
                {"role": "assistant", "content": "Konargöçer yaşamın hayvancılık ve hareketlilik temeline uymayan üç seçeneği hemen ayıklamışsın. Kalan iki seçenekten C yalnızca arabanın üretim malzemesinden söz ediyor; oysa keçe bir çadırın arabaya yerleştirilmesi göç eden aileye doğrudan hangi yaşam kolaylığını sağlar?"},
            ],
            "Metal kullanımı çadır koymakla ilgili değil; göçerken söküp kurmadan evi beraberinde götürmeyi sağlıyor.",
            "Yaylak ve kışlak arasında sürekli yer değiştiren konargöçerler için keçe çadırı araba üzerine yerleştirmek, her konaklamada yeniden kurma zahmetini ortadan kaldırıp barınağı hareket hâlindeyken de yanlarında taşımalarını sağlıyordu.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneği ile D seçeneği arasında kaldım; hayvanlar için daha güvenli olsun diye arabayla otlakların dışına mı çekiliyorlardı?"},
                {"role": "assistant", "content": "Konargöçer hayvancılığın amacı sürüleri otlaklardan uzak tutmak değil, tam tersine mevsimine göre taze otlaklara ulaştırmaktır. Bu otlak arayışı nedeniyle sık sık yer değiştirirken arabanın üzerindeki keçe çadır aileye ne kazandırmış olur?"},
            ],
            "Sürülerle yeni otlaklara göç ederken evlerini de hiç bırakmadan yanlarında götürebiliyorlarmış.",
            "Konargöçer yaşamda sürülerin otlak ihtiyacını hatırlayınca iki ifade arasındaki çelişki ortadan kalktı. Hareket hâlindeyken barınma imkânının nasıl taşındığını anlatan yargıyı inceleyebilirsin.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Pazırık kurganından araba kalıntısı çıktığı için dayanıklı metal kullandıklarını kanıtlar deyip C şıkkını işaretledim."},
                {"role": "assistant", "content": "Pazırık gibi kurganlarda maden ve ahşap işçiliği örnekleri bulunması madencilik kültürünü gösterir ama soru bunu değil, 'keçe bir çadırın araba üzerine yerleştirilmesinin' sağladığı imkânı soruyor. Çadırı tekerlekli şasiyle birleştirmenin sağladığı doğrudan fayda nedir?"},
            ],
            "Keçe çadırı arabaya yerleştirmenin metalle değil, evi taşınabilir hâle getirmekle ilgisi varmış.",
            "Sorunun arabanın yapım malzemesini değil, keçe çadırın araba üzerine yerleştirilmesinin sağladığı yaşam kolaylığını sorduğunu görmen önemli. Konargöçer toplulukların mevsimlik yer değiştirmeler sırasında evlerini sökmeden hareket edebilmesi hangi imkânla örtüşüyor?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A imiş. Bu arabalı çadır geleneği Asya Hun Devleti Dönemi'nden beri mi görülüyormuş?"},
                {"role": "assistant", "content": "Türkistan bozkırlarındaki konargöçer Türklerde özellikle Asya Hun Devleti Dönemi'nden itibaren araba üzerine keçe çadır yerleştirilerek yapılan evler, yaylak ve kışlak arasında göç ederken evlerini de yanlarında götürebilmelerini sağlamıştır. Diğer şıklar bozkır yaşamının doğasına ve soru odağına uymadığından doğru cevap A şıkkıdır."},
            ],
            "Hem konargöçerliğe uyuyor hem de Pazırık gibi buluntularla destekleniyormuş.",
            "Doğru yanıt A şıkkındaki göç ederken evlerini de yanlarında götürebilmeleridir. Asya Hun Devleti Dönemi'nden itibaren Türkistan'daki konargöçer Türklerde görülen ve keçe çadırın araba üzerine yerleştirilmesiyle oluşturulan ev formu, göç esnasında barınağın taşınabilmesini sağlamıştır.",
        ),
    ],
}
