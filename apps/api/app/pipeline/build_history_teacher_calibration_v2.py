"""Author and contract-validate the 12-question multi-turn scenario calibration v2 set."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

from app.tutor_prompting import socra_gate_check

SCHEMA = "eristem-history-tutor-scenario-calibration-v2"

FORBIDDEN_OPENERS_RE = re.compile(
    r"^\s*(?:aynen|evet|iyi yakaladın|tam da|tam öyle|tam bu|harika|süper|bravo|kesinlikle|tebrikler|çok güzel|güzel bir|güzel yakaladın|doğru yakaladın|ayrıntıyı doğru yakaladın)\b",
    re.IGNORECASE,
)
SOURCE_LEAK_RE = re.compile(
    r"\bkaynakta\b|\bkaynak metn|\bbilgi kutusu\b|\bverilen bilgi\b|\btabloda\b|\bharitada\b|\bgörselde\b",
    re.IGNORECASE,
)
BULLET_OR_LIST_RE = re.compile(r"(?:^|\n)\s*(?:[-•*]|\d+[.)])\s+")
ANSWER_LETTER_LEAK_RE = re.compile(
    r"\b(?:[A-E]\s+şıkkı(?:nı|na|nda|dır|dir)?|doğru\s+(?:cevap|yanıt|şık)\s+[A-E])\b",
    re.IGNORECASE,
)

EXTRA_EVIDENCE: dict[str, list[dict[str, Any]]] = {
    "licensed-c967d5b75aeb46545e47": [
        {
            "source_checksum": "f1b0995fe41a492892e0b071d3e7650384f45f558590b7f592fd79c2aad23c39",
            "page": 150,
            "bbox": [41.65, 422.22, 267.04, 447.95],
            "source_id": "ayt-konu-ozetleri.pdf",
            "source_kind": "meb_summary",
            "quote": "Sened-i İttifak’la devrin siyasi aktörleri olan âyanlar, mevcut kazanımlarını iktidar karşısında garanti altına almıştır. Sened-i İttifak, her ne kadar uygulanamamış bir belge olsa da hukuki bakımdan padişahın yetkilerini kısıtlamış ve mutlak otoritesini sınırlandırmıştır.",
            "role": "context",
        }
    ],
    "licensed-bf12eee57d878427fc25": [
        {
            "source_checksum": "64a392e28af85a936003f25840a7a792ab006ef648ebea7ba34931b9e1421847",
            "page": 108,
            "bbox": [56.69, 413.02, 290.24, 468.77],
            "source_id": "inkilap-12-aday-eba.pdf",
            "source_kind": "meb_textbook",
            "quote": "Kalkınma sürecinde kamu yararının söz konusu olduğu alanlarda şartlara göre bireysel girişimin yanı sıra devlete de görev yükleyen Atatürkçü devletçilik ilkesi, karma ekonomiyi benimsemiştir.",
            "role": "context",
        }
    ],
    "licensed-904716d3400e348007ea": [
        {
            "source_checksum": "64a392e28af85a936003f25840a7a792ab006ef648ebea7ba34931b9e1421847",
            "page": 84,
            "bbox": [56.69, 156.0, 498.0, 220.0],
            "source_id": "inkilap-12-aday-eba.pdf",
            "source_kind": "meb_textbook",
            "quote": "Mevcut kuvvetleri daha disiplinli hâle getirmek için Batı Anadolu’daki milis kuvvetler birleştirildi ve yeni birliğin başına Ali Fuat Paşa getirildi.",
            "role": "context",
        }
    ],
    "licensed-7fa53c36f78d55710342": [
        {
            "source_checksum": "64a392e28af85a936003f25840a7a792ab006ef648ebea7ba34931b9e1421847",
            "page": 106,
            "bbox": [57.06, 221.79, 498.16, 277.67],
            "source_id": "inkilap-12-aday-eba.pdf",
            "source_kind": "meb_textbook",
            "quote": "Farklı ihtiyaçlardan doğan ilkelerden cumhuriyetçilik ve laiklik, siyasi; devletçilik, ekonomik; inkılapçılık, milliyetçilik ve halkçılık ise sosyal alanla ilişkilidir.",
            "role": "context",
        },
        {
            "source_checksum": "64a392e28af85a936003f25840a7a792ab006ef648ebea7ba34931b9e1421847",
            "page": 108,
            "bbox": [56.69, 413.02, 290.24, 468.77],
            "source_id": "inkilap-12-aday-eba.pdf",
            "source_kind": "meb_textbook",
            "quote": "Kalkınma sürecinde kamu yararının söz konusu olduğu alanlarda şartlara göre bireysel girişimin yanı sıra devlete de görev yükleyen Atatürkçü devletçilik ilkesi, karma ekonomiyi benimsemiştir.",
            "role": "context",
        },
    ],
}

# Forbidden literal answer phrases when guided_retry (answer_visible=False) is active
FORBIDDEN_GUIDED_PHRASES: dict[str, tuple[str, ...]] = {
    "licensed-c967d5b75aeb46545e47": ("ii ve iii", "sened-i ittifak milliyetçilikle ilgili değildir"),
    "licensed-8c05d41746ed7dee4f2e": ("yalnız iii", "yönetim vurgusu üçüncü", "yönetim vurgusu milletin kararında"),
    "licensed-ef48f852c33f23a043f5": ("i, ii ve iii", "üçü de kanıt", "hepsi doğru"),
    "licensed-f539b31aa75fce44dedb": ("yalnızca doğu illerinin", "son şık doğru cevap", "e şıkkı"),
    "licensed-bf12eee57d878427fc25": ("ekonomi alanında devletçi politikalar benimsendi", "devletçilik cevabıdır"),
    "licensed-dd10c2f98e3c0c1dbe19": ("manda ve himayenin reddedilmesi değildir", "manda ve himaye sonraki kongrelerde reddedildi"),
    "licensed-093cb03f89af2e0d9392": ("londra konferansı siyasi sonuçtur", "londra konferansı cevabı"),
    "authoring-019": ("karizmatik bir bey durumuna getirmesi", "son şık"),
    "authoring-057": ("meclisin toplumun her kesiminden ve farklı düşüncelere sahip milletvekillerinden oluşması",),
    "licensed-904716d3400e348007ea": ("ali fuat cebesoy getirildi", "doğru isim ali fuat"),
    "licensed-7fa53c36f78d55710342": ("milliyetçilikle ilişkilidir", "kabotaj kanunu yanlış eşleştirme"),
    "licensed-6128c999fed9ed73769a": ("gulâm sistemi sonraki", "gulam sistemi islam devletlerinde", "gulâm sistemi uygulanmıştır"),
}


def _sc(
    situation: str,
    response_mode: str,
    history: list[dict[str, str]],
    learner_message: str,
    teacher_target: str,
) -> dict[str, Any]:
    answer_visible = response_mode == "direct_explanation"
    return {
        "scenario_situation": situation,
        "response_mode": response_mode,
        "answer_visible": answer_visible,
        "source_opened_by_student": answer_visible,
        "history": history,
        "learner_message": learner_message,
        "teacher_target": teacher_target,
    }


SCENARIOS: dict[str, list[dict[str, Any]]] = {
    "licensed-c967d5b75aeb46545e47": [
        _sc(
            "kavrami_bilmeme",
            "guided_retry",
            [
                {"role": "user", "content": "Tanzimat ile Islahat'ı duymuştum ama Sened-i İttifak tam olarak neydi, hatırlayamadım."},
                {"role": "assistant", "content": "Sened-i İttifak, II. Mahmud döneminde merkezî yönetim ile taşradaki güçlü ayanlar arasında imzalanan ve ayanların kazanımlarını güvenceye alan bir sözleşme. Şimdi sorunun başında sözü edilen Fransız İhtilali kaynaklı isyanları düşün; bu sözleşme sence hangi taraflar arasındaki dengeyi kuruyor?"},
            ],
            "Padişahla ayanlar arasındaki güç dengesini düzenliyor gibi; halk veya farklı azınlık grupları için değil sanki.",
            "Sözleşmenin muhatabı doğrudan taşra ayanları olduğu için temel ayrımı yakaladın. Şimdi diğer iki fermanın hangi toplumsal kesimleri devlete bağlı tutmayı hedeflediğine bak ve üç öncülü bu muhatap farkına göre yeniden tart.",
        ),
        _sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Üçü de 19. yüzyılda devleti kurtarmak için atılmış adımlar değil mi? Hepsini aynı amaçta saydım."},
                {"role": "assistant", "content": "Devleti ayakta tutma kaygısı genel bir çerçeve, ama soru özellikle milliyetçiliğin çıkardığı ayrılıkçı isyanları azaltmayı soruyor. Bu açıdan baktığında ayanlarla yapılan bir anlaşma ile farklı din ve ırktaki tebaayı kapsayan fermanlar aynı amaca mı hizmet eder?"},
            ],
            "Haklısın ama sonuçta hepsi dağılmayı önlemeye çalışmıyor mu, I'i tamamen dışarıda bırakmak içime sinmedi.",
            "Dağılmayı önleme hedefi geniş bir başlık; soruda ise özellikle milliyetçilik dalgasının doğurduğu çok uluslu ayaklanmalar ölçüt alınmış. I. öncüldeki belgenin kimin yetkisini sınırlayıp kime güvence verdiğini hatırlayıp sadece bu ölçüte uyanları ayırmayı dene.",
        ),
        _sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Tanzimat ve Islahat bütün tebaayı tek çatı altında toplamaya çalışıyor, o ikisi kesin mantıklı geldi."},
                {"role": "assistant", "content": "İki fermanı Osmanlı vatandaşlığı fikriyle bağlaman yerinde; şimdi geriye kalan I. öncülü sınayalım. Sened-i İttifak sence din veya etnik köken ayrılıklarını yatıştırmak için mi ortaya çıktı?"},
            ],
            "Tam emin olamadım, belki ayanlar da farklı bölgelerden geliyordur diye düşündüm.",
            "Ayanlar yerel güç odaklarıydı ama meseleleri etnik ya da dinî ayrılıkçı hareketler değildi; merkezle iktidar paylaşımıydı. Bu noktayı netleştirdiğinde seçiminin iki öncülde mi yoksa üçünde mi toplanacağına karar ver.",
        ),
        _sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "I ve II ile II ve III şıkları arasında kaldım. Islahat Fermanı daha çok gayrimüslimlere hak veriyordu diye biraz tereddüt ettim."},
                {"role": "assistant", "content": "Islahat Fermanı'nın kapsamı yüzünden II'den ayrılması kafanı karıştırmış olabilir. Sorunun kökündeki 'çeşitli ırk, din, dil ve kültüre sahip toplumlar' ifadesini hatırla; bu farklı grupların devletten kopmasını önleme hedefinde iki ferman birlikte nasıl duruyor?"},
            ],
            "Aslında iki ferman da farklı kesimlerin devlete bağlı kalması için yapılmış, ama I olmadan eksik kalır mı diye B'ye de kayıyorum.",
            "Fermanların ikisi de doğrudan tebaayı devlete bağlama çizgisinde buluşuyor. I. öncülü ise farklı din ve ırklardan doğan isyanlara karşı mı, yoksa iç siyasette padişah-ayan ilişkisi için mi yapıldığına göre sınayıp elindeki iki seçenekten birini ele.",
        ),
        _sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "II. Mahmud dönemi reformları denince ilk adım Sened-i İttifak olduğu için ben Yalnız I veya I ve II gibi düşündüm.",
            "Kronolojik olarak erken gelmesi seni o yöne çekmiş olabilir, fakat soru en eski belgeyi değil milliyetçiliğin etkisini azaltmaya yönelik adımları arıyor. Her üç gelişmenin hangi soruna çözüm üretmek için ilan edildiğini yan yana koyup ilk adım yerine amaca uyanları ayır.",
        ),
        _sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözümü açtım ama Sened-i İttifak'ın neden dışarıda kaldığını bir cümlede kafamda netleştirebilir miyiz?"},
                {"role": "assistant", "content": "Tabii, Sened-i İttifak 1808'de padişahla ayanlar arasında iç otorite sınırlarını düzenledi; amacı azınlık ya da milliyetçilik ayaklanmalarını bastırmak değildi. Tanzimat ve Islahat fermanları ise farklı din ve milletten tüm Osmanlı vatandaşlarını ortak kimlik altında tutmak için çıkarıldı."},
            ],
            "Anladım, yani D şıkkındaki II ve III doğrudan Osmanlıcılık çizgisinde birleşiyor.",
            "Doğru bağlantı kurdun: 1839 Tanzimat ve 1856 Islahat fermanları farklı ırk, din ve kültürden toplulukları tek Osmanlı vatandaşı sayarak milliyetçilik isyanlarının önüne geçmeye çalıştığı için II ve III (D şıkkı) birlikte alınır. Sened-i İttifak ise merkez-âyan dengesiyle ilgili olduğundan bu kapsamın dışında kalır.",
        ),
    ],
    "licensed-8c05d41746ed7dee4f2e": [
        _sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Sorudaki 'vatanın nasıl yönetileceğine dair vurgu' tam olarak ne demek? Üçü de vatanla ilgili geliyor.",
            "Üç maddenin hepsi memleketin durumuyla ilgili ama soru senden 'yönetim yetkisi ve karar iradesi kimin elinde olacak' sorusuna cevap aramanı istiyor. Maddeleri okurken yalnızca tehlikeyi haber verenlerle karar alma gücünü tarif eden ifadeyi birbirinden ayırmayı dene.",
        ),
        _sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "II. maddede İstanbul Hükûmeti geçtiği için yönetime dair asıl vurgu II'de değil mi?"},
                {"role": "assistant", "content": "İstanbul Hükûmeti bir yönetim organı olduğu için ilk bakışta öyle görünüyor. Ama II. cümle nasıl yönetileceğine dair yeni bir ilke mi koyuyor, yoksa mevcut hükûmetin görevini yapamadığını mı tespit ediyor?"},
            ],
            "Mevcut hükûmeti eleştiriyor aslında; ama eleştirmesi de yönetimle ilgili sayılmaz mı?",
            "Bir organın yetersizliğini bildirmek mevcut durumun teşhisidir; sorunun aradığı ise geleceğe dönük karar ve idare biçimi. Üç maddeden hangisinin 'ülkenin kurtuluş ve idare iradesinin kime ait olacağını' doğrudan gösterdiğine tekrar bak.",
        ),
        _sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "İlk madde sadece tehlikeyi anlatıyor, onu eledim. II ve III arasında düşünüyorum."},
                {"role": "assistant", "content": "İlk maddenin bir durum tespiti olduğunu ayırmışsın. Şimdi II ile III'e aynı soruyu sor: hangisi var olan bir eksiklikten yakınıyor, hangisi ülkenin kaderini belirleyecek yeni iradeyi tarif ediyor?"},
            ],
            "II'de hükûmetten şikâyet var, III'te ise kararın millete ait olduğu söyleniyor.",
            "Bu ayrımdan yola çıkabilirsin: şikâyet ile yönetme yetkisini birbirinden ayırdığında, üç madde içinde yeni yönetim ilkesini kuran yalnızca hangisi kalıyor? Seçimini buna göre netleştir.",
        ),
        _sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Yalnız III ile I ve III arasında kaldım. Vatanın bütünlüğü de yönetimin bir parçası olmaz mı?"},
                {"role": "assistant", "content": "Vatanın bütünlüğü mücadelenin temel amacı, ama her amaç doğrudan yönetim biçimini veya karar yetkisini anlatmaz. I. cümleye tekrar baktığında orada yönetim mekanizmasına ya da yetkinin kime ait olduğuna dair bir ifade görüyor musun?"},
            ],
            "Aslında kim yönetecek diye yazmıyor, sadece bütünlüğün tehlikede olduğunu söylüyor.",
            "Bu tespiti koruyarak iki seçeneğini tekrar tart: amaç/tehlike bildiren ifadeyi dışarıda bıraktığında karar mekanizmasını işaret eden hangisi tek başına kalıyor?",
        ),
        _sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Genelge zaten Millî Mücadele'nin programı sayıldığı için üçünün de aynı anda yönetime vurgu yaptığını düşünüp E'yi işaretledim.",
            "Genelgenin tamamı önemli kararlar içerir ama soru her cümlenin görevini ayrı ayrı ölçüyor. Bir cümlede 'ne tehlikede' denir, bir başka cümlede 'kim karar verecek' denir; üç öncülü tek bir pakette toplamak yerine bu iki göreve göre ayırmayı dene.",
        ),
        _sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözümde C şıkkını görünce I ve II'yi neden almadığımızı bir kez daha toparlayabilir miyiz?"},
                {"role": "assistant", "content": "İlk iki madde mevcut durumu ve İstanbul Hükûmetinin görevini yerine getirememesini tespit eder; yani neden harekete geçildiğini açıklar. Üçüncü madde ise kurtuluşun 'milletin azim ve kararı'yla gerçekleşeceğini söyleyerek iradeyi ve yönetim esasını halka dayandırır."},
            ],
            "Yani halk egemenliğine işaret ettiği için yönetim vurgusu sadece III. maddede kalıyor.",
            "Öyle; 'milletin azim ve kararı' vurgusu egemenliğin ve karar gücünün millete dayandığını gösterir. İlk iki madde ise sadece tehlike ve yetersizlik tespiti yaptığı için Yalnız III (C şıkkı) doğru yanıt olur.",
        ),
    ],
    "licensed-ef48f852c33f23a043f5": [
        _sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Cihat siyaseti tam olarak neyi anlatıyor? Sadece din savaşı demek değil mi?",
            "Osmanlı'nın kuruluş yıllarında gaza ve cihat, inanç uğruna İslam dışı topraklara yönelen fetih anlayışını anlatır. Bu çerçeveye bakınca sorudaki üç öncülden hangilerinin bu fetih hedefi ve savaşçı kadrosuyla bağ kurduğunu ayrı ayrı sına.",
        ),
        _sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Alp ve gazi gibi unvanlar daha çok beyliğin iç düzeniyle ilgili sanıyordum, cihatla ne ilgisi var?"},
                {"role": "assistant", "content": "Kuruluş döneminde alp ve gaziler sadece saray görevlisi değil, bizzat Doğu Roma sınırında inanç ve fetih amacıyla akına çıkan gönüllü savaşçılardı. Bu bilgiyi bildiğinde II. öncül sence cihat siyasetinin dışında kalır mı?"},
            ],
            "O zaman II de fetihleri yürüten insan gücünü gösteriyor gibi duruyor, ama III'teki batı yönü coğrafi bir tercih değil mi?",
            "Coğrafi yön seçimi rastgele değil: Osmanlı Beyliği'nin doğusunda başka Türk beylikleri varken batısında gayrimüslim Bizans toprakları yer alıyordu. Batıyı tercih etmek bu yüzden kime karşı ilerlemek anlamına geliyor, bunu diğer iki öncülle birlikte düşün.",
        ),
        _sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Bizans'a yönelik fetihler cihattır diye I'i aldım, hatta batı yönü de Bizans yüzünden III'ü destekler gibi geldi."},
                {"role": "assistant", "content": "Bizans ile batı yönü arasındaki coğrafi bağı kurman tutarlı. Şimdi II. öncüle odaklanalım: Bizans sınırındaki akınları sırtlayan 'alp ve gazi' topluluklarının adını tarih açısından nasıl değerlendirirsin?"},
            ],
            "Gaziler de gaza yapanlar demek aslında, yani onlar da inanç için savaşıyor.",
            "Bu noktada durup toparla: fetih hedefi, o hedefe yürüyen savaşçı kesimi ve yön seçimi tek tek baktığında üçünün aynı siyaset etrafında buluşup buluşmadığına göre kararını ver.",
        ),
        _sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "D (I ve III) ile E (hepsi) arasında kararsız kaldım. II sadece askerî güç gibi geliyor."},
                {"role": "assistant", "content": "Askerî güç derken aklına sıradan maaşlı askerler gelmiş olabilir. Fakat kuruluş devrinde 'gazi' sıfatını taşıyan gönüllülerin hangi inanç ve amaç etrafında toplandığını hatırlarsan II ile diğer öncüller arasındaki bağ daha görünür olur. Bu iki seçenek arasında karar vermek için II'yi bu gözle bir daha ölç."},
            ],
            "Peki her savaşçı cihat için mi geliyordu, ganimet için gelen yok muydu?",
            "Tarihte akınlara ganimet veya yeni yurt edinme beklentisiyle katılanlar da vardı elbette; ancak burada 'gazi ve alp' vurgusu doğrudan gaza ve cihat anlayışıyla kenetlenen uç kuvvetlerini anlatır. Şıkkını seçerken II'nin dışarıda bırakılıp bırakılamayacağına buna göre karar ver.",
        ),
        _sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Cihat sadece Bizans'a savaş açmaktır diye düşünüp Yalnız I'i seçmek üzereydim.",
            "Tek başına fetih maddesine bakmak ilk adımı verir ama bir siyaseti sadece hedefle değil, o siyaseti uygulayan kadro ve yön tercihiyle de tanırız. II ve III. öncüllere de 'Bizans sınırındaki cihat anlayışının bir parçası mı' sorusunu sorarak kontrol et.",
        ),
        _sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözümde üç öncülün de alındığını gördüm. Kısaca üçünün nasıl tek bir siyaseti kanıtladığını özetleyebilir misin?"},
                {"role": "assistant", "content": "Osman Gazi, Doğu Roma sınırında gaza ve cihat anlayışıyla hareket etti. Bu yüzden gayrimüslim Bizans'a yönelik fetihler (I) ve batı yönüne öncelik vermesi (III) doğrudan hedefi gösterir; akınlarda gazi ve alpların desteğini alması (II) ise bu anlayışa dayanan savaşçı kadrosunu ortaya koyar."},
            ],
            "Yani üçü ayrı şeyler değil, aynı gaza politikasının hedefi, yönü ve uygulayıcıları oluyor.",
            "Özetlediğin bağlantı tam karşılığı: Bizans'a yönelmek, batı ucunu tercih etmek ve gaza anlayışıyla savaşan alplarla ilerlemek birbirini tamamladığı için I, II ve III'ün tamamı (E şıkkı) kanıt sayılır.",
        ),
    ],
    "licensed-f539b31aa75fce44dedb": [
        _sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Burada 'gayrimüslimlere yeni imtiyazlar verilmesi' ne anlama geliyor, tam kestiremedim.",
            "İmtiyaz, bir kesime diğer vatandaşlardan ayrı olarak tanınan özel hak ve ayrıcalık demek. Sorudaki ifadeye göre Erzurum Kongresi'nde sosyal dengeyi ve egemenliği zedeleyen bu ayrıcalıklara izin verilmeyeceği söyleniyor. Şimdi şıklarda bu tutuma ve metnin kapsamına uymayan tek yargıyı ara.",
        ),
        _sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Erzurum Kongresi zaten doğu illeri için toplanmamış mıydı? O yüzden son şıkkı nasıl eleyeceğim?"},
                {"role": "assistant", "content": "Toplanma çağrısının doğu illerinden gelmesi çok bilinen bir ayrıntı, kafanı karıştıran yer de burası. Fakat 'kimlerin topladığı' ile 'sorudaki kararların kimleri kapsadığı' aynı şey değil. Soruda geçen 'milletin kendisini birlikte savunması' ve genel ifadeler kapsamı nereye taşıyor?"},
            ],
            "Milletin kendisi diyerek bütün ülkeyi kapsıyor aslında; ama yine de doğu illerini de konuşmuşlardır sonuçta.",
            "Doğu illerinin güvenliği elbette ana gündemdi; dikkat edeceğin kelime kapsamı daraltan 'yalnızca' sözcüğü. Sorudaki 'milletin kendisini birlikte savunması' açıklamasına göre beş seçenekten hangisi kongrenin ulusal niteliğini daraltıyor?",
        ),
        _sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "A, B, C ve D şıkları zaten yabancı işgaline ve azınlık imtiyazlarına karşı çıkmaktan çıkıyor, onları eledim."},
                {"role": "assistant", "content": "Metindeki direniş ve imtiyaz reddi vurgularını ilk dört şıkla eşleştirmen tutarlı. Geriye tek bir seçenek kaldığında neden tereddüt ettin?"},
            ],
            "Son seçenekte 'doğu illeri' yazdığı için Erzurum Kongresi'yle uyumlu gibi göründü.",
            "Erzurum'un doğu illeri için toplanmış olması yüzünden o kelime gözüne tanıdık geldi. O şıkkın başındaki kısıtlayıcı ifadeye dikkat ederek sorudaki açıklamanın sadece bir bölgeyi mi yoksa tüm milleti mi konu ettiğini kontrol et.",
        ),
        _sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A şıkkıyla E şıkkı arasında kaldım. Soruda 'koşulsuz bağımsızlık' kelimesi birebir geçmiyor ki."},
                {"role": "assistant", "content": "Sözcük olarak birebir yazmasa da 'her türlü yabancı işgal ve müdahaleye karşı birlikte savunma ve direnme' ifadesi bağımsızlık anlayışını nasıl yansıtır? Öte yandan diğer şıkta geçen kapsam sınırına bak bakalım."},
            ],
            "İşgale karşı tamamen direnmek bağımsızlık istendiğini gösterir evet, E'de ise bölgeyi sınırlıyor.",
            "İki seçeneği sorunun 'söylenemez' köküyle yan yana koyduğunda biri sorudaki ilkenin anlamını taşıyor, diğeri ise ifadeyi daraltıyor. Bu karşılaştırmayı temel alarak seçimini yap.",
        ),
        _sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Azınlıklar deyince İtilaf Devletleri'nin adı metinde geçmediği için C şıkkını söylenemez sandım.",
            "İtilaf Devletleri ismi doğrudan yazmasa da Rum ve Ermeni devleti kurma amacı ile azınlıklara imtiyaz taleplerinin kimlerin müdahalesiyle gündeme geldiğini düşün. Bir yandan da tüm şıklar arasında metnin kapsamıyla çelişen daha keskin bir ifade olup olmadığını kontrol et.",
        ),
        _sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözümü açtım, E şıkkıymış. Demek ki bölgesel toplanmasıyla kararların ulusal olması farklıymış."},
                {"role": "assistant", "content": "Toplanma biçimi bakımından Erzurum Kongresi doğu illerini korumak için çağrı yapmış olsa da aldığı kararlarda 'milletin kendisini topyekûn savunması', millî sınırlar ve imtiyazların reddi gibi tüm ülkeyi bağlayan ilkeler yer alır. Bu nedenle 'yalnızca doğu illerinin sorunları ele alınmıştır' yargısına ulaşılamaz."},
            ],
            "Şimdi oturdu; 'yalnızca' ifadesi kararların ulusal niteliğiyle çelişiyormuş.",
            "Sorunun ölçtüğü ayrım burada: Erzurum Kongresi doğu illerini savunma çağrısıyla toplansa da millî sınırlar ve tüm milleti kapsayan direniş kararları aldığı için yalnızca doğu illerinin sorunlarının ele alındığını söyleyen E şıkkına ulaşılamaz.",
        ),
    ],
    "licensed-bf12eee57d878427fc25": [
        _sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Karma eğitim ne demek, sorudaki listede geçiyor ama hangi şıkka bağlandığını çıkaramadım.",
            "Karma eğitim, kız ve erkek öğrencilerin aynı öğretim kurumlarında ve eşit imkânlarla birlikte eğitim görmesi demek. Bu bilgiyi listedeki diğer adımlarla yan yana koyduğunda verilen inkılaplardan hiçbiriyle desteklenmeyen yargı hangisi kalıyor?",
        ),
        _sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Kilogram ve metre ticareti kolaylaştırıyor ya, ben bunu ekonomi ve devletçilikle bağladım."},
                {"role": "assistant", "content": "Ölçü birimlerinin ticarete dokunduğu doğru bir gözlem. Fakat Atatürk ilkelerinde devletçilik, yalnızca ticarette ortak ölçü kullanmak mıdır yoksa devletin doğrudan ekonomik yatırımlara ve işletmelere öncülük etmesi midir?"},
            ],
            "Devletin fabrika kurması falan diyorduk aslında; burada öyle bir şey yazmıyor.",
            "Listede devletin kurduğu bankalar, fabrikalar veya kalkınma planları gibi bir madde var mı, bir kez daha gözden geçir. Karşılığı görünmeyen yargıyı tek tek eleyerek ayır.",
        ),
        _sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Miladi takvim, metre ve Latin rakamları dış dünyayla uyumu sağlıyor, o yüzden A ve B'yi eledim."},
                {"role": "assistant", "content": "Ölçü ve takvim değişikliklerini uluslararası uyum ve çağdaşlaşmaya bağlaman isabetli. Kalan üç seçenek içinde listedeki Soyadı Kanunu ve karma eğitim maddelerinin hangilerini karşıladığına bakalım."},
            ],
            "Karma eğitim eşit şartları veriyor, Soyadı Kanunu da toplumsal düzen ve birlik olabilir.",
            "Bu eşleştirmeyi yaptığında listede karşılığı verilmeyen tek bir alan açıkta kalıyor olmalı. O seçeneğin gerçekten yukarıdaki beş düzenlemeden biriyle desteklenip desteklenmediğini kontrol et.",
        ),
        _sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "C ile E şıkkı arasında kaldım. Soyadı Kanunu toplumdaki birlik ve beraberliği gerçekten güçlendirir mi ki?"},
                {"role": "assistant", "content": "Soyadı Kanunu lakap ve ayrıcalık bildiren unvanların kaldırılmasını da beraberinde getirip vatandaşları resmî hayatta eşit kıldı; yani toplumsal kaynaşmaya katkı verdi. Şimdi öteki seçeneğe dön: listedeki beş maddeden hangisi devletin ekonomide yatırım yapan rolünü anlatıyor?"},
            ],
            "Öyle bakınca liste daha çok toplumsal ve kültürel düzenlemelerden oluşuyor; ekonomi politikası pek geçmiyor.",
            "Bu ayrım isabetli; sayılan adımların tamamı toplumsal yaşam, eğitim ve hukuk düzeniyle ilgili. Bu durumda listedeki verilerden hangisine hiç dayanak kalmıyor?",
        ),
        _sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Latin rakamlarına geçilmesi batılılaşma olduğu için toplumda birlik ve beraberliğe zarar vermiş olabilir diye E'ye ulaşılamaz dedim.",
            "Harf ve rakam değişikliği okuryazarlığı artırıp ortak eğitim ve iletişim dili kurmayı amaçladı; yani birlik aleyhine bir adım değildi. Listeye başka bir gözle bak: burada beş düzenleme var ve biri hiç değinilmeyen bir alandan bahsediyor. O alanı bulmaya çalış.",
        ),
        _sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözümü açtım, C şıkkıymış. Kilogram ve metrenin devletçilikle ilgisinin olmamasını net özetler misin?"},
                {"role": "assistant", "content": "Kilogram, metre, miladi takvim ve uluslararası rakamlar Türkiye'nin dünyayla ticari ve sosyal iletişimini kolaylaştıran çağdaşlaşma adımlarıdır. Devletçilik ise kalkınma için özel girişimin yanında devletin bizzat ekonomik işletmeler kurup yatırım yapmasını anlatır."},
            ],
            "Yani listede ekonomi alanında devlet yatırımı yok, hep toplumsal-kültürel inkılaplar varmış.",
            "Bu ayrım belirleyici oldu: sorudaki düzenlemeler uluslararası uyum (A), modern toplum (B), eğitimde eşitlik (D) ve toplumsal bütünleşme (E) yargılarını destekler; devletçi ekonomi politikalarına değinmediği için C şıkkına ulaşılamaz.",
        ),
    ],
    "licensed-dd10c2f98e3c0c1dbe19": [
        _sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Amasya Genelgesi'nde tam olarak hangi kararlar vardı, isimler kafamı karıştırdı; şıklardan çıkaramıyorum.",
            "22 Haziran 1919 tarihli Amasya Genelgesi, Millî Mücadele'nin ilk yol haritasıdır: vatanın ve milletin durumunu ortaya koyup örgütlerin korunmasını ve tüm yurttan gelecek delegelerle kongre toplanmasını ister. Bu çerçeveyi düşünerek seçeneklerden hangisinin sonraki aşamalara ait bir kesin ilke kararı olduğunu ayırt etmeye çalış.",
        ),
        _sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Manda ve himayenin reddi Amasya'da mıydı, Erzurum'da mıydı hep karıştırıyorum."},
                {"role": "assistant", "content": "Tarih sırasını bir yere bağlayalım: Amasya'da henüz ülke çapında seçilmiş delegeler toplanmamıştı, sadece o kongreler için çağrı yapılıyordu. Dış bir devletin korumasını kabul edip etmemek gibi büyük bir karar sence çağrı metninde mi kesinleşir, yoksa delegelerin toplandığı kongrelerde mi?"},
            ],
            "Delegelerin toplandığı kongrede karara bağlanması daha mantıklı duruyor.",
            "Bu kronoloji ölçütünü elindeki beş seçeneğe uygula: hangisi bir hazırlık çağrısı ya da örgütlenme uyarısı değil de doğrudan kongrelerde tartışılıp karara bağlanmış bir ilke kararıysa onu ayır.",
        ),
        _sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Askerî örgütlerin dağıtılmaması ve Sivas'ta kongre çağrısı Amasya'da vardı, onları eledim."},
                {"role": "assistant", "content": "İki hazırlık kararını net biçimde ayırmışsın. Kalan şıklar arasında 'millî bir heyet' ve 'millet desteği' ifadeleri Amasya'nın neresinde yer alır, hangisi ise hiç geçmez?"},
            ],
            "Milletin azim ve kararı kurtaracak diyordu, her türlü baskıdan uzak millî bir heyet de oradaydı diye hatırlıyorum.",
            "Hatırladığın maddeler Amasya Genelgesi metninde doğrudan yer alıyor. Bu durumda elinde kalan tek seçeneğin neden ilk genelgede değil de daha sonraki kongre tartışmalarında kesinleştiğini kontrol edip kararını ver.",
        ),
        _sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A ile C arasında kaldım. Millî heyet kurma işi Sivas Kongresi'nde olmamış mıydı?"},
                {"role": "assistant", "content": "Temsil Heyetinin bütün yurdu temsil eder hâle gelmesi Sivas'ta oldu, ama 'her türlü baskıdan uzak millî bir heyetin varlığı mecburidir' cümlesi daha Amasya'da yazılmıştı. Öte yandan diğer şıktaki konu hangi aşamada kesin karara bağlandı?"},
            ],
            "Manda fikri de Erzurum ve Sivas kongrelerinde tartışılmıştı.",
            "İlk karar çağrısı ile sonraki kongrelerde kesinleşen ilke arasındaki bu farkı yan yana koyduğunda iki şıktan hangisinin Amasya'da yer almadığı netleşiyor; buna göre seçimini yap.",
        ),
        _sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Amasya'da zaten tam bağımsızlık istendiğine göre manda ve himaye de orada reddedilmiş sayılmaz mı diye düşündüm.",
            "Bağımsızlık ruhunun başlangıcı orada olsa da soru genelgede açıkça alınan kararlardan biri olmayanı soruyor. Genel niyetle kongrelerde oylanıp kabul edilen somut maddeleri ayırıp seçenekleri Amasya metninin somut maddelerine göre ele.",
        ),
        _sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözümü gördüm, A şıkkıymış. Sıralamayı hızlıca netleştirebilir miyiz?"},
                {"role": "assistant", "content": "Amasya Genelgesi (22 Haziran 1919) mücadelenin yöntemini çizdi: askerî ve millî örgütlerin dağıtılmamasını (B), baskıdan uzak millî bir heyet kurulmasını (C), kurtuluşun millet iradesiyle yürütülmesini (D) ve Sivas'ta kongre toplanmasını (E) kararlaştırdı."},
            ],
            "Manda ve himaye ise ilk kez Erzurum'da, kesin olarak da Sivas'ta reddedilmişti, değil mi?",
            "Manda ve himaye fikri önce Erzurum'da, ardından Sivas Kongresi'nde uzun tartışmaların sonunda kesin biçimde reddedilmiştir. Bu yüzden Amasya Genelgesi kararları içinde yer almaz ve doğru yanıt A şıkkıdır.",
        ),
    ],
    "licensed-093cb03f89af2e0d9392": [
        _sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Düzenli ordunun siyasi sonucu tam ne demek? Savaş kazanınca zaten askerî sonuç olmuyor mu?",
            "Cephede kazanılan zaferin kendisi askerî sonuçtur; o zafer yüzünden yabancı devletlerin ya da İstanbul'un yeni bir siyasi adım atması, antlaşma yapması veya görüşmeye çağırması ise siyasi sonuç olur. Bu ölçütle baktığında seçeneklerden hangileri Batı Cephesi'ndeki bu zaferlerin ardından doğmuş bir diplomasi adımı olabilir?",
        ),
        _sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Gümrü Antlaşması da bir antlaşma olduğu için siyasi sonuç değil mi? Niye onu elemem gerekiyor?"},
                {"role": "assistant", "content": "Gümrü Antlaşması elbette siyasi bir belgedir, ama sorunun hangi cepheyi sorduğuna yakından bakalım. Kazım Karabekir komutasındaki birlikler Gümrü'yü hangi cephede imzalamıştı?"},
            ],
            "Doğu Cephesi'ndeydi sanırım, Batı Cephesi'yle ilgili değildi.",
            "Cephe adını ayırman iyi bir başlangıç; elindeki gelişmelerin her birini 'Batı Cephesi zaferlerinden sonra mı gerçekleşti, yoksa başka bir cephe ya da I. Dünya Savaşı süreci mi' ölçütüyle tarttığında kronolojiye uyan gelişme hangisi oluyor?",
        ),
        _sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Brest Litovsk ve Paris Konferansı çok daha önceki olaylar gibi, onları eledim."},
                {"role": "assistant", "content": "I. Dünya Savaşı sonuna ait o iki başlığı ayırman doğru bir eleme. Geriye kalan üç seçenekten hangisi Batı Cephesi dışındaki bir cepheye ya da düzenli ordunun zaferlerinden önceki Sevr hazırlığına ait?"},
            ],
            "San Remo Sevr taslağının hazırlandığı yerdi ama tarihini tam hatırlayamadım.",
            "San Remo Konferansı 1920 baharında, yani henüz düzenli ordu Batı Cephesi'nde zafer kazanmadan önce toplanmıştı. Bu tarih sırasını düşününce elinde kalan iki gelişmeden hangisi I. İnönü Zaferi'nin ardından geldi, bunu ayır.",
        ),
        _sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "San Remo Konferansı ile Londra Konferansı arasında kaldım. İkisi de konferans sonuçta, farkı ne?"},
                {"role": "assistant", "content": "İkisinin de adında konferans geçmesi yanıltıcı olabiliyor. Fakat biri Sevr Antlaşması'nın taslağını hazırlamak için 1920 Nisan'ında toplandı; diğeri ise Batı Cephesi'nde alınan ilk savunma galibiyetinden sonra TBMM'nin doğrudan davet edildiği görüşmeydi. Sence bu sıraya göre hangisi düzenli ordunun zaferinden sonra doğdu?"},
            ],
            "Zaferden sonra TBMM'nin davet edildiği görüşme olmalı ama hangisinin önce hangisinin sonra olduğundan emin olamıyorum.",
            "Burada ipucu 'düzenli ordunun başarısı sonucunda' ifadesi: I. İnönü Zaferi 1921 başında kazanıldığı için ardından gelen görüşme de 1921'dedir ve bizzat TBMM'yi muhatap alır. Sevr taslağının hazırlandığı toplantı ise işgalin ilk dönemindedir; iki konferansı bu sıraya göre ayırt et.",
        ),
        _sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Brest Litovsk Antlaşması'nın adını pek duymadım, belki Batı Cephesi'nden sonraki bir barıştır diye düşündüm.",
            "Tanımadığın bir kavramı doğrudan doğru saymak riskli olabilir. Brest Litovsk, I. Dünya Savaşı sürerken 1918'de Osmanlı ve müttefikleriyle Sovyet Rusya arasında imzalanmıştı; yani henüz Millî Mücadele düzenli ordusu kurulmadan çok önceydi. Seçenekleri 1921 ve sonrasında TBMM'yi muhatap alan gelişme açısından tekrar incele.",
        ),
        _sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözümü açtım, Londra Konferansı doğruymuş. Diğer dört seçeneği neden elediğimizi kısaca toparlayabilir miyiz?"},
                {"role": "assistant", "content": "I. İnönü Zaferi sonrasında İtilaf Devletleri Sevr'i küçük değişikliklerle kabul ettirebilmek için TBMM temsilcilerini 1921'de Londra Konferansı'na davet etmek zorunda kaldı; bu durum TBMM'nin hukuken ve siyaseten muhatap alınmasını sağladığı için siyasi sonuçtur."},
            ],
            "Diğer seçenekler de ya I. Dünya Savaşı dönemine ya da Doğu Cephesi'ne aitmiş o zaman.",
            "Düzenli ordunun I. İnönü Zaferi sonrası İtilaf Devletlerinin TBMM'yi resmen davet etmesiyle siyasi sonuç doğuran gelişme Londra Konferansı (E şıkkı) olur; Brest Litovsk ve Paris I. Dünya Savaşı'na, San Remo zaferler öncesi Sevr taslağına, Gümrü ise Doğu Cephesi'ne aittir.",
        ),
    ],
    "authoring-019": [
        _sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Bapheus Savaşı hangi savaştı, Osman Bey'le ilgisini hiç hatırlamıyorum.",
            "Bapheus, 1302'de Osman Gazi'nin Doğu Roma imparatorluk kuvvetlerine karşı kazandığı Koyunhisar Savaşıdır. İlk kez büyük bir imparatorluk ordusunu yenmesi ona beylikler ve gaziler dünyasında nasıl bir saygınlık kazandırmış olabilir, seçenekleri bu etki gözüyle oku.",
        ),
        _sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Bu savaşla Kastamonu taraflarının da Osman Bey'in yönetimine geçtiğini düşünmüştüm."},
                {"role": "assistant", "content": "Kastamonu adının geçmesi seni o bölge fethedilmiş gibi düşündürmüş olabilir. Fakat tarihçilerin kaydettiğine göre Kastamonu'ya kadar yayılan şey bizzat ordunun toprak alması mıydı, yoksa zaferin şöhreti miydi?"},
            ],
            "Şöhretinin yayılmasıysa toprak yönetimiyle aynı şey olmuyor o zaman.",
            "Şöhretinin ve ününün çevre bölgelere taşmasıyla bizzat o ili yönetimine alması arasındaki farkı elinde tutarak seçeneklere bak: hangisi zaferin Osman Bey'in kişisel konumu ve liderliği üzerindeki etkisini anlatıyor?",
        ),
        _sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Orhan Bey'in hemen tahta geçmediğini biliyorum çünkü Osman Bey savaşlardan sonra da hayattaydı, onu eledim."},
                {"role": "assistant", "content": "Taht değişikliğinin hemen o anda olmadığını ayırman doğru. Kalan seçenekler içinde 'imparatorluk ordusunu tamamen yok etme' ve 'yer adı' gibi aşırı ya da coğrafi ifadeleri dışarıda bıraktığında geriye hangi etki kalıyor?"},
            ],
            "Tarihçi Neşri de sonradan yazmış olmalı, ama ilk şıkla son şık arasında kaldım.",
            "İmparatorluk ordusunun 'tamamen yok edilmesi' ifadesi tarihsel gerçekliği abartan bir genelleme: Bizans devleti bu savaştan sonra varlığını sürdürdü. Bu abartıyı dışarıda bıraktığında zaferin Osman Bey'e kazandırdığı konum açıkça ortaya çıkar.",
        ),
        _sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B şıkkı ile E şıkkı arasında kaldım. İkisi de Osman Bey'in etki alanının büyüdüğünü söylüyor gibi."},
                {"role": "assistant", "content": "Biri doğrudan toprak fethi ve yönetim iddiası koyuyor, diğeri ise Osman Bey'in liderlik saygınlığına vurgu yapıyor. Koyunhisar zaferi Osman Bey'in Kastamonu'yu fiilen yönetmesi sonucunu mu doğurdu, yoksa etrafında gazilerin toplandığı bir bey hâline gelmesini mi?"},
            ],
            "Gazilerin onun bayrağı altına koşuşması liderlik saygınlığını gösterir.",
            "Kastamonu'nun fethi yerine Osman Bey'in gazileri çevresinde toplayan ününü öne çıkardığında, savaşın beylik kurucusunun liderlik ve itibarını yükselten doğrudan etkisini hangi seçenek daha isabetli yansıtıyor?",
        ),
        _sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Tarihçi Neşri beyliğin bağımsızlığını bu savaşa bağladığı için C şıkkını doğru sandım.",
            "Neşri 15. yüzyıl sonunda yaşamış bir Osmanlı tarihçisi; Osman Bey'in kendi döneminde gidip ondan onay alması zaman sırası gereği mümkün değil. O cümledeki küçük zaman hatasını fark edip soru kökünün istediği 'Osman Bey üzerindeki doğrudan etkiyi' yeniden ara.",
        ),
        _sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözümü açtım, E şıkkıymış. Kastamonu ve Neşri çeldiricilerini kafamda son kez yerli yerine oturtabilir miyiz?"},
                {"role": "assistant", "content": "Koyunhisar zaferi Doğu Roma ordusunu tamamen yok etmedi, Kastamonu'yu da doğrudan Osman Bey'in yönetimine geçirmedi; sadece şöhretinin o bölgeye dek yayılmasını sağladı. Neşri ise çok daha sonraki bir yüzyılın tarihçisidir."},
            ],
            "Demek ki savaşın asıl etkisi Osman Bey'in gazileri etrafında toplayan güçlü ve karizmatik bir bey konumuna yükselmesiymiş.",
            "Savaşın asıl sonucu doğrudan bu noktada ortaya çıkıyor: Osman Bey'i bölgede tanınan karizmatik bir bey ve hanedan kurucusu konumuna yükseltip kendisinden sonra Orhan Bey'in geçişini de kolaylaştırdığı için doğru yanıt E şıkkıdır.",
        ),
    ],
    "authoring-057": [
        _sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "BMM'de farklı gruplar derken siyasi partilerden mi söz ediyor, ne olduğunu pek anlayamadım.",
            "İlk BMM'de bugünkü anlamda parti disiplini yoktu; bunun yerine aynı görüşü paylaşan milletvekilleri Müdâfaa-i Hukuk Zümresi, Tesanüt Grubu veya İstiklal Grubu gibi çalışma kümeleri oluşturdu. Soruya 'bir meclisin içinde niçin ayrı düşünce kümeleri oluşur' diye bakarak seçenekleri incele.",
        ),
        _sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Mecliste gruplar varsa herkes kavga ettiği için bölünmüşler diye düşündüm."},
                {"role": "assistant", "content": "Farklı grupların oluşması tartışma çıkarabilir ama kavga bir sonuç olabilir; soru ise o grupları ortaya çıkaran temel sebebi soruyor. Öte yandan Misak-ı Millî'yi reddetmeleri veya kurucu olmamaları gibi şıklar BMM'nin gerçeğiyle uyuşuyor mu?"},
            ],
            "Hayır, BMM Misak-ı Millî'yi gerçekleştirmek istiyordu ve kurucu meclisti.",
            "BMM'nin temel hedefleriyle çelişen ifadeleri dışarıda bıraktığında geriye meclisin üye bileşimini anlatan açıklama kalıyor; farklı meslek ve görüşlerden gelen vekillerin bir arada olması sence meclisteki gruplaşmayı nasıl doğurmuştur?",
        ),
        _sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Sadece askerlerden oluşmadığını ve kurucu meclis olduğunu bildiğim için B, C ve E'yi eledim."},
                {"role": "assistant", "content": "Üç tarihsel çeldiriciyi net eledin. Kalan iki şık içinde 'millî egemenliğin gündeme gelmemesi' ifadesini 23 Nisan 1920'de açılan BMM'nin temel ilkesiyle karşılaştır bakalım."},
            ],
            "Millî egemenlik zaten meclisin açılış sebebiydi, o da doğru olamaz.",
            "Millî egemenlik ilkesini de elediğinde geriye kalan açıklamanın, farklı toplumsal kesimlerden ve düşüncelerden gelen milletvekillerinin niçin ayrı çalışma grupları kurduğunu neden-sonuç bağıyla nasıl karşıladığına bir kez daha bakabilirsin.",
        ),
        _sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A ile D arasında kararsız kaldım; millî egemenlik tam oturmadığı için gruplar çıkmış olamaz mı?"},
                {"role": "assistant", "content": "Millî egemenlik BMM'nin açılmasıyla doğrudan gündeme girmişti; ayrıca grupların doğuşu bir eksiklikten çok meclisteki temsil yapısıyla ilgili. Bir mecliste herkes tek tip düşüncede olsaydı ayrı gruplar çıkar mıydı, yoksa farklı kesimlerden insanlar gelince mi gruplaşma olur?"},
            ],
            "Farklı kesimlerden gelen insanlar farklı fikirler savununca grup oluşması doğal oluyor.",
            "İki seçenek arasındaki fark da burada düğümleniyor: biri BMM gerçeğiyle çelişen olumsuz bir ifade, diğeri bu temsil çeşitliliğini anlatıyor. Seçimini bu mantığa göre tamamla.",
        ),
        _sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Kurtuluş Savaşı devam ettiği için meclis yalnızca askerlerden oluşmuştur diye B şıkkını mantıklı buldum.",
            "Savaş ortamı yüzünden öyle zannetmek doğal ama BMM'de komutanlar yanında din adamları, hukukçular, memurlar, çiftçiler ve esnaf temsilcileri de vardı. 'Yalnızca askerler' sınırını kaldırdığında farklı grupların niçin ortaya çıktığını anlatan seçeneği tekrar ara.",
        ),
        _sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm A şıkkı çıktı. Kısaca o grupların vatanı kurtarma amacı birleşik olduğu hâlde neden ayrıldıklarını toparlayabilir misin?"},
                {"role": "assistant", "content": "BMM'nin ortak önceliği Misak-ı Millî sınırlarını korumak ve tam bağımsızlığı sağlamaktı. Ancak milletvekilleri toplumun her kesiminden ve değişik düşünce eğilimlerinden geldiği için çalışma ve görüş farklarıyla Tesanüt, İstiklal, Islahat ve Halk Zümresi gibi gruplar doğdu."},
            ],
            "Yani ortak hedef aynıydı ama vekillerin toplumsal ve fikrî çeşitliliği grup oluşumuna zemin hazırladı.",
            "Bağlantı bu: farklı kesimlerden ve düşüncelerden gelen milletvekillerinin bir arada olması doğrudan A şıkkını doğurur; diğer şıklar BMM'nin kurucu niteliği ve Misak-ı Millî hedefiyle çeliştiği için elenir.",
        ),
    ],
    "licensed-904716d3400e348007ea": [
        _sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Umum Kuvayımilliye Komutanlığı ne demek? Sivas'tan sonra kim atanmıştı hiç hatırlamıyorum.",
            "Umum Kuvayımilliye Komutanlığı, Batı Anadolu'daki dağınık milis direniş birliklerini tek komuta altında toplamak için Temsil Heyeti tarafından verilen ilk genel komutanlık görevidir. Bu görevi Sivas Kongresi sonrasında kimin üstlendiğini hatırlamak için şıklardaki isimlerin Millî Mücadele'nin ilk yıllarındaki görev bölgelerini düşün.",
        ),
        _sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Batı Cephesi deyince aklıma hemen İsmet İnönü geliyor, ama Sivas Kongresi yazınca kafam karıştı."},
                {"role": "assistant", "content": "İsmet İnönü'yü Batı Cephesi ile hatırlaman çok yaygın bir karışıklık, çünkü düzenli ordu kurulduktan sonraki zaferlerde komutandı. Ancak soru çok daha erken bir tarihi, düzenli ordu öncesi Kuvayımilliye dönemini ve Sivas Kongresi'ndeki atamayı soruyor. Ondan önceki ilk komutan kimdi?"},
            ],
            "Düzenli ordudan önce Gediz Taarruzu falan vardı, başındaki komutan İsmet Paşa değildi o zaman.",
            "Zaman farkını ayırdığında İsmet İnönü seçeneğini rahatça eleyebilirsin. Şimdi Sivas Kongresi'nde Heyet-i Temsiliye kararıyla Batı Anadolu milislerinin başına gönderilen paşayı kalan isimler arasından seçmeye çalış.",
        ),
        _sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Kazım Karabekir Doğu Cephesi komutanıydı, Fevzi Çakmak da o sırada İstanbul'daydı galiba; o ikisini eledim."},
                {"role": "assistant", "content": "Doğu Cephesi ve dönem eşleştirmesiyle iki ismi net biçimde ayırmışsın. Kalan üç komutan içinde Batı Anadolu'daki Kuvayımilliye birliklerinin başına Sivas Kongresi kararıyla gönderilen isim sence hangisi?"},
            ],
            "Refet Bele de Sivas'a katılmıştı ama Batı Cephesi komutanlığına o mu gitmişti emin olamadım.",
            "Sivas Kongresi'ne katılan isimlerle Batı Anadolu'daki milisleri toplamak üzere bizzat görevlendirilen kişiyi ayıralım: Mustafa Kemal Paşa'nın Harp Okulu'ndan yakın arkadaşı olup Mondros sonrası Anadolu'da ilk düzenli direniş hazırlığına giren komutanı şıklarda ara.",
        ),
        _sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "Refet Bele ile Ali Fuat Cebesoy arasında kaldım; Temsil Heyeti deyince ikisi de orada gibi geliyor."},
                {"role": "assistant", "content": "İkisinin de Amasya ve Sivas sürecinde önde olması kararsızlığa yol açıyor. Ayırt edici nokta doğrudan Batı Anadolu'daki Kuvayımilliye kuvvetlerinin başına atanma ve ardından 1920'de Gediz'e kadar o cepheyi yönetme görevi. Bu somut görevi üstlenen paşa ikisinden hangisiydi?"},
            ],
            "Gediz Taarruzu sonrası merkeze çağrılan isimden mi söz ediyoruz?",
            "Gediz sonrasındaki görev değişikliğini hatırlaman iki aday arasındaki farkı belirginleştiriyor; düzenli ordu kurulmadan önce Sivas Kongresi kararıyla Batı Anadolu'daki milis kuvvetlerin başına getirilen komutan ikisinden hangisiydi?",
        ),
        _sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Temsil Heyeti deyince Doğu'daki büyük ordunun başındaki en kıdemli kişi olduğu için Kazım Karabekir'dir diye düşündüm.",
            "Kazım Karabekir Millî Mücadele'nin çok güçlü bir komutanıydı ama onun görev alanı Erzurum merkezli Doğu Cephesi'ydi. Soru ise bizzat Batı Cephesi Umum Kuvayımilliye Komutanlığına kimin atandığını soruyor; isimleri cephelerine göre ayırarak seçeneklere tekrar bak.",
        ),
        _sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözümde E şıkkı Ali Fuat Cebesoy görünüyor. İsmet İnönü ile neden karıştırıldığını da kısaca netleştirebilir miyiz?"},
                {"role": "assistant", "content": "Sivas Kongresi'nde Temsil Heyeti, Batı Anadolu'daki dağınık Kuvayımilliye birliklerini birleştirmek amacıyla Ali Fuat Cebesoy'u Umum Kuvayımilliye Komutanlığına atadı. İsmet İnönü ise daha sonra, 1920 sonbaharında düzenli orduya geçilirken Batı Cephesi komutanlığına getirilmiştir."},
            ],
            "Yani Kuvayımilliye döneminde Ali Fuat Paşa, düzenli orduda ise İsmet Paşa görev yapmış.",
            "Tarih sırası tam olarak bu: Sivas Kongresi'ndeki ilk atama Batı Anadolu Kuvayımilliye Komutanlığıdır ve görev Ali Fuat Cebesoy'a verildiği için doğru yanıt E şıkkıdır.",
        ),
    ],
    "licensed-7fa53c36f78d55710342": [
        _sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Kabotaj Kanunu'nun neyle ilgili olduğunu unuttum; ilk şık doğru mu yanlış mı kestiremiyorum.",
            "1926'da yürürlüğe giren Kabotaj Kanunu, Türk kara sularında ve limanları arasında yolcu ile yük taşıma hakkını yalnızca Türk vatandaşlarına ve müteşebbislerine tanıyan düzenlemedir. Bu hakkın sadece kendi ülke insanına verilmesini düşündüğünde karşısındaki ilkeyle gerçekten örtüşüyor mu, diğer dört eşleştirmeyle birlikte tart.",
        ),
        _sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Kabotaj Kanunu ekonomik taşımacılıkla ilgili olduğu için devletçilik ilkesine girmez mi?"},
                {"role": "assistant", "content": "Deniz ticareti elbette ekonomik bir alan, bu yüzden ilk bakışta yakın görünebilir. Fakat devletçilik kamu yararı için bireysel girişimin yanında devletin yatırım yapmasını anlatır; bu kanun ise işletmeleri devlete devretmiyor, hakkı yabancı şirketlerden alıp Türk girişimcilere veriyor. Böyle bakınca ilke eşleşmesi sence doğru mu?"},
            ],
            "Yabancılardan alıp Türk girişimcilere veriyorsa devlet işletmesi olmuyor o zaman.",
            "Özel Türk müteşebbislerine hak tanıyan bir düzenleme devlet işletmeciliğine dayanmadığı için bu eşleştirme ilke bakımından sorunlu görünüyor; diğer dört kurum-ilke eşleşmesini de kontrol ettiğinde hangi eşleştirme ilkesiyle ters düşüyor?",
        ),
        _sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Medreselerin kapatılması laiklik, Türk Tarih Kurumu da milliyetçilik; B, C ve E bence kesin doğru eşleşmiş."},
                {"role": "assistant", "content": "Laiklik, inkılapçılık ve milliyetçilik örneklerini isabetli elemişsin. Geriye kalan Kabotaj Kanunu ile Soyadı Kanunu eşleştirmelerinden hangisinin diğerine göre belirgin bir ilke kayması taşıdığını inceleyelim."},
            ],
            "Soyadı Kanunu lakapları kaldırıp eşitlik sağladığına göre halkçılıkla ilgili olmalı; o zaman ilk şıkkı kontrol edeyim.",
            "Soyadı Kanunu'nun vatandaşları unvan ve ayrıcalık olmadan eşit kılması doğrudan halkçılıkla bağlanır. Şimdi o seçenekteki kanunun özünün 'ekonomide devlet yatırımı' mı yoksa 'kendi denizlerinde kendi vatandaşına hak tanıma' mı olduğuna bakarak seçimini yap.",
        ),
        _sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "A şıkkıyla B şıkkı arasında kaldım. Takvim ve ölçüler laikleşmeyle ilgili değil miydi, neden İnkılapçılık yazılmış?"},
                {"role": "assistant", "content": "Takvim ve ölçüler hem çağdaşlaşma hem uluslararası uyum getirdiği için doğrudan inkılapçılık ilkesinin en temel toplumsal örneklerinden sayılır; orada bir yanlışlık yok. Diğer şıkta ise bir yasa karşısındaki ilkeye yakından bakalım: 1926'daki o kanun devlete tekel kurmayı mı, yoksa yabancı şirketlere karşı Türk vatandaşının hakkını korumayı mı öne çıkarıyor?"},
            ],
            "Türk vatandaşının hakkını koruyor demek ki; devletin işletme açmasından farklı.",
            "Takvim ve ölçülerdeki yenilik doğrudan inkılapçılıkla örtüşürken, yalnızca Türk vatandaşlarına deniz taşımacılığı hakkı veren düzenlemenin devlet işletmeciliğiyle eşleştirilmesi çelişiyor; bu ilke farkına göre hatalı eşleştirme hangisi kalıyor?",
        ),
        _sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Türk Tarih Kurumu eğitim ve kültür kurumu olduğu için milliyetçilikle eşleştirilmesi yanlış gibi geldi.",
            "Milliyetçilik sadece siyasi değil, ortak tarih bilincini, Türk kültür ve dil mirasını araştırıp geliştirme çalışmalarını da kapsar; Türk Tarih Kurumu bu yüzden milliyetçiliğin en doğrudan kurumlarındandır. Diğer şıklardaki her inkılabın asıl dayanağını tekrar kontrol edip ilkesi ters düşen eşleştirmeyi ara.",
        ),
        _sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözümü açtım, yanlış eşleştirme A şıkkıymış. Kabotaj neden devletçilik değil, kısaca toparlar mısın?"},
                {"role": "assistant", "content": "1926'da kabul edilen Kabotaj Kanunu, Türk kara sularında taşımacılık yapma hakkını yabancı şirketlerden alıp yalnızca Türk müteşebbislere tanıdığı için milliyetçilik ilkesine dayanır. Devletçilik ise devletin kamu yararı için bizzat ekonomik girişim ve yatırım yürütmesidir."},
            ],
            "Diğer şıklardaki inkılap ve ilke eşleştirmelerinin hepsi yerli yerindeymiş o zaman.",
            "Takvim-ölçü inkılapçılık, medreselerin kapatılması laiklik, Soyadı Kanunu halkçılık ve Türk Tarih Kurumu milliyetçilikle örtüşürken taşımacılığı Türk vatandaşlarına tanıyan Kabotaj Kanunu'nu devletçilikle eşleştiren A şıkkı yanlıştır.",
        ),
    ],
    "licensed-6128c999fed9ed73769a": [
        _sc(
            "kavrami_bilmeme",
            "guided_retry",
            [],
            "Gulâm sistemi ne demekti hiç hatırlamıyorum, eski Türklerde de var mıydı?",
            "Gulâm sistemi, savaş esirlerinden seçilen veya satın alınan kişilerle oluşturulup maaşlı olarak saray ve ordu hizmetinde görevlendirilen askerî sınıf düzenidir. Şimdi İslamiyet öncesi bozkır hayatında ordunun nasıl toplandığını düşün: bu düzen sence erken Türklerin ordu-millet yapısına mı uyar, yoksa daha sonraki saray merkezli devletlere mi aittir?",
        ),
        _sc(
            "kavram_karistirma",
            "guided_retry",
            [
                {"role": "user", "content": "Onlu sistemle gulâm sistemi birbirine çok benzeyen eski askerî düzenler gibi geliyor."},
                {"role": "assistant", "content": "İkisi de ordu teşkilatı terimi olduğu için yan yana gelince karışabiliyor. Fakat biri Mete Han döneminden beri Türk boylarının kullandığı sayma-komuta düzeni; diğeri ise saray çevresinde köle/esir kökenli asker yetiştirme usulü. Bu usullerden hangisi İslamiyet öncesi bozkır hayatında görülmez?"},
            ],
            "Bozkır hayatında herkes zaten asker sayıldığı için saray kökenli ücretli askerlik pek uymuyor sanki.",
            "Tespitin önemli bir kapı açıyor: 'ordu-millet anlayışı'yla bütün toplumun asker sayıldığı yapı ile sarayda yetiştirilen maaşlı birliklerin ait olduğu dönemler farklıdır; şıkları bu dönem ayrımına göre tarttığında İslamiyet öncesi olmayan hangisidir?",
        ),
        _sc(
            "kismen_dogru_cikarim",
            "guided_retry",
            [
                {"role": "user", "content": "Atlı birlikler, ordu-millet anlayışı ve ok-yay gibi hafif silahlar eski Türklerde kesin vardı; C, D, E'yi eledim."},
                {"role": "assistant", "content": "Bozkır süvari yapısını ve ordu-millet özelliğini net biçimde elemişsin. Kalan iki sistemden hangisi Mete Han'la başlayan geleneksel Türk teşkilatıdır, hangisi daha sonraki yüzyılların devlet yapısına aittir?"},
            ],
            "Onlu sistem Mete Han zamanına ait, diğeri sonraki döneme kalıyor olabilir.",
            "Mete Han'la başlayan onlu düzen İslamiyet öncesi Türk ordusunun temelini oluşturduğuna göre elinde kalan diğer terimin hangi döneme ait olduğunu düşünerek kararını ver.",
        ),
        _sc(
            "siklar_arasinda_kalma",
            "guided_retry",
            [
                {"role": "user", "content": "B şıkkı ile E şıkkı arasında kaldım. Eski Türkler sadece hafif silah mı kullanıyordu, kılıç kalkan yok muydu?"},
                {"role": "assistant", "content": "Süvari birliklerinin hızı ve hareket kabiliyeti için ok, yay ve mızrak gibi hafif silahlar temel tercih sayılır. Diğer şıktaki sistem ise savaş esirlerinden devşirilen maaşlı saray ordusudur; sence atlı bozkır ordusunun kendi döneminde mi yoksa daha sonraki İslam devletlerinde mi uygulanmıştır?"},
            ],
            "Savaş esirlerinden maaşlı saray ordusu kurmak daha sonraki yerleşik ve merkeziyetçi devletlere benziyor.",
            "Hafif silahların süvari ordusuyla uyumlu olduğunu görüp maaşlı saray askerlerinin daha sonraki döneme ait olduğunu ayırdığında iki seçenekten hangisinin İslamiyet öncesine uymadığı netleşiyor; buna göre seçimini yap.",
        ),
        _sc(
            "yanlis_gerekce",
            "guided_retry",
            [],
            "Türkler İslamiyet'ten sonra da ordu-millet anlayışını sürdürdüğü için sadece D şıkkı İslamiyet öncesine özgü değildir diye düşündüm.",
            "Ordu-millet anlayışının İslamiyet'ten sonra da sürmesi onun İslamiyet öncesinde var olduğu gerçeğini değiştirmez; soru ise İslamiyet öncesi Türk ordusunda hiç bulunmayan bir özelliği soruyor. Seçenekler arasında ilk Türk devletlerinde uygulanmamış olan düzeni tekrar ara.",
        ),
        _sc(
            "cozum_toparlama",
            "direct_explanation",
            [
                {"role": "user", "content": "Çözüm B şıkkıymış. Onlu sistem, ordu-millet ve gulâm farkını tek seferde kafama yerleştirebilir miyiz?"},
                {"role": "assistant", "content": "İslamiyet öncesi Türk ordusunda Asya Hun hükümdarı Mete Han'dan itibaren onlu teşkilat, atlı süvari ağırlığı, ok ve yay gibi hafif silahlar ile toplumun bütününü kapsayan ordu-millet anlayışı vardı. Gulâm sistemi ise savaş esirlerinden seçilerek veya satın alınarak sarayda yetiştirilen maaşlı askerî sınıfa verilen addır; Karahanlı, Gazneli ve Büyük Selçuklu gibi Türk-İslam devletlerinde uygulanmıştır."},
            ],
            "Tam oturdu şimdi: gulâm Türk-İslam dönemine ait olduğu için İslamiyet öncesinde yokmuş.",
            "Öyle; dönem farkı soruyu doğrudan çözüyor. Diğer dört şık İslamiyet öncesi Türk ordusunun temel özelliklerini yansıtırken B şıkkındaki gulâm sistemi İslamiyet'in kabulünden sonraki devlet teşkilatına aittir.",
        ),
    ],
}


def build_items(repo_root: Path) -> list[dict[str, Any]]:
    """Build and contract-validate the 72 multi-turn scenarios from the 12 v2 questions."""
    base_path = repo_root / "data/private/history-tutor-scenario-calibration-v2/items.jsonl"
    raw_rows = [json.loads(line) for line in base_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    base_by_qid: dict[str, dict[str, Any]] = {}
    ordered_qids: list[str] = []
    for row in raw_rows:
        qid = row["question_group_id"]
        if qid not in base_by_qid:
            base_by_qid[qid] = row
            ordered_qids.append(qid)

    if len(ordered_qids) != 12:
        raise ValueError(f"12 benzersiz soru bekleniyordu, bulunan: {len(ordered_qids)}")

    items: list[dict[str, Any]] = []
    for qid in ordered_qids:
        base = base_by_qid[qid]
        scenarios = SCENARIOS.get(qid, [])
        if len(scenarios) != 6:
            raise ValueError(f"{qid} için 6 senaryo gerekli, bulunan: {len(scenarios)}")
        seen_ev: set[tuple[str | None, Any, str]] = set()
        evidence: list[dict[str, Any]] = []
        for ev in list(base["teacher_only_evidence"]) + list(EXTRA_EVIDENCE.get(qid, [])):
            sig = (ev.get("source_id"), ev.get("page"), ev.get("quote", "").strip())
            if sig not in seen_ev:
                seen_ev.add(sig)
                evidence.append(ev)
        for sc in scenarios:
            item = {
                "id": f"scenario-calibration-v2:{qid}:{sc['scenario_situation']}",
                "question_group_id": qid,
                "question_form": base["question_form"],
                "scenario_situation": sc["scenario_situation"],
                "exam_state": "finished",
                "answer_visible": sc["answer_visible"],
                "source_opened_by_student": sc["source_opened_by_student"],
                "response_mode": sc["response_mode"],
                "student_visible": base["student_visible"],
                "teacher_only_evidence": evidence,
                "history": sc["history"],
                "learner_message": sc["learner_message"],
                "teacher_target": sc["teacher_target"],
                "review_status": "review_required",
                "revision_basis": "Dil ve veri seti sözleşmelerine göre 12 soru x 6 çok turlu senaryo kalibrasyonu.",
            }
            items.append(item)

    validate_items(items)
    return items


def validate_items(items: list[dict[str, Any]]) -> None:
    """Enforce language, leakage, diversity, and evidence contracts."""
    if not items:
        raise ValueError("boş veri kümesi")

    seen_ids: set[str] = set()
    seen_learner: set[str] = set()
    seen_teacher: set[str] = set()
    groups: dict[str, list[dict[str, Any]]] = {}

    for item in items:
        iid = item["id"]
        if iid in seen_ids:
            raise ValueError(f"yinelenen id: {iid}")
        seen_ids.add(iid)
        qid = item["question_group_id"]
        groups.setdefault(qid, []).append(item)

        q_text = item["student_visible"]["question"]
        if SOURCE_LEAK_RE.search(q_text):
            raise ValueError(f"soru kökünde kaynak sızıntısı: {iid}")
        if not item.get("teacher_only_evidence"):
            raise ValueError(f"eksik kanıt: {iid}")

        serialized = json.dumps(item, ensure_ascii=False)
        for forbidden_key in ('"correct_label"', '"answer_key"', '"explanation"'):
            if forbidden_key in serialized:
                raise ValueError(f"cevap anahtarı alanı sızdı: {iid} -> {forbidden_key}")

        mode = item["response_mode"]
        ans_vis = item["answer_visible"]
        if (mode == "guided_retry" and ans_vis) or (mode == "direct_explanation" and not ans_vis):
            raise ValueError(f"görünürlük ve mod uyumsuz: {iid}")

        learner = item["learner_message"].strip()
        target = item["teacher_target"].strip()
        if not learner or not target:
            raise ValueError(f"boş ileti: {iid}")
        if learner in seen_learner:
            raise ValueError(f"yinelenen öğrenci cümlesi: {iid}")
        if target in seen_teacher:
            raise ValueError(f"yinelenen öğretmen yanıtı: {iid}")
        seen_learner.add(learner)
        seen_teacher.add(target)

        assistant_turns = [t["content"] for t in item.get("history", []) if t.get("role") == "assistant"] + [target]
        for turn in assistant_turns:
            # A response may begin with a contextual “Evet” or “iyi yakaladın”
            # when it immediately explains the learner's concrete observation.
            # The shared runtime gate is the single source of truth for that
            # distinction.
            gate = socra_gate_check(turn, response_mode=mode, has_evidence=True)
            if "forbidden_canned_opener" in gate.reasons:
                raise ValueError(f"yasak kalıp açılış ({iid}): {turn[:60]}")
            if BULLET_OR_LIST_RE.search(turn):
                raise ValueError(f"madde/liste biçimi ({iid}): {turn[:60]}")
            if mode == "guided_retry":
                if ANSWER_LETTER_LEAK_RE.search(turn):
                    raise ValueError(f"guided_retry şık harfi sızdırdı ({iid}): {turn}")
                lowered = turn.casefold()
                for phrase in FORBIDDEN_GUIDED_PHRASES.get(qid, ()):
                    if phrase in lowered:
                        raise ValueError(f"guided_retry cevap ifadesi sızdırdı ({iid}, '{phrase}'): {turn}")

    for qid, group in groups.items():
        modes = {row["response_mode"] for row in group}
        if modes != {"guided_retry", "direct_explanation"}:
            raise ValueError(f"{qid} grubunda hem guided_retry hem direct_explanation olmalı: {modes}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[4])
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()

    out_dir = args.output_dir or (args.repo_root / "data/private/history-tutor-scenario-calibration-v2")
    items = build_items(args.repo_root)
    out_dir.mkdir(parents=True, exist_ok=True)
    items_path = out_dir / "items.jsonl"
    items_path.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items), encoding="utf-8")
    manifest = {
        "schema": SCHEMA,
        "training_allowed": False,
        "question_groups": len({x["question_group_id"] for x in items}),
        "records": len(items),
        "guided_retry_count": sum(1 for x in items if x["response_mode"] == "guided_retry"),
        "direct_explanation_count": sum(1 for x in items if x["response_mode"] == "direct_explanation"),
        "review_required": True,
        "reviewed_input": "v1 reviews + contract gates",
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

