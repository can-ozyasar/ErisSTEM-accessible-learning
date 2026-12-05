"""Hand-crafted 6-turn calibration scenarios for Batch 6 (questions B6.1..B6.12)."""
from __future__ import annotations

from typing import Any

from . import sc

BATCH_06: dict[str, list[dict[str, Any]]] = {
    "authoring-010": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "2022 yılında dünya genelindeki büyük zorunlu göçlerin arkasında başlıca hangi etkenler veriliyor?",
            "Tarih kaynaklarındaki güncel göç verilerine göre 2022 yılında on milyonlarca insan özellikle bir yanda doğal afetler nedeniyle, çok daha büyük bir çoğunluğu ise (yaklaşık 61,5 milyon kişi) güvenliklerini yitirmelerine yol açan silahlı olaylar ve baskılar nedeniyle yerinden edildi. Bu en büyük göç nedeni hangisi?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Yakın dönemde küresel ekonomi bozulduğu için 2022 göçlerinin birincil sebebi ekonomik krizlerdir diye A'yı işaretledim."},
                {"role": "assistant", "content": "Ekonomik sıkıntıların genel göç hareketlerinde payı elbette vardır; ama 2022 yılına ait güncel göç istatistiğinde 61,5 milyon insanı evinden koparan temel etken geçim sıkıntısından önce doğrudan can güvenliğini tehdit eden durumdu. Doğal afetlerle birlikte listedeki ana zorunlu göç nedeni hangisidir?"},
            ],
            "Can güvenliği deyince 61,5 milyon kişinin göç etmesine yol açan savaş ve şiddet olaylarıymış.",
            "Ekonomik nedenli göçlerle can güvenliğini tehdit eden zorunlu kitlesel göçü yerinde ayırdın. Verilen 2022 bilgisinde bu büyük göç dalgasını doğuran etken hangisi oluyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "İklim anlaşması insanı göç ettirmez, salgınlar da 2022'de kapanmalara yol açsa da kitlesel göç sebebi değildi deyip C ve D'yi eledim."},
                {"role": "assistant", "content": "Salgınların hareketliliği kısıtlayıcı etkisini ve iklim anlaşmalarının neden olmadığını yerinde çıkarmışsın. Kalan şıklar arasında 2022 verilerinde doğal afetlerin yanında en büyük paya (61,5 milyon kişiye) sahip olan somut zorunlu göç sebebi hangisiydi?"},
            ],
            "Savaş ve iç karışıklıklar 60 milyondan fazla insanı yerinden ettiğine göre çatışma ve şiddet öne çıkıyor.",
            "2022 verilerinde 61,5 milyon gibi ezici bir çoğunluğun yerinden edilmesinin ardında geçim ya da iklim anlaşmaları değil, doğrudan can güvenliğini ortadan kaldıran çatışma ve şiddet olayları yatıyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B seçeneğindeki siyasi rejim değişiklikleriyle E seçeneğindeki çatışma ve şiddet arasında kararsız kaldım."},
                {"role": "assistant", "content": "Rejim değişikliği tek başına barışçıl seçimlerle de olabilir ve kitlesel kaçış yaratmayabilir; oysa insanları binlerce kilometre göç yollarına düşüren ve 2022'de 61,5 milyon kişiyi etkileyen somut tehlike bizzat silahlı çarpışmalardır. İkisinden hangisi doğrudan veride geçen temel nedendir?"},
            ],
            "Barışçıl değişim göç doğurmaz ama çatışma ve şiddet doğrudan kaçışa zorluyormuş.",
            "Rejim değişiklikleri her zaman kitlesel bir kaçış yaratmayabilir; insanları yurtlarını terk etmeye mecbur bırakan asıl etken, 2022 rakamlarında doğal afetlerin de önüne geçen fiilî çatışma ve şiddet ortamıdır.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "İklim krizi yüzünden ülkeler iklim anlaşmaları imzaladığı için insanlar yerinden oluyor sandım ve D'yi seçtim."},
                {"role": "assistant", "content": "İklim değişikliği kaynaklı doğal afetler gerçekten göç doğurur ama seçeneklerde 'iklim değişikliğinin kendisi' değil 'iklim değişikliği anlaşmaları' yazıyor; anlaşmalar önlem belgesidir, göç ettiren etken değildir. Doğal afetlerin yanında 2022'de 61,5 milyon insanı yerinden eden asıl neden hangisiydi?"},
            ],
            "Anlaşma kelimesini atlayıp sadece iklim kelimesine aldanmışım; asıl büyük göç nedeni savaş ve şiddetmiş.",
            "İklim değişikliğinin kendisi doğal afetler yoluyla göçe yol açsa da 'iklim değişikliği anlaşmaları' göç ettiren bir etken değil, önlem belgesidir. İfadeyi sonuna kadar okuyunca 2022'nin en baskın zorunlu göç nedeni netleşiyor.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıktı, çatışma ve şiddet. Doğal afetler de 2022'de buna eklenen diğer başlık mıydı?"},
                {"role": "assistant", "content": "2022 yılı göç verilerine göre dünya genelinde 61,5 milyon kişi çatışma ve şiddet, 8,7 milyon kişi ise doğal afetler nedeniyle göç yollarına düşmüştür. İklim anlaşması, rejim değişikliği veya genel ekonomik/salgın başlıkları bu doğrudan verinin yerini tutmadığından doğru cevap E şıkkıdır."},
            ],
            "61,5 milyon çok büyük bir rakammış gerçekten, en baskın neden oymuş.",
            "Doğru yanıt E şıkkındaki çatışma ve şiddettir. 2022 yılı göç verilerine göre dünya genelinde 8,7 milyon kişi doğal afetler nedeniyle yerinden edilirken, 61,5 milyon gibi çok daha büyük bir kesim doğrudan can güvenliğini tehdit eden çatışma ve şiddet nedeniyle göç yollarına düşmüştür.",
        ),
    ],
    "authoring-012": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "At ve katır da yük taşıyabiliyorken ticaret kervanlarında özellikle neden tek bir hayvan yüzyıllar boyunca öne çıktı?",
            "İpek ve Baharat yolları gibi binlerce kilometrelik ticaret hatları geniş bozkırları, dağ geçitlerini ve susuz çölleri aşıyordu. Bu uzun kervan güzergâhlarında günlerce susuz kalabilen, ağır yükü sıcak-soğuk demeden taşıyan ve yüzyıllar boyunca temel kervan aracı olarak kullanılan hayvan hangisiydi?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Türkler atlı kavim olduğu için ticaret yollarında yükü de en hızlı hayvan olan at taşırdı sanıp A şıkkını işaretledim."},
                {"role": "assistant", "content": "At savaşta, haberleşmede ve hızlı ulaşımda vazgeçilmezdi ama kervan ticaretinde mesele hızdan çok aşırı ağır yükle günlerce susuz bozkır ve çölleri aşabilmektir. Asya ve Orta Doğu kervanlarında ağır yük taşıyan asıl hayvan at mıydı?"},
            ],
            "At süvari ve haberleşme içindi, uzun çöl kervanlarının ağır yükünü taşıyan öbürüymüş.",
            "Hız gerektiren savaş ve ulak görevlerinde at öne çıkarken, İpek ve Baharat yollarının susuz çöllerinde ve soğuk bozkırlarında ağır denkleri günlerce taşıyabilen hayvan yüzyıllar boyunca temel kervan aracı olmuştur.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Öküz ve eşek uzun kıtalar arası yola dayanamaz diye D ve E'yi eledim; at ve katırla öbürü arasında kaldım."},
                {"role": "assistant", "content": "Kısa mesafeli tarım ve köy taşımacılığı hayvanlarını yerinde ayıklamışsın. Kalan üçünden İpek Yolu, Kervansaraylar ve Çöl ticareti denince yüzyıllardır ağır denkleri sırtlayan tek simge hayvan hangisi olmuştur?"},
            ],
            "İpek Yolu ve kervansaray deyince akla doğrudan tek ve çift hörgüçlü kervan hayvanı geliyor.",
            "İpek Yolu ve kervansaray mimarisinin gerektirdiği uzun menzil dayanıklılığı, hem sıcak çöle hem bozkır soğuğuna dirençli o hayvanla sağlanıyordu. Kısa mesafe yük hayvanlarının aksine yüzyıllarca ticaret ağlarının yükünü o sırtladı.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B seçeneğindeki katır ile C seçeneği arasında kaldım; dağlık Anadolu'da katır da çok yük taşımaz mıydı?"},
                {"role": "assistant", "content": "Katırın sarp dağ geçitlerinde kullanıldığı doğrudur; ancak İpek ve Baharat yolları gibi büyük kıtalar arası ticaret ağlarında hem ağırlık kapasitesi hem çöl ve bozkır dayanıklılığı nedeniyle yüzyıllar boyunca temel yük taşıma aracı olarak tarih metinlerinde anılan hayvan hangisidir?"},
            ],
            "Genel kıtalar arası ticaret kervanlarında başrolü hep o çöl dayanıklı hayvanı almış.",
            "Katırın yerel dağ geçitlerindeki kullanımını uzun mesafeli kervan ağlarından ayırman doğru bir ölçüt. Geniş çölleri ve soğuk bozkırları ağır yükle günlerce susuz aşabilen, yüzyıllar boyunca ticaret yollarının temel taşıyıcısı sayılan hayvan hangisi oluyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Anadolu'da kağnıları öküz çektiği için yüzyıllar boyunca ticarette yükü öküzler taşırdı deyip D şıkkını seçtim."},
                {"role": "assistant", "content": "Öküz ağır tarım arabası olan kağnılarda ve kısa mesafeli nakliyatta kullanılırdı fakat çok yavaş olduğu ve susuz çöl-bozkır geçemediği için uzun ticaret kervanlarına uygun değildi. Binlerce kilometrelik kervan hatlarında asıl kullanılan yük hayvanı hangisiydi?"},
            ],
            "Kağnı tarım ve yakın nakliyat içindi hakikaten, uzun ticaret kervanları başka hayvanla yürümüş.",
            "Kağnı çeken öküz ağır tarım ve yakın nakliyatta işe yarasa da susuz çöl ve step etaplarını aşamazdı. Kıtalar arası ticaret yollarındaki kervan düzeni çok daha dayanıklı olan o binek ve yük hayvanına dayanıyordu.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm C çıkmış, deve. Hem sıcak çöle hem soğuk Orta Asya bozkırına dayanabildiği içinmiş."},
                {"role": "assistant", "content": "Zorlu iklim ve arazi şartlarına dayanıklılığı sayesinde yüzyıllar boyunca İpek ve Baharat yolu gibi uzun ticaret yollarında kervan yüklerini taşımak için develer kullanılmıştır. At hızlı binek, katır ve öküz-eşek ise daha sınırlı arazi veya kısa mesafe taşımacılığında kullanıldığından doğru cevap C şıkkıdır."},
            ],
            "Tarih kitabında kervan yolları anlatılırken zaten özellikle deve vurgulanıyormuş.",
            "Doğru yanıt C şıkkındaki devedir. Uzun mesafeli kervan yollarında ağır yükleri taşıyıp zorlu çöl ve bozkır şartlarına günlerce dayanabilmesi sayesinde yüzyıllar boyunca ticaret yollarında yük taşımak için develer kullanılmıştır.",
        ),
    ],
    "authoring-014": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Bizans'la savaş sonrası kurulan bu diplomatik ilişkide İstanbul'da tam olarak ne oldu bilmiyorum.",
            "Büyük Selçuklular ile Bizans İmparatorluğu arasındaki ilk büyük çatışmalar sonrasında Bizans imparatoru IX. Konstantin barış istemek üzere girişimde bulundu ve iki taraf arasında elçilik trafiği yürütüldü. İstanbul'da varılan barışta harap caminin onarılıp hutbede Tuğrul Bey'in adının okunmasını sağlayan bu diplomatik adım hangisiydi?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "İstanbul'da büyük bir cami meselesi geçtiği için Tuğrul Bey bizzat İstanbul'a gidip yerleşti sanıp B şıkkını seçtim."},
                {"role": "assistant", "content": "Tuğrul Bey'in bizzat İstanbul'a taşınması o yüzyılda söz konusu değildi; İstanbul Hâlâ Bizans başkentiydi ve Selçuklu ile diplomatik heyetler üzerinden barış görüşülüyordu. Bu barışın diplomatik başlangıcı doğrudan kimin teklifi ve karşılıklı ne gönderilmesiyle kuruldu?"},
            ],
            "Sultan İstanbul'a yerleşmemiş, sadece karşılıklı barış heyetleri gidip gelmiş.",
            "Diplomatik görüşmelerle başkentin ele geçirilmesini birbirinden ayırarak tarihî gerçeği korudun. Barış teklifi etrafında karşılıklı elçi ve heyet trafiğini anlatan ifade hangisi oluyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Cami yıktırılmadı tamir edildi, Abbasi halifesinin adı da hutbeden kaldırılmadı aksine okundu diye A ve C'yi eledim."},
                {"role": "assistant", "content": "Caminin onarılması ve hutbede Abbasi halifesi ile Tuğrul Bey'in adlarının okunması konusunda iki olumsuz şıkkı çok doğru eledin. Kalanlar arasında Tuğrul Bey İstanbul'a yerleşmediğine ve ticaret iptal edilmediğine göre barışın bizzat nasıl kurulduğunu anlatan madde hangisi?"},
            ],
            "İmparatorun barış teklifi için heyet yollayıp karşılığında İstanbul'a heyet gönderilmesi kalıyor.",
            "Caminin yıktırılmayıp tamir edildiğini ve hutbede Abbasi halifesinin adının okunduğunu hatırlayarak ters ifadeleri ayıklaman yerinde. Bu olumlu diplomatik sürecin iki devlet arasında karşılıklı hangi temasla kurulduğunu ifade eden seçenek hangisi oluyor?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneğindeki Abbasi halifesi meselesiyle E seçeneği arasında kaldım; Bizans o sırada halifeyi reddetmemiş miydi?"},
                {"role": "assistant", "content": "Tersine, bu barış antlaşması Selçuklular için büyük bir diplomatik prestij kazanımıdır: Bizans İstanbul'daki eski camiyi onarmayı kabul etmekle kalmamış, o camide Abbasi halifesinin ve Selçuklu sultanı Tuğrul Bey'in adına hutbe okunmasına razı olmuştur. Bu gerçeğe göre barış hangi diplomatik adımla kurulmuştur?"},
            ],
            "Demek ki hutbe kaldırılmamış, tam tersine okunması sağlanmış; heyetlerin gönderilmesi doğru olanmış.",
            "Hutbe konusundaki yönü netleştirince kalan ifadeler arasındaki çelişki ortadan kalktı. Savaş sonrası iki taraf arasında yürütülen diplomatik temas biçimini hangi yargı karşılıyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "İstanbul'da camiyi Emeviler yaptığı için Bizans Sünnî/Abbasi tepkisiyle Emevi camisini yıktırdı diye C'yi seçtim."},
                {"role": "assistant", "content": "Barış sırasında cami zaten geçmiş yıllar içinde harap bir hâle gelmişti; ancak Selçukluların diplomatik talebiyle Bizans o camiyi yıktırmadı, tam tersine onartıp yeniden ibadete açılmasını sağladı. Bu barışı başlatan karşılıklı diplomatik adım hangi seçenekte anlatılıyor?"},
            ],
            "Yıktırılmamış, tam tersine harap vaziyetteki cami barışın parçası olarak tamir ettirilmiş.",
            "Selçuklularla Bizans arasındaki barışta İstanbul'daki harap cami yıktırılmak bir yana tamir ettirilip hutbede Abbasi halifesiyle Tuğrul Bey'in adı okunmuştu. Bu prestij kazanımını başlatan diplomatik adım, karşılıklı barış heyetlerinin gönderilmesiydi.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıktı. Böylece Selçuklu hâkimiyet sembolü de Bizans'ta tanınmış mı oldu?"},
                {"role": "assistant", "content": "Savaş sonrasında Bizans İmparatoru IX. Konstantin barış teklifi için heyet göndermiş, Selçuklu tarafı da karşılık olarak İstanbul'a heyet yollamıştır. Varılan barışla İstanbul'daki harap Arap Camii tamir ettirilip hutbede Abbasi halifesi ile Tuğrul Bey'in adı okunmuştur; diğer dört şık tarihî olguların tersini söylediği için doğru yanıt E şıkkıdır."},
            ],
            "Dördü tamamen ters bilgi verilmiş şıklarmış.",
            "Doğru yanıt E şıkkıdır: Bizans imparatoru barış teklifi için heyet göndermiş ve karşılık olarak İstanbul'a heyet gönderilmiştir. IX. Konstantin'in girişimiyle başlayan bu diplomatik süreç sonucunda İstanbul'daki harap cami onarılmış, hutbede Abbasi halifesi ve Tuğrul Bey'in adı okunmuştur.",
        ),
    ],
    "authoring-017": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "TİKA'nın tam olarak çalışma alanı ve büyüklüğü nedir, yalnızca tek bir sektörde mi çalışıyor?",
            "Türk İşbirliği ve Koordinasyon Ajansı (TİKA), kuruluşundan sonraki 30 yıllık dönemde 170 farklı ülkede eğitimden tarıma, temiz suya erişimden tarihî eser restorasyonuna kadar çok geniş alanlarda 30 binden fazla kalkınma ve iş birliği projesi yürütmüştür. Bu faaliyet kapsamını ve sayıları doğru eşleştiren ifade hangisi?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Sayılar birbirine çok benzediği için 30 ülkede 170 bin proje diye C şıkkını işaretledim."},
                {"role": "assistant", "content": "İki rakam yer değiştirmiş: dünyada 170 kadar ülkeye ulaşılırken 30 binden fazla proje yapıldığını düşünsen hangisi mantıklı gelir? Tek tek ülke başına ortalama binlerce proje düşen 30 ülke mi, yoksa 30 yılda 170 ülkede 30 binden fazla proje yürütülmesi mi?"},
            ],
            "Dünyada 170 ülke olması mantıklı, 30 ve 170 sayılarının yerini yanlış okumuşum!",
            "Coğrafi gerçeklikle sayıları karşılaştırdığında bir seçenekteki ülke ve proje rakamlarının yer değiştirdiği hemen anlaşılıyor. Süre, ülke sayısı ve proje toplamını doğru eşleştiren hangisi?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "TİKA hem okul hem su hem restorasyon yaptığı için A, B, D gibi kısıtlayıcı olanları eledim ama sayılarda kaldım."},
                {"role": "assistant", "content": "İçinde 'yalnızca' ve 'hiç' gibi aşırı sınırlandırmalar bulunan üç seçeneği hemen elemişsin. Kalan iki sayısal şıktan biri dünyada zaten sadece 30 ülkede çalışıldığını iddia edip proje sayısını abartıyor; öbürü ise 30 yıllık sürede ulaşılan geniş ülke coğrafyasını veriyor. Doğru sayı hangisinde?"},
            ],
            "30 yılda 170 ülke ve 30 binden fazla proje olan şık daha tutarlı ve doğru olanmış.",
            "'Yalnızca' ve 'hiç' gibi aşırı daraltmaları eledikten sonra 30 yıl, 170 ülke ve 30 binden fazla proje verilerini doğru yerlerine koyunca tutarlı tablo ortaya çıkıyor. TİKA'nın çok alanlı küresel ölçeği bu sayılarla örtüşüyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "C ile E arasında kaldım; biri 30 ülke 170 bin diyor, öbürü 170 ülke 30 bin diyor."},
                {"role": "assistant", "content": "Kurumun temel küresel tanımında zaman ve coğrafya ayrımını düşünelim: TİKA'nın kuruluşunun üzerinden geçen süre 30 yıldır, ulaştığı küresel ağ ise Orta Asya'dan Afrika'ya, Balkanlar'dan Latin Amerika'ya 170 ülkeyi kapsar. Bu iki sabiti yerine koyduğunda proje sayısı hangisinde kalır?"},
            ],
            "30 olan yıl sayısıymış, 170 olan da ülke sayısıymış; demek doğru cümle son seçenekmiş.",
            "Kuruluş süresinin 30 yıl, faaliyet gösterilen coğrafyanın ise 170 ülke olduğunu netleştirmen rakamların yer değiştirmesini önlüyor; bu noktada konumdan değil sayılardan gitmek daha sağlamdır. Buna göre 30 binden fazla proje bilgisini de doğru biçimde veren yargı hangisi?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "TİKA kültürel miras restorasyonunu Vakıflar Genel Müdürlüğüne bıraktığı için kendi hiç restorasyon yapmaz deyip D'yi seçtim."},
                {"role": "assistant", "content": "Yurt içindeki vakıf eserlerinde Vakıflar Genel Müdürlüğü yetkilidir ama TİKA özellikle yurt dışında Osmanlı ve Türk-İslam kültür mirası başta olmak üzere çok sayıda restorasyon projesi yürütür; çalışma alanı çok geniştir. Bu durumda 'hiç yer vermemiştir' iddiasını bırakırsak TİKA'nın gerçek faaliyet ölçeğini hangi ifade yansıtır?"},
            ],
            "Yurt dışındaki tarihî yapı restorasyonları TİKA'nın en bilinen işlerindenmiş, orada yanılmışım.",
            "TİKA'nın yurt dışında da pek çok tarihî eseri restore ettiğini görmen kısıtlayıcı yargıyı eliyor. Eğitimden tarıma, temiz sudan restorasyona kadar uzanan faaliyetleri 30 yıl, 170 ülke ve 30 binden fazla proje verileriyle doğru birleştiren ifade hangisi oluyor?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıkmış. Eğitim, tarım, su ve restorasyon hepsi bu 30 binden fazla projenin içindeymiş."},
                {"role": "assistant", "content": "Kuruluşunun üzerinden 30 yıl geçen TİKA, bu sürede 170 ülkede eğitimden tarıma, temiz suya erişimden restorasyona kadar pek çok alanda 30 binden fazla proje gerçekleştirmiştir. Diğer şıklarda 'yalnızca/hiç' gibi yanlış sınırlamalar ya da sayısal yer değiştirme bulunduğu için doğru cevap E şıkkıdır."},
            ],
            "Tek alanlı tuzakları görünce sayıları kontrol etmek yetiyormuş.",
            "Doğru yanıt E şıkkıdır: TİKA kuruluşundan bu yana 30 yılda 170 ülkede 30 binden fazla proje gerçekleştirmiştir. Eğitimden tarıma, temiz suya erişimden restorasyona pek çok alanda çalıştığı için tek alana sıkıştıran, restorasyonu yok sayan veya sayıları karıştıran ifadeler yanlıştır.",
        ),
    ],
    "authoring-038": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "İznik çinilerinin Osmanlı dışında dünyadaki yeri ve Avrupalılarla ilişkisi nasıldı?",
            "XVI. yüzyıldan itibaren İznik çinileri o kadar büyük beğeni topladı ki Avrupalılar bu çinileri kendi ülkelerine getirterek pek çok yapıda kullandılar; hatta XIX. yüzyılın ikinci yarısında birçok Avrupalı seramik sanatçısı aynı kaliteyi yakalamak için İznik çinilerini taklit yoluyla üretmeye çalıştı. Bu uluslararası etkiyi hangi seçenek anlatıyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "İznik çinilerinin en parlak döneminin XVI. yüzyıl olduğunu biliyorum; sonrasında gerileyip üretimi tamamen bitti diye E'yi işaretledim."},
                {"role": "assistant", "content": "XVI. yüzyıl İznik çiniciliğinin altın çağıydı ve sonraki yüzyıllarda İznik atölyelerinin gerilediği doğrudur; ancak gelenek sürdü ve 'üretimi XVI. yüzyılda tamamen sona ermiştir' gibi kesin bir kopuş doğru değildir. Bu çinilerin Avrupa sanat dünyasındaki doğrudan yansıması sence nasıl gerçekleşmiştir?"},
            ],
            "Gerileme olması XVI. yüzyılda tamamen sıfırlandığı anlamına gelmiyormuş; aksine Avrupalılar örnek almış.",
            "XVI. yüzyılın altın çağ olması sonraki yüzyıllarda üretimin tamamen bittiği anlamına gelmez; üstelik İznik çinilerinin gördüğü beğeni Avrupa'ya taşınmış ve oradaki seramik ustalarını da taklit etmeye yöneltmişti.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Yalnızca Osmanlı içinde kalmadığı (A) ve XVI. yüzyıldan itibaren bilindiği için XIX. yüzyılda ilk kez başlamadığı (C) kesin; ama B ile D zıt, oradan hangisi doğru çıkar?"},
                {"role": "assistant", "content": "İki kesin yanlışı hızlıca elemişsin. Biri Avrupalı sanatçıların hiç incelemediğini söylerken diğeri tam aksine ilgi gösterip taklit etmeye çalıştıklarını belirtiyor; Metropolitan Museum gibi yabancı müzelere bile giren bu şaheserler için hangisi geçerlidir?"},
            ],
            "Müzelerine kadar girip sanatçılarını etkilediyse kesinlikle büyük ilgi görmüş ve taklit edilmeye çalışılmıştır.",
            "Bu bağlantıyı kurduğunda tablo netleşiyor: Avrupalı sanatçıların ve müzelerin ilgisini çeken İznik çinilerinin yalnızca taklit çabalarına değil, dönem zevkini etkileyen bir üne de ulaştığını hatırlamak yeter; sence bu durum seçeneklere nasıl yansıyor?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneği ile B seçeneği arasında kaldım; Avrupalılar alsa bile çiniler sadece Osmanlı mimarisi için yapılmamış mıydı?"},
                {"role": "assistant", "content": "Başlangıçta cami, saray ve köşkler için üretildikleri elbette doğru; ancak XVI. yüzyıldan itibaren Avrupalılar da İznik çinilerine büyük ilgi duyup bunları kendi ülkelerine getirterek çeşitli alanlarda kullandılar. Bu durumda 'yalnızca Osmanlı sınırları içinde kullanılmıştır' yargısı ayakta kalabilir mi?"},
            ],
            "Yurt dışına götürülüp kullanıldıysa sınır içinde kalmamış demektir.",
            "Yurt dışına götürülüp kullanıldığını gördüğünde Osmanlı sınırlarıyla kısıtlayan yargı kendiliğinden eleniyor; geriye Avrupalıların çinilere duyduğu yoğun ilgiyi ve taklit etme çabasını anlatan tarihî gerçek kalıyor.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Avrupa'da seramik sanayi XIX. yüzyılda geliştiği için İznik çinisi de ilk kez XIX. yüzyılda üretilmiştir diye C şıkkını seçtim."},
                {"role": "assistant", "content": "XIX. yüzyıl ikinci yarısı İznik çinilerinin ilk üretildiği tarih değil, tam tersine Avrupalı seramik sanatçılarının onu taklit yoluyla üretmeye çalıştığı tarihtir; oysa özgün İznik çinilerinin parlak çağı XVI. yüzyıldan itibaren görülmüştü. İki tarihi yerli yerine koyduğunda hangi seçenek doğru kalıyor?"},
            ],
            "XIX. yüzyıl İznik üretiminin değil, Avrupalı taklitçilerin dönemiymiş; karıştırmışım.",
            "XVI. yüzyıldan itibaren Avrupa'ya götürülüp yapılarda kullanılan özgün İznik çinileriyle, XIX. yüzyılın ikinci yarısında Avrupalı seramik sanatçılarının onları taklit etme çabasını kronolojik olarak ayırınca karışıklık ortadan kalkıyor.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B çıkmış. XVI. yüzyıldan beri Avrupa'da bilinip XIX. yüzyılda da sanatçılarca taklit edilmiş demek."},
                {"role": "assistant", "content": "XVI. yüzyıldan itibaren Avrupalıların büyük ilgi gösterdiği İznik çinileri Avrupa ülkelerine götürülüp kullanılmış, XIX. yüzyılın ikinci yarısında da Avrupalı seramik sanatçıları tarafından taklit yoluyla üretilmeye çalışılmıştır. 'Yalnızca Osmanlı sınırları' veya 'hiç incelenmedi' gibi kesin olumsuz ifadeler tarihsel verilerle çeliştiğinden doğru cevap B şıkkıdır."},
            ],
            "Osmanlı sanatının Batı üzerindeki doğrudan etkisini gösteren güzel bir örnekmiş.",
            "Doğru yanıt B şıkkındaki \"Avrupalılar tarafından ilgi görmüş ve taklit edilmeye çalışılmıştır\" ifadesidir. XVI. yüzyıldan itibaren Avrupalılar bu çinilere büyük ilgi gösterip kendi ülkelerine getirtmiş, XIX. yüzyılın ikinci yarısında da birçok Avrupalı seramik sanatçısı İznik çinilerini taklit yoluyla üretmeye çalışmıştır.",
        ),
    ],
    "authoring-039": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Mustafa Kemal'in çocukluğunun geçtiği Makedonya ve Selanik nasıl bir toplumsal yapıya sahipti?",
            "XIX. yüzyıl sonu ve XX. yüzyıl başında Makedonya; Türk, Yunan, Sırp, Ulah, Bulgar ve Arnavutların; Müslüman, Hristiyan ve Musevilerin iç içe yaşadığı bir Osmanlı toprağıydı. Üstelik milliyetçilik akımının etkisiyle bölgede yoğun bir siyasal hareketlilik ve çatışma vardı. Bu çok uluslu yapıyı hangi seçenek yansıtıyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Yunan, Sırp ve Bulgarlar o sırada bağımsızlık peşinde olduğu için Makedonya zaten Osmanlı toprağı olmaktan çıkmıştı sanıp C'yi seçtim."},
                {"role": "assistant", "content": "Sırbistan, Yunanistan ve Bulgaristan'ın ayrılma süreçleri o bölgeyi çok sarstıysa da Mustafa Kemal'in büyüdüğü yıllarda Makedonya ve Selanik Balkan Savaşları'na (1912-1913) kadar hâlâ Osmanlı Devleti'nin sınırı içindeydi. Bölgenin içindeki demografik ve dinî çeşitliliği doğru tarif eden ifade hangisi olur?"},
            ],
            "Selanik ve Makedonya Balkan Savaşları'na kadar Osmanlı toprağıymış; o zaman C yanlış.",
            "Balkan Savaşları öncesinde bölgenin Osmanlı egemenliğinde kaldığını hatırlayarak o yanılgıyı eledin. Makedonya'nın çok milletli ve çok dinli toplumsal yapısını anlatan ifade hangisi oluyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Selanik Osmanlı'nındı (C elendi) ve milliyetçilik isyanlarıyla kaynıyordu diye D ile E'yi de eledim; geriye sadece tek millet-din mi çokluk mu kaldı."},
                {"role": "assistant", "content": "Bölgenin Osmanlı aidiyetini ve milliyetçilik ayaklanmalarını yerinde elemişsin. Kalan iki karşıt seçenekten biri bölgede tek millet ve tek din olduğunu öne sürerken, diğeri Türklerden Arnavutlara, Müslümanlardan Musevi ve Hristiyanlara uzanan karma bir yapıyı anlatıyor; Mustafa Kemal'in yetiştiği ortam hangisiydi?"},
            ],
            "Farklı milletler ve dinler bir aradaydı, tek millet hâkimiyeti söz konusu değildi.",
            "Mustafa Kemal'in yetiştiği Makedonya coğrafyasında Türk, Yunan, Sırp, Ulah, Bulgar ve Arnavutların Müslüman, Hristiyan ve Musevi kimlikleriyle birlikte yaşadığını hatırlaman önemli. Bu demografik gerçek, bölgenin tek tip bir yapı değil çok uluslu ve çok dinli bir toplumsal doku taşıdığını ortaya koyuyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneği ile B seçeneği tam zıt ama Osmanlı yönetimi Türk-Müslüman çoğunluğa dayalı olduğu için acaba A mı kastediliyor diye tereddüt ettim."},
                {"role": "assistant", "content": "Osmanlı yönetim toprağı olması orada tek bir milletin ve tek bir dinin yaşadığı anlamına gelmez; özellikle Makedonya ve Selanik Türk, Yunan, Sırp, Ulah, Bulgar, Arnavut milletlerinin ve Müslüman, Hristiyan, Musevi inançlarının yan yana bulunduğu en kozmopolit coğrafyaydı. Zaten Mustafa Kemal'in dünyaya açık fikirlerinin bu çeşitlilik içinde geliştiğini düşünürsek hangisi doğrudur?"},
            ],
            "Selanik liman kenti olduğu için de çok milletli ve çok dinli bir yapı varmış hakikaten.",
            "Bir bölgenin Osmanlı yönetiminde olması orada tek bir milletin yaşadığı anlamına gelmez; Makedonya ve Selanik, farklı Balkan halklarıyla Müslüman, Hristiyan ve Musevi toplulukların bir arada bulunduğu çok kültürlü bir dokuya sahipti.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Rumeli'de milliyetçilik daha sonradan Balkan Savaşlarıyla başladığı için çocukluk yıllarında hiç ayaklanma ve etki yoktu deyip D ya da E'yi seçtim."},
                {"role": "assistant", "content": "Fransız İhtilali'nden yayılan milliyetçilik akımı XIX. yüzyıl başından beri Balkanlarda etkiliydi ve Mustafa Kemal'in büyüdüğü yıllarda Makedonya tam da komitacıların ayaklandığı, büyük devletlerin paylaşım planları yaptığı en hareketli yerdi. Ayaklanmaları inkâr eden yargılar yerine nüfus yapısını doğru anlatan ifade hangisidir?"},
            ],
            "Milliyetçilik Fransız İhtilali'nden beri Balkanları etkiliyorsa çocukluğunda zaten karışıklık doruktaymış.",
            "Milliyetçilik akımının bölgede yol açtığı hareketliliği hatırlayınca o çelişki giderildi. Mustafa Kemal'in büyüdüğü coğrafyanın çok uluslu ve çok dinli dokusunu hangi yargı yansıtıyor?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B imiş. Ulahlar, Museviler, Bulgarlar, Sırplar, Türkler hep aynı bölgede yaşıyorlarmış."},
                {"role": "assistant", "content": "Mustafa Kemal'in büyüdüğü Makedonya; Türk, Yunan, Sırp, Ulah, Bulgar ve Arnavut milletlerinin Müslüman, Hristiyan ve Musevi kimlikleriyle birlikte yaşadığı, milliyetçilik akımının ve paylaşım planlarının yol açtığı ayaklanmalara sahne olan bir Osmanlı toprağıydı. Bu nedenle doğru yanıt B şıkkıdır."},
            ],
            "Bu çeşitliliği bilmek diğer dört şıkkı aynı anda elemeye yetiyormuş.",
            "Doğru yanıt B şıkkındaki \"Farklı millet ve dinlerden topluluklar bir arada yaşıyordu\" yargısıdır. Mustafa Kemal'in büyüdüğü Makedonya; Türk, Yunan, Sırp, Ulah, Bulgar ve Arnavut milletlerinin Müslüman, Hristiyan ve Musevi kimlikleriyle birlikte yaşadığı, milliyetçilik hareketlerinin etkili olduğu bir Osmanlı toprağıydı.",
        ),
    ],
    "authoring-040": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Atatürk'ün kitap okuma yönteminin ayırt edici özelliği neydi?",
            "Atatürk okuduğu kitaplara pasif kalmaz, önemli gördüğü satırların altını çizer, sayfa kenarlarına kendi eleştirel yorumlarını yazar ve yan boşluklara özel anlamlar yüklediği semboller koyardı. Bu etkileşimli okuma alışkanlığını en iyi karşılayan ifadeye bakabilirsin.",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Sadece önemli gördüğü yerlerin sayfa numaralarını başka deftere not ederdi sanıp B şıkkını işaretledim."},
                {"role": "assistant", "content": "Sayfa numaralarını kaydetmek yerine Atatürk doğrudan okuduğu kitabın üzerinde çalışırdı: satırların altını çizer, sayfa kenarlarına bizzat kendi fikirlerini ve notlarını yazar, özel semboller koyardı. Sadece numara yazmaktan çok daha kapsamlı bu alışkanlığı hangisi anlatıyor?"},
            ],
            "Sayfanın kendisine not alıp işaretleme yapıyormuş, yalnızca numara çıkarmıyormuş.",
            "Kitabın üzerine işlenen değerlendirmelerle kuru sayfa numarası kaydını yerinde ayırdın. Önemli satırları özel sembollerle belirleyip kenarlarına not düşmeyi bir arada anlatan ifade hangisi?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Hiç işaretlemezdi (A), okumadan not alırdı (C) ve tamamını ezberlerdi (D) mantıksız olduğu için üçünü eledim."},
                {"role": "assistant", "content": "Gerçekçi olmayan ve birbiriyle çelişen üç seçeneği tutarlı biçimde dışarıda bıraktın. Kalan ikisi arasında yalnızca sayfa numarası tutmaktan mı yoksa önemli satırları özel sembollerle belirleyip not düşmekten mi söz edilir?"},
            ],
            "Anıtkabir'deki kitaplarından da hatırladığım üzere kendi sembolleriyle çizip kenarlara yorumlar yazıyormuş.",
            "Anıtkabir'deki kitaplarından hatırladığın bu okuma düzeniyle asıl alışkanlığı netleştirdin. Kendi sembolleriyle çizip sayfa kenarlarına yorum yazmayı anlatan ifadeyi şıklar arasında görebilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B seçeneği ile E seçeneği arasında kaldım; ikisinde de not alma geçiyor."},
                {"role": "assistant", "content": "İkisinde de not sözcüğü geçiyor ancak içerik farkı belirgin: biri sadece sayfa numarası kaydetmekten söz ederken diğeri önemli cümlelerin altını çizip üzerine düşünceler yazmayı anlatıyor. Atatürk'ün okuma derinliğine bunlardan hangisi daha uygun düşüyor?"},
            ],
            "'Yalnızca sayfa numarası' çok yüzeysel kalıyor, diğeri gerçekten içeriği işaretlemek ve notlamakmış.",
            "Okunan bir kitaptan yalnızca sayfa numarası kaydetmekle satırların altını çizip sayfa kenarlarına eleştirel notlar düşmeyi ayırman yerinde. Atatürk'ün okuma alışkanlığını bu kapsamlı ve etkileşimli yönüyle ifade eden seçenek hangisi oluyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Zekâsı ve hafızası çok güçlü olduğu için okuduğu kitapların tamamını ezberlerdi deyip D'yi seçtim."},
                {"role": "assistant", "content": "Atatürk'ün güçlü bir belleği vardı ancak tarihî kayıtlar onun kitapları ezberlemek yerine eleştirel okuduğunu gösterir. Benimsediği ya da katılmadığı cümlelerin altını çizer, özel simgeler koyar ve kenarlarına notlar düşerdi. Bu aktif okuma alışkanlığını hangi ifade anlatıyor?"},
            ],
            "Ezberlemek değil, kitabın kenarlarına katıldığı ya da sorguladığı notları yazmakmış asıl özelliği.",
            "Güçlü hafıza her satırı mekanik biçimde ezberlemek demek değildir; Atatürk'ün kütüphanesindeki kitaplar onun metinle tartışarak satır altlarını çizdiğini ve sayfa kenarlarına kendi düşüncelerini not düştüğünü gösterir.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıktı. Soru işareti, çarpı, çizgi gibi farklı işaretlerin özel anlamları da varmış değil mi?"},
                {"role": "assistant", "content": "Atatürk okuduğu kitapların önemli bulduğu yerlerini kendine özgü simgelerle belirler, satır altlarını çizer ve sayfa kenarlarına değerlendirme notları yazardı. Yalnızca sayfa numarası almak, okumadan not tutmak, hiç iz bırakmamak ya da kitabı ezberlemek gerçeği yansıtmadığı için yanıt E oluyor."},
            ],
            "Gerçekten çok sistemli ve eleştirel bir okuma alışkanlığıymış.",
            "Doğru yanıt E şıkkındaki \"Önemli gördüğü yerleri işaretleyip notlar alırdı\" yargısıdır. Atatürk'ün okuduğu kitaplarda önemli satırların altını çizmesi, kendine özgü işaretler koyması ve sayfa kenarlarına notlar düşmesi, okumayı yalnızca yüzeysel bir takip değil aktif bir inceleme süreci olarak yürüttüğünü gösterir.",
        ),
    ],
    "authoring-045": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Lloyd George'un Sevr Antlaşması sırasında Avam Kamarası'nda yaptığı konuşma tam olarak ne anlam taşıyordu?",
            "İstanbul Hükûmeti Ağustos 1920'de Sevr Antlaşması'nı imzalamaya yöneldiğinde İngiltere Başbakanı Lloyd George Avam Kamarası'nda 'Turkey is no more! (Türkiye artık yok!)' diyerek bunu bir müjde gibi duyurdu. Bu sert söz Osmanlı'nın devlet varlığına ilişkin nasıl bir tutumu yansıtmaktadır?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "İngiltere Sevr Antlaşması'nı İstanbul'daki Osmanlı Meclisi kabul etsin diye beklediği için B şıkkını seçtim."},
                {"role": "assistant", "content": "Tam aksine, İstanbul'daki Son Osmanlı Mebusan Meclisi zaten Mart 1920'de basılıp kapatılmıştı ve Lloyd George'un Avam Kamarası'ndaki sözü meclis onayı beklemek değil, 'Türkiye artık yok!' diyerek devletin fiilen bittiğini ilan etmekti. Sevr karşısındaki bu yaklaşım hangi seçenekte yer alıyor?"},
            ],
            "Mebusan Meclisi zaten kapalıymış; 'Türkiye artık yok!' sözü doğrudan siyasi sonunu duyurmakmış.",
            "Son Osmanlı Mebusan Meclisi Mart 1920'de zaten kapatıldığı için Lloyd George'un Avam Kamarası'ndaki sözleri bir onay beklentisini değil, Sevr'le birlikte Türkiye'nin siyasi varlığının sona erdirildiği iddiasını ilan ediyordu.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "İngiltere toprak bütünlüğünü korumak (A), eşit görüşme yapmak (C) ve millî hareketi desteklemek (D) gibi iyi niyetli olamaz diye üçünü eledim."},
                {"role": "assistant", "content": "İngiltere'nin Sevr dönemindeki tutumuna ters düşen olumlu üç seçeneği kusursuz biçimde elemişsin. Kalan iki seçenekten biri hâlâ kapanmış olan meclisin onayını beklemekten, diğeri ise İngiliz parlamentosunda Türk devletinin artık tarihten silindiğinin ilan edilmesinden söz ediyor; hangisi gerçek tutumudur?"},
            ],
            "Sömürgeci ve işgalci çizgideyken meclis onayını beklemek yerine varlığın bittiğini ilan etmiş.",
            "Kalan iki ifadeyi İngiltere'nin izlediği fiilî işgal politikasıyla sınayarak doğru sonuca yaklaştın. Meclis kürsüsünden devletin artık var olmadığını duyuran tutumu hangi yargı yansıtıyor?",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B seçeneği ile E seçeneği arasında kaldım; antlaşmayı imzalayan saltanat şûrası olduğu için meclis konusu kafamı karıştırdı."},
                {"role": "assistant", "content": "Saltanat Şûrası detayı güzel bir hatırlatma; ancak Lloyd George Avam Kamarası'nda hukuki bir onay süreci beklemedi, tam tersine Sevr'in kabulünü duyunca 'Türkiye artık yok!' diyerek Türk siyasi varlığının ortadan kalktığını parlamentosuna müjdeledi. İki şıktan hangisi bu sözün doğrudan karşılığıdır?"},
            ],
            "'Türkiye artık yok!' ifadesi doğrudan siyasi varlığın sona erdiğini duyurmak oluyor.",
            "Saltanat Şûrası'nın imzaya yönelmesi üzerine Avam Kamarası'nda söylenen bu söz, hukuki bir meclis sürecinden çok Türk devletinin artık tarihten silindiğinin İngiliz kamuoyuna duyurulması anlamını taşıyordu.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "İstanbul'da saltanat sürsün diye İstanbul Hükûmetiyle iş birliği yaptıkları için toprak bütünlüğünü koruyorlardı sanıp A'yı seçtim."},
                {"role": "assistant", "content": "Sevr Antlaşması Osmanlı'yı yalnızca küçük bir iç Anadolu şeridine hapsedip Doğu Anadolu, Güneydoğu, Batı Anadolu ve Boğazları paylaşan bir parçalanma belgesiydi; Lloyd George da zaten bunu 'Türkiye artık yok!' diye parlamentosuna duyurdu. Toprak bütünlüğünü koruma iddiası Sevr'le çeliştiğine göre gerçek tutumu hangisi yansıtıyor?"},
            ],
            "Sevr zaten ülkeyi tamamen parçaladığı için toprak bütünlüğünü koruma söz konusu bile değilmiş.",
            "Sevr Antlaşması'nın ülkeyi parçalayan içeriğini hatırlayınca toprak bütünlüğü iddiası kendiliğinden düştü. Başbakanın Avam Kamarasındaki sözünün siyasi varlığın bitişine karşılık geldiğini seçeneklerde nasıl görüyorsun?",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıkmış. 'Turkey is no more!' sözü gerçekten çok sertmiş."},
                {"role": "assistant", "content": "İstanbul Hükûmetinin Sevr Antlaşması'nı imzalamaya karar verdiği sırada İngiltere Başbakanı Lloyd George'un Avam Kamarası'nda 'Turkey is no more! (Türkiye artık yok!)' demesi, Türkiye'nin siyasi varlığının sona erdiğini kendi parlamento ve kamuoyuna duyurduğunu gösterir. Diğer seçenekler İngiliz siyasetinin tam tersini savunduğu için doğru yanıt E şıkkıdır."},
            ],
            "Millî Mücadele de tam bu iddiayı geçersiz kılıp bağımsızlığı kazandırmış oldu.",
            "Doğru yanıt E şıkkındaki Türkiye'nin siyasi varlığının sona erdiğini kamuoyuna duyurduğudur. İstanbul Hükûmeti'nin Sevr Antlaşması'nı imzalamaya yöneldiği sırada Lloyd George'un Avam Kamarası'nda 'Turkey is no more!' demesi, Osmanlı'nın bağımsız devlet varlığının artık ortadan kalktığını kendi parlamentosuna ve kamuoyuna ilan ettiğini gösterir.",
        ),
    ],
    "authoring-069": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "1990'lı yıllarda Türk ekonomisinde büyümeyi geçici de olsa hızlandıran şey neydi, o yıllar hep krizli değil miydi?",
            "1990'lar genel olarak yüksek enflasyon ve borç baskısıyla bilinse de 1980 sonrası liberal adımlarla dünya piyasalarına açılan Türkiye'ye kısa vadeli dış sermaye yani 'sıcak para' girişi hızlandı; bu giriş büyümeyi yukarı çekerken iç borçlanma, terör harcamaları ve istikrarsızlık krizleri büyüttü. Büyümeyi hızlandıran etken bu tabloda hangisidir?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Devlet harcamalar için iç borçlanmaya gidince piyasaya para yayıldı ve büyüdü diye A şıkkını işaretledim."},
                {"role": "assistant", "content": "1990'larda harcamaların iç borçlanmayla karşılanması devletin kaynak yaratma yöntemiydi ama bunun ekonomideki sonucu büyüme hızını artırmak değil, faiz ödemelerini fırlatıp bütçeyi daraltmak oldu. Oysa aynı dönemde ekonomiye dışarıdan giren ve büyümeyi hızlandıran sermaye akışı hangisiydi?"},
            ],
            "Yüksek faizli iç borçlanma bütçeyi sıkıştırmış; büyümeyi artıran etken dışarıdan gelen kısa vadeli sermayeymiş.",
            "Harcamaların iç borçlanmayla karşılanması faiz ödemelerini yükseltip kamu maliyesini daraltırken, 1990'larda ekonomideki geçici büyüme ivmesini besleyen etken dış piyasalardan ülkeye yönelen kısa vadeli sıcak para girişiydi.",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Terör maliyeti, siyasi istikrarsızlık ve yüksek faiz büyümeyi artıramaz diyerek B, C, D'yi eledim."},
                {"role": "assistant", "content": "Ekonomiyi boğan üç olumsuz etkeni çok isabetli elemişsin. Kalan iç borçlanma ile diğer finansal akış arasında hangisi iç bütçe açığını büyütüp faizleri yükseltti, hangisi dışarıdan piyasaya para sokarak büyüme hızını artırdı?"},
            ],
            "İç borçlanma faiz yükünü artırıyordu, dışarıdan sağlanan sıcak para girişi büyümeyi hızlandırıyordu.",
            "Bütçe ve faiz yükü yaratan etkenlerle ekonomik büyümeyi hızlandıran kaynağı net biçimde ayırdın. 1990'lardaki bu ivmeyi dış sermaye akışına bağlayan ifadeyi şıklarda doğrulayabilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneği ile E seçeneği arasında kaldım; ikisi de 1990'lar finansman politikası değil mi?"},
                {"role": "assistant", "content": "İkisi de 1990'ların ekonomik tablosunda yan yana yer aldı ama etkileri zıttı: 1980'lerden sonra dünya piyasalarına açılan ekonomi politikalarıyla ülkeye akan kısa vadeli dış sermaye büyüme hızını artırırken, harcamaların iç borçlanmayla karşılanması faiz ödemelerini yükseltip yük oluşturdu. Sorunun aradığı büyümeyi hızlandıran etken hangisidir?"},
            ],
            "A şıkkı faiz ödemesini yükselten olumsuz sonuç doğuruyormuş, büyümeyi artıran doğrudan E'ymiş.",
            "Harcamaların iç borçlanmayla karşılanmasının faiz ödemelerini yükselterek bütçe baskısı yarattığını görmen iki mali etkeni birbirinden ayırıyor. 1980 sonrası liberalleşme ortamında dış piyasalardan yönelerek 1990'larda büyüme hızını yukarı çeken etken bu durumda hangisi oluyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Terörle mücadelede güvenlik harcamaları ve savunma yatırımı arttığı için ekonomi de buna bağlı büyüdü deyip B'yi seçtim."},
                {"role": "assistant", "content": "Savunma harcamalarının artması bütçede üretken yatırım yerine acil kaynak ihtiyacını büyüttü ve iç borçlanmayla birleşerek faiz yükünü ağırlaştırdı; yani büyüme motoru değil, mali zorluk nedeniydi. Oysa 1990'larda liberalleşme politikalarıyla dış piyasadan ülkeye akıp büyüme hızını artıran sermaye hareketi hangisiydi?"},
            ],
            "Terör harcaması kamu maliyesini zorlamış, büyüme dışarıdan gelen kısa vadeli sermayeyle olmuş.",
            "Güvenlik ve terör harcamaları üretken yatırımlar yerine bütçe yükünü artıran kalemler arasındaydı; buna karşılık dış piyasalara açılma politikasıyla sağlanan kısa vadeli sermaye akışı 1990'lardaki büyüme hızını yukarı çekmişti.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıktı, sağlanan sıcak para girişi. Diğer dört madde hep faizi yükselten ve krize götüren sorunlarmış demek ki."},
                {"role": "assistant", "content": "1980 sonrası liberal adımlarla dış piyasalara açılan Türkiye'de 1990'larda izlenen ekonomi politikalarıyla sağlanan sıcak para girişi büyüme hızını artırdı. Buna karşılık harcamaların iç borçlanmayla karşılanması ve terörle mücadele ihtiyacı faiz ödemelerini yükseltti, siyasi istikrarsızlıklar da krizlere yol açtı; bu nedenle doğru cevap E şıkkıdır."},
            ],
            "1990'ların hem hızlı büyüme hem de kırılgan kriz döngüsü bu şekilde oluşmuş.",
            "Doğru yanıt E şıkkındaki sağlanan sıcak para girişidir. 1980 sonrası liberal adımlarla dünya piyasalarına açılan Türkiye'de 1990'larda izlenen politikalarla gelen sıcak para büyüme hızını artırırken; iç borçlanma, terör harcamaları ve siyasi istikrarsızlıklar faiz yükünü yükseltip ekonomik krizlere yol açmıştır.",
        ),
    ],
    "authoring-071": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "6 Şubat 2023'teki iki büyük Kahramanmaraş depreminin tam merkez üsleri olan iki ilçeyi hatırlayamıyorum.",
            "6 Şubat 2023'te dokuz saat arayla gerçekleşip on bir ilde ağır yıkıma yol açan iki büyük depremin ilki sabaha karşı Kahramanmaraş'ın güneydoğusundaki ilçede, öğle saatlerindeki ikinci büyük deprem ise kuzeydeki büyük ilçede meydana geldi. Bu iki merkez üssü ilçeyi hangi seçenek eşleştiriyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Depremde Kahramanmaraş şehir merkezi çok yıkıldığı için Onikişubat ile Dulkadiroğlu'dur diye B'yi seçtim."},
                {"role": "assistant", "content": "Onikişubat ve Dulkadiroğlu Kahramanmaraş'ın merkez ilçeleridir ve elbette ağır yıkım yaşadılar; ama burada afetten etkilenen merkez ilçeler değil, depremlerin sismik merkez üsleri olan iki ilçe soruluyor. İlk depremin ve dokuz saat sonraki ikinci depremin odağındaki ilçeler hangileriydi?"},
            ],
            "Onikişubat ve Dulkadiroğlu şehir merkezindeki ilçelermiş, merkez üsler başka iki ilçeymiş.",
            "Onikişubat ve Dulkadiroğlu'nun Kahramanmaraş'ın merkez ilçeleri olduğunu ayırman karışıklığı gideriyor. Yıkımın merkez ilçelerde de ağır yaşanmasına karşın 6 Şubat 2023'teki iki büyük depremin sismik merkez üsleri olarak kayda geçen iki ilçe sence hangileridir?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "İlk büyük depremin Pazarcık merkezli olduğunu çok net hatırlıyorum ama ikincisi Göksun muydu Elbistan mıydı orada emin olamadım; seçeneklerde zaten Pazarcık tek yerde var gerçi."},
                {"role": "assistant", "content": "İlk depremin merkez üssünü kesin bilmen zaten bütün düğümü çözmüş: dokuz saat sonra gerçekleşen ikinci büyük sarsıntının odağı da Pazarcık'ın kuzeyindeki bir ilçeydi. İlkini doğru koyduğuna göre seçeneklerdeki tek uygun çift hangisidir?"},
            ],
            "Pazarcık'ın yanındaki ikinci deprem merkezi Elbistan'dı zaten, ikisi birlikte verilmiş.",
            "İlk sarsıntının merkez üssünü sağlam bildiğin için ikinci merkezle olan eşleşmeyi kendin doğruladın. 6 Şubat 2023 depremlerinin iki merkezini birlikte sunan seçeneğe yönelebilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Türkoğlu ve Afşin de depremde çok anıldığı için A seçeneği ile D seçeneği arasında kararsız kaldım."},
                {"role": "assistant", "content": "Türkoğlu ve Afşin depremden ağır etkilenen diğer Kahramanmaraş ilçeleridir; ancak 6 Şubat sabahı saat 04.17'deki 7,7 büyüklüğündeki depremle öğlen 13.24'teki 7,6 büyüklüğündeki ikinci büyük depremin merkez üssü olarak resmî kayıtlara giren iki ilçe başka bir çiftte yer alır. Afet haberlerinden hatırladığın o iki merkez üssü adı hangisi?"},
            ],
            "Sabahki 7,7 ile öğlenki 7,6'nın adları hep Pazarcık ve Elbistan olarak anılıyordu.",
            "Türkoğlu ve Afşin depremden ağır etkilenen çevre ilçeler arasında yer alsa da 6 Şubat 2023'teki iki ana kırılmanın resmî merkez üsleri Pazarcık ile Elbistan olarak kayıtlara geçmişti.",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Büyük artçılar Göksun tarafına kaydığı için merkez üsler Göksun ve Andırın sayılmıştır diye C'yi işaretledim."},
                {"role": "assistant", "content": "Artçı sarsıntıların Göksun çevresinde yoğunlaştığı doğrudur ama soru artçı kümesini değil, 6 Şubat 2023'teki iki ana depremin merkez üslerini soruyor. Türkiye tarihinin en ağır afetlerinden birini başlatan o iki ana kırılmanın yaşandığı ilçeler hangileriydi?"},
            ],
            "Göksun sonraki artçılarla duyulmuştu doğru, iki ana depremin merkez üsleri Pazarcık ile Elbistanmış.",
            "Artçı sarsıntıların görüldüğü ilçelerle iki ana depremin merkez üslerini birbirinden ayırdın. On bir ili etkileyen bu iki merkezi bir arada veren çifti belirleyebilirsin.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm D çıktı, Pazarcık ile Elbistan. On bir ili etkileyen büyük seferberlik de hemen ardından başladı değil mi?"},
                {"role": "assistant", "content": "6 Şubat 2023'te meydana gelen ve on bir ilde büyük yıkıma yol açan iki büyük depremin merkez üsleri Kahramanmaraş'ın Pazarcık ile Elbistan ilçeleridir; ardından tüm yurtta büyük bir yardım seferberliği başlatılmıştır. Diğer dört çift Merkez veya çevre ilçeleri içerdiğinden doğru cevap D şıkkıdır."},
            ],
            "Yakın tarih bilgisi olarak iki ilçeyi ve on bir ili aklımda tutacağım.",
            "Doğru yanıt D şıkkındaki Pazarcık ile Elbistan'dır. 6 Şubat 2023'te meydana gelen ve on bir ilde büyük yıkıma yol açarak tüm yurtta yardım seferberliği başlatan iki büyük depremin merkez üsleri Kahramanmaraş'ın Pazarcık ve Elbistan ilçeleridir.",
        ),
    ],
    "authoring-072": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Kronoloji sadece olayların yılını ezberlemek değilse tarih çalışmasında tam olarak ne işe yarıyor?",
            "Kronoloji, geçmiş olayların önce-sonra ilişkisi içinde ölçülebilir zamansal bir sıraya dizilmesidir; ancak yalnızca tarih listelemekten ibaret değildir. Bir olayın hangisinin ardından geldiğini görmeden sebep-sonuç, değişim ve süreklilik kurulamayacağı için kronoloji olaylar arasında sağlam bir bağlantı kurar; bu bütüncül işlevi hangi seçenek ifade ediyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Kronoloji olayların neden önce veya sonra olduğunu araştırdığı için yalnızca sebep boyutunu ortaya koyar diye C'yi seçtim."},
                {"role": "assistant", "content": "Kronolojinin sebep-sonuç ilişkisi kurmaya yardım ettiği kesinlikle doğrudur ama şıktaki 'yalnızca sebep boyutunu ortaya koymak' kısıtlamasına dikkat et: olayları zaman sırasına dizmek sadece sebepleri mi gösterir yoksa sebeple birlikte sonucu, değişimi ve sürekliliği kapsayan bütüncül bir bağ mı kurar?"},
            ],
            "'Yalnızca sebep' kısmı eksikmiş; öncelik-sonralık sırası tüm olaylar arasında genel bir köprü kuruyormuş.",
            "'Yalnızca' sınırlandırmasının neden eksik kaldığını fark ederek kronolojinin bütünleyici rolüne geçtin. Olaylar arasındaki sebep, sonuç ve süreklilik bağını kuran ifadeyi nasıl değerlendirirsin?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Rastgele sıralamak (B) ve değişim-sürekliliği dışlamak (E) kronolojinin tam zıddı diye eledim; yalnızca başlangıç-bitiş tarihi sınırlamak (A) da eksik kaldı."},
                {"role": "assistant", "content": "Zıt ifadeleri ve 'yalnızca' daraltmalarını ustaca temizlemişsin. Kalan iki şık içinde biri kronolojiyi yalnız sebep aramaya indirgerken öbürü olayların öncelik-sonralığına göre dizilerek aralarında sağlam bir bağ kurulmasını anlatıyor; hangisi kronolojinin gerçek işlevidir?"},
            ],
            "Öncelik-sonralık sırasıyla olaylar arasında köprü kurmak sebep, sonuç ve değişimi birlikte görmeyi sağlıyor.",
            "Rastgele sıralamayı ya da kronolojiyi yalnızca başlangıç-bitiş tarihiyle daraltan ifadeleri dışarıda bırakınca, olayları öncelik-sonralık sırasıyla birbirine bağlayıp sebep, sonuç, değişim ve sürekliliği görünür kılan tanım öne çıkıyor.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A seçeneği ile D seçeneği arasında kaldım; zaten tarih çalışmalarında başlangıç ve bitiş tarihi koymak kronoloji değil mi?"},
                {"role": "assistant", "content": "Başlangıç ve bitiş tarihleri belirlemek kronolojinin ilk basamağıdır ama tarih bilimi kronolojiyi 'olayları yalnız başlangıç-bitişle sınırlamak' için değil, bunları öncelik-sonralık sırasına koyup sebep, sonuç, değişim ve sürekliliği anlayacak sağlam bir köprü kurmak için kullanır. Hangisi daha doğru bir işlev tanımıdır?"},
            ],
            "Tarih koymak amaç değil, olaylar arasında sebep-sonuç köprüsü kurmanın aracıymış.",
            "Tarih belirlemenin tek başına amaç olmadığını, olayları anlamaya yarayan bir araç olduğunu gördün. Öncelik ve sonralık sırasıyla kurulan bu bağlantıyı hangi yargı karşılıyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Kronoloji sadece tarihleri sıraladığı için değişim ve süreklilik analizi tarih felsefesine girer deyip E'yi seçtim."},
                {"role": "assistant", "content": "Kronolojiyi sıradan bir yıl cetveli gibi düşünürsen öyle sanabilirsin ama tarih yöntemine göre kronoloji 'olayların bir sıraya dizilmesinden daha kapsamlı bir eylemdir ve sebep, sonuç, değişim ile sürekliliği anlamayı gerektirir'. Bu durumda değişim ve sürekliliği dışlayan ifadeler yerine kronolojinin bütüncül işlevi hangisidir?"},
            ],
            "Değişim ve sürekliliği anlamadan kuru sıra dizmek kronolojinin bilimsel işlevi olmuyormuş.",
            "Kronoloji yalnızca yılları alt alta sıralayan bir cetvel değildir; olaylar arasında öncelik-sonralık düzeni kurarak değişim, süreklilik ve nedensellik bağlarının kavranmasını sağlayan bütüncül bir köprü görevi görür.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm D çıktı. 'Sadece sıraya dizmeden daha kapsamlı' olma fikri çok mantıklıymış."},
                {"role": "assistant", "content": "Kronoloji; tarihsel olayları öncelik-sonralık ilişkisine göre düzenli bir sıraya koyarak aralarında sağlam bir köprü kurar ve bu sayede olayların sebep, sonuç, değişim ve süreklilik boyutlarının anlaşılmasını sağlar. Rastgele sıralama veya 'yalnızca' başlangıç-bitiş ya da sebep kısıtlamaları eksik olduğundan doğru cevap D şıkkıdır."},
            ],
            "Dört şık hep aşırı sınırlayıcı ya da zıt ifadeler kurmuş zaten.",
            "Doğru yanıt D şıkkındaki olayların öncelik-sonralığına göre sıralanmasıyla aralarında sağlam bir köprü kurmaktır. Kronoloji yalnızca tarihleri alt alta sıralamak ya da başlangıç-bitişle sınırlamak değildir; olayları zamansal sıraya dizerek sebep, sonuç, değişim ve süreklilik ilişkilerinin kavranmasını sağlayan temel bağlantıyı kurar.",
        ),
    ],
    "authoring-091": [
        sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Osmanlı'nın Rumeli'ye uyguladığı iskân politikası yalnızca asker yerleştirmekle mi sınırlıydı?",
            "Osmanlı Devleti fethettiği Rumeli topraklarını kalıcı yurt hâline getirmek için Anadolu'dan aileleri, köylüleri ve konargöçerleri sistemli biçimde oralara yerleştirdi. Yeni yerleşen bu aileler sadece güvenlik için değil, verimli arazileri ekip biçerek bölgeyi ekonomik açıdan canlandırmak için gönderiliyordu; bu durumu hangi ifade yansıtıyor?",
        ),
        sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Fetih bölgeleri sınır hattı olduğu için iskân edilenler yalnızca askerî görevle gitmiştir sanıp A şıkkını işaretledim."},
                {"role": "assistant", "content": "Sınır güvenliğine katkı sağlamaları iskânın sonuçlarından biridir ama Osmanlı buralara tek başına bekâr askerler değil, Anadolu'nun Saruhanlı gibi köylerinden çiftçi ailelerini çoluk çocuklarıyla birlikte yerleştiriyordu. Çiftçi ailelerin 'burası da bizim oralar gibi bereketli' diyerek yeni bölgede üstlendiği asıl sivil işlev neydi?"},
            ],
            "Çiftçi aileleriyle gittiklerine göre yalnızca asker değilmiş, bereketli topraklarda tarım yapmaya da odaklanmışlar.",
            "Rumeli'ye yalnızca asker değil Anadolu'dan çiftçi ailelerin gönderildiğini fark etmen önemli. Anlatıcının geldiği yer gibi buranın da bereketli topraklara sahip olduğunu söylemesi, yerleştirilen nüfusun yeni bölgede hangi ekonomik faaliyete yöneldiğini gösteriyor?",
        ),
        sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Anadolu'nun tamamen boş bırakılmadığını (B) ve bu işlemin devlet politikasıyla yapıldığı için sadece gönüllülük olmadığını (C) eledim."},
                {"role": "assistant", "content": "İskânın devlet planıyla ve Anadolu'yu çökertmeden dengeli yürütüldüğünü yerinde çıkarmışsın. Kalan şıklarda yerli halkla hiç ilişki kurmama düşüncesi de yüzyıllar süren bir arada yaşamla çelişir; peki aileleriyle Rumeli'ye yerleşen bu nüfus yeni toprakları nasıl değerlendirdi?"},
            ],
            "Oradaki verimli toprakları işleyip tarımsal üretimi canlandırmışlar.",
            "Anlatıcının ailesiyle iskân edilmesini ve bölgenin bereketli topraklarına vurgu yapmasını yerinde bağladın. Yeni yerleşim yerindeki tarımsal imkânların değerlendirilmesini anlatan ifadeyi şıklar arasında görebilirsin.",
        ),
        sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "C seçeneği ile E seçeneği arasında kaldım; insanlar yeni verimli topraklara kendi rızasıyla da gitmiş olamaz mı?"},
                {"role": "assistant", "content": "Yeni toprakların bereketi elbette yerleşenlere bir imkân sunuyordu ama dikkat edersen yalnız gönüllülükten söz eden ifade Osmanlı Devleti'nin bilinçli ve planlı iskân politikasını yok sayıyor. Buna karşılık aileleriyle gidip bereketli toprakları işleyenlerin yaptığı somut ekonomik faaliyet hangisinde doğru anlatılıyor?"},
            ],
            "'Yalnızca kendi istekleriyle' devletin planlı iskânını dışarıda bıraktığı için yanlışmış, doğrusu tarımsal üretimmiş.",
            "'Yalnızca kendi istekleriyle' ifadesinin Osmanlı'nın planlı iskân politikasını dışarıda bıraktığını görmen belirleyici bir adım. Anadolu'dan aileleriyle birlikte Rumeli'ye iskân edilen toplulukların yerleştiği yeni yerin bereketli topraklarını nasıl değerlendirdiği hangi seçenekte doğru anlatılıyor?",
        ),
        sc(
            "yanlis_gerekce",
            "guided_retry",
            [
                {"role": "user", "content": "Farklı din ve kültürlerden oldukları için yerleştirilen aileler yerli halkla hiçbir ilişki kurmamıştır diye D'yi seçtim."},
                {"role": "assistant", "content": "Tarihî kaynaklar iskân edilen Türk nüfusun yerleştiği köylerde yerli halkla komşuluk, ticaret ve tarım hayatı içinde etkileşime girdiğini, ayrıca devletin 'hiç ilişki kurmama' gibi bir tecrit duvarı kurmadığını gösterir. Asıl vurgulanan ise ailece gelenlerin yeni yurtlarındaki bereketli toprakları nasıl değerlendirdiğidir; bu noktada hangi ifade öne çıkıyor?"},
            ],
            "Yeni yerde tarım ve komşuluk yapıyorlarsa hiç ilişki kurmadılar demek gerçekçi değilmiş.",
            "Rumeli'ye iskân edilen aileler yerli halktan kopuk bir tecrit içinde yaşamadığı gibi, devletin planlı yerleştirme politikasıyla yeni yurtlarındaki bereketli arazileri işleyerek tarımsal üretimi canlandırmıştı.",
        ),
        sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm E çıktı, Rumeli'ye yerleştirilenlerin yeni bölgenin tarımsal imkânlarını değerlendirmesi."},
                {"role": "assistant", "content": "Osmanlı iskân politikasında Anadolu'nun çeşitli bölgelerinden aileleriyle birlikte Rumeli'ye yerleştirilen nüfus, ilk baştaki uyum zorluklarını aştıktan sonra yerleştiği bölgenin bereketli topraklarında tarımsal üretimi değerlendirmiştir. 'Yalnızca askerî', 'Anadolu tamamen boşaldı', 'yalnızca kendi isteği' veya 'hiç ilişki kurmadı' gibi ifadeler gerçeğe uymadığından doğru cevap E şıkkıdır."},
            ],
            "Devletin hem yurtlaştırma hem üretimi artırma amacı bir aradaymış böylece.",
            "Doğru yanıt E şıkkındaki \"Rumeli'ye yerleştirilenler yeni bölgenin tarımsal imkânlarını değerlendirmiştir\" yargısıdır. Anadolu'dan aileleriyle iskân edilen nüfusun yeni yerleşim yerini 'bizim oralar gibi bereketli topraklara sahip' sözleriyle anlatması, devletin planlı iskânıyla bölgede tarımsal üretimin sürdürüldüğünü gösterir.",
        ),
    ],
}
