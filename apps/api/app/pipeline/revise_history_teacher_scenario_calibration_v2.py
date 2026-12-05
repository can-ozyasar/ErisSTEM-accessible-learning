"""Apply the user's calibration review to a multi-turn v2 scenario set."""
from __future__ import annotations
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[4]
SOURCE=ROOT/'data/private/history-tutor-scenario-calibration-v1/items.jsonl'
OUT=ROOT/'data/private/history-tutor-scenario-calibration-v2'

REVISIONS={
'licensed-c967d5b75aeb46545e47':([('assistant','Tanzimat ile Islahatın ortak hedefi sence ne olabilir?'),('user','Farklı toplulukları devlete bağlı tutmak olabilir.')],"Bu çıkarım II ve III'ü aynı çizgiye yerleştiriyor. Sened-i İttifak ise ayanlarla merkez arasındaki ilişkiyi düzenliyor; milliyetçiliğin doğurduğu ayrılıkları azaltmaya dönük değil. I'i bu ölçütle yeniden değerlendir."),
'licensed-8c05d41746ed7dee4f2e':([('assistant','İlk iki madde olayın durumunu anlatıyor; çözümü söyleyen maddeyi ayrı tutalım.'),('user','Üçüncü madde milletin kararından söz ediyor.')],"Yönetim vurgusu milletin kararında ortaya çıkıyor. İlk iki madde tehlikeyi ve İstanbul Hükûmetinin yetersizliğini anlatıyor. Seçimini buna göre daralt."),
'licensed-ef48f852c33f23a043f5':([('assistant','Cihat burada sadece tek bir savaş değil; inanç ve fetih anlayışıyla batıya yönelmeyi anlatıyor.'),('user','O zaman gazi ve alplerin desteği de bununla ilgili olabilir.')],"Gazi ve alp desteği bu anlayışın insan gücünü gösteriyor. Bizans'a karşı fetih ve batıya öncelik verilmesi de aynı yönü tamamlıyor. Üç öncülü aynı amaç etrafında birlikte düşün."),
'licensed-f539b31aa75fce44dedb':([('assistant','Soruda ' + '“yalnızca”' + ' sözüne özellikle bakalım.'),('user','Kararlarda bütün milletin savunmasından söz ediliyor.')],"Kongre bölgesel toplanmış olsa da kararları yalnız doğu illeriyle sınırlı değil. Metnin söylemediği yargıyı ararken 'yalnızca' sözü belirleyici olur."),
'licensed-bf12eee57d878427fc25':([('assistant','Ölçü birimlerini değiştirmekle devletçilik aynı şey mi, onu ayıralım.'),('user','Hayır, daha çok ortak ölçülere uyum gibi.')],"Kilogram, metre ve miladi takvim uluslararası uyumu; karma eğitim ise eğitimde eşitliği destekliyor. Listede bunlardan çıkarılamayan yargıyı bul."),
'licensed-dd10c2f98e3c0c1dbe19':([('assistant',"Amasya'nın söyledikleriyle kongrelerin kesin kararlarını ayırmayı deneyelim."),('user',"Amasya'da milletin kararı ve Sivas Kongresi çağrısı vardı.")],"Amasya mücadeleyi milletin iradesine bağlar, örgütlerin dağılmamasını ister ve Sivas için çağrı yapar. Manda ve himayenin kesin reddi ise daha sonraki kongre kararlarında yer alır; seçenekleri bu sıraya göre ele."),
'licensed-093cb03f89af2e0d9392':([('assistant','Zaferin cephedeki sonucu ile devletlerin verdiği diplomatik tepkiyi iki ayrı sonuç olarak düşün.'),('user','Konferansa çağrılmak diplomatik tepki oluyor.')],"Savaş alanındaki başarı karşı tarafı TBMM'yi muhatap almaya zorladı. Konferansa davet edilmek bu yüzden siyasi sonuç sayılır. Şıklarda masadaki gelişmeyi ara."),
'authoring-019':([],"Kastamonu burada sonucun kendisi değil, Osman Bey'in ününün nereye kadar yayıldığını anlatıyor. Sorunun istediği, zaferin ona kazandırdığı konum. Şıklarda yer adı yerine bu değişimi anlatan ifadeyi bul."),
'authoring-057':([('assistant','Farklı grupların oluşmasıyla kavga etmeyi aynı şey saymayalım.'),('user','Mecliste farklı kesimlerden insanlar vardı.')],"Asıl neden bu çeşitlilik. Meclis toplumun farklı kesimlerinden ve farklı düşüncelerde milletvekillerinden oluştuğu için gruplar ortaya çıktı. Seçimini sebebe göre yap."),
'licensed-904716d3400e348007ea':([('assistant','İsimleri Temsil Heyetiyle değil, sorudaki görevle ayıralım.'),('user','Görev Batı Anadolu Kuvayı Milliye komutanlığı.')],"Ölçütün görev olması doğru bir başlangıç. Temsil Heyetinde bulunmak tek başına yeterli değil; şıklarda bu görevle doğrudan bağ kuran ismi ara."),
'licensed-7fa53c36f78d55710342':([('assistant',"Kabotaj Kanunu'nun devlete değil, denizlerde kime hak verdiğine bakalım."),('user','Türk milletine ticari hak veriyor.')],"Bu yüzden milliyetçilikle ilişkilidir. Devletçilik, devletin ekonomideki girişimci ve düzenleyici rolünü anlatır. Eşleştirmeyi kanunun verdiği hak üzerinden yeniden kur."),
'licensed-6128c999fed9ed73769a':([('assistant','Terimler benziyor ama önce hangi döneme ait olduklarını ayıralım.'),('user','Onlu sistem eski Türklerdeydi, gulâm daha sonra geldi.')],"Aradığın ayrım dönem farkı. Onlu sistem, atlı birlikler ve ordu millet anlayışı İslamiyet öncesi Türklerde görülür; gulâm sistemi sonraki İslam devletleriyle ilişkilidir. Şıklarda dönem dışı olanı seç."),
}
rows=[json.loads(x) for x in SOURCE.read_text().splitlines() if x]
for row in rows:
 history,target=REVISIONS[row['question_group_id']]
 row['id']=row['id'].replace('v1:','v2:');row['history']=[{'role':a,'content':b} for a,b in history];row['teacher_target']=target;row['review_status']='review_required';row['revision_basis']='Kullanıcı kalibrasyon yorumları: akıcı dil, erken cevap yok, gerektiğinde çok turlu ilerleme.'
 # Bu kalibrasyon turu, deneme sonrası ilk yeniden deneme anını ölçer.
 # Öğretmen kavramı açar; doğru seçeneği veya kesin çözümü söylemez.
 row['exam_state']='finished';row['source_opened_by_student']=False;row['answer_visible']=False;row['response_mode']='guided_retry'
OUT.mkdir(parents=True,exist_ok=True)
(OUT/'items.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf-8')
(OUT/'manifest.json').write_text(json.dumps({'schema':'eristem-history-tutor-scenario-calibration-v2','training_allowed':False,'records':len(rows),'review_required':True,'reviewed_input':'v1 reviews'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
