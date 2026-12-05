"""Build the first human-review calibration set from the curated question bank."""
from __future__ import annotations
import argparse, json
from pathlib import Path

EXAMPLES = {
"licensed-c967d5b75aeb46545e47": ("Sened-i İttifak da Osmanlıyı toparlamak için yapılmış gibi geldi; o yüzden üçünü işaretledim.", "Sened-i İttifak devletle ayanlar arasındaki güç ilişkisini düzenler; milliyetçiliğin doğurduğu ayrılıkları azaltmaya dönük değildir. Burada farklı din ve toplulukları ortak Osmanlı kimliğinde buluşturmaya çalışan adımları ara: Tanzimat ile Islahat bu yüzden aynı grupta."),
"licensed-8c05d41746ed7dee4f2e": ("Üçü de önemli ama hangisinin yönetimle ilgili olduğunu ayıramadım.", "İlk iki madde durum tespiti yapıyor: tehlike var ve İstanbul görevini yapamıyor. Üçüncü madde çözümün kimin iradesiyle kurulacağını söylüyor; yönetim vurgusu orada."),
"licensed-ef48f852c33f23a043f5": ("Cihat denince sadece savaşmak geliyor aklıma; alplerin desteğiyle batıya ilerlemeyi bağlayamadım.", "Bu soruda tek tek savaş değil, izlenen yön ve dayanak önemli. Bizans'a karşı fetih, gazi ve alp desteği, batıya öncelik verme aynı gaza ve cihat çizgisini gösteriyor. Üç öncülü bu ortak amaç açısından yeniden birlikte düşün."),
"licensed-f539b31aa75fce44dedb": ("Erzurum Kongresi bölgesel diye son şık doğru olabilir sandım ama diğerleri de metinde var gibi.", "Toplanışı bölgesel olsa da kararlar yalnız doğu illerini anlatmıyor: işgale karşı bütün milletin savunması ve millî irade vurgulanıyor. Bu yüzden soru, metnin dışına taşan yargıyı arıyor; 'yalnızca' kelimesine dikkat et."),
"licensed-bf12eee57d878427fc25": ("Kilogram ve metre ekonomiyle ilgili diye devletçilik seçeneğine gittim.", "Ölçü birimlerinin değişmesi ekonomide devletin işletme kurması demek değil; uluslararası ortak ölçülere uyumu anlatıyor. Sorudaki düzenlemeleri tek tek yapıldıkları alanla eşleştir, sonra listede hiç desteklenmeyen yargıyı bul."),
"licensed-dd10c2f98e3c0c1dbe19": ("Manda ve himayenin reddi Amasya'da mıydı, Erzurum'da mıydı hep karışıyor.", "Amasya Genelgesi mücadeleyi milletin azim ve kararına bağlar, Sivas Kongresi için çağrı yapar ve örgütlerin dağılmamasını ister. Manda ve himayenin kesin reddi ise Erzurum ve Sivas kongrelerinin kararlarıyla bağlanır. Seçenekleri bu iki aşamaya ayır."),
"licensed-093cb03f89af2e0d9392": ("Savaş kazanılmışsa bunun askerî sonuç olması gerekmez mi? Londra Konferansı niye siyasi sayılıyor?", "Zafer cephede kazanıldı; Londra Konferansı ise karşı tarafın TBMM'yi görüşmeye çağırmasıdır. Yani savaşın ortaya çıkardığı diplomatik sonuçtur. Şıklarda cephedeki olayla masadaki gelişmeyi ayır."),
"authoring-019": ("Kastamonu adı geçince o şık bana yakın geldi; savaşın Osman Bey'e ne kazandırdığını kaçırdım.", "Burada yer adı sonuç değil, şöhretinin yayıldığı alanı anlatıyor. Zafer Osman Bey'i bölgede tanınan ve savaşçıların etrafında toplandığı güçlü bir bey hâline getiriyor. Seçimini savaşın ona kazandırdığı konuma göre yap."),
"authoring-057": ("Mecliste grup olması bana kavga ettikleri için oluşmuş gibi geldi.", "Farklı grupların bulunması önce kavga anlamına gelmez; Meclis toplumun değişik kesimlerinden ve farklı düşüncelerde milletvekillerinden oluşuyordu. Nedeni kişilerin çeşitliliğinde ara; sonuçlarıyla karıştırma."),
"licensed-904716d3400e348007ea": ("Refet Bele ile Ali Fuat Cebesoy arasında kaldım; Temsil Heyeti deyince Refet Bele daha yakın geldi.", "Soruda belirleyici olan Temsil Heyeti değil, Batı Anadolu Kuvayı Milliye komutanlığı görevi. Bu göreve Ali Fuat Cebesoy getirildi. Şimdi şıklara görev adıyla birlikte bir kez daha bak."),
"licensed-7fa53c36f78d55710342": ("Kabotaj Kanunu devlete ait bir iş gibi durduğu için devletçilikle eşleştirdim.", "Kabotaj Kanunu denizlerdeki ticari hakkı Türk milletine bağladığı için milliyetçilikle ilişkilidir; devletçilik ise ekonomide devletin düzenleyici ve girişimci rolünü anlatır. Eşleştirmeyi kanunun kime ve hangi alanda hak verdiğine göre yeniden kur."),
"licensed-6128c999fed9ed73769a": ("Onlu sistemle gulâm sistemi birbirine benzer askerî düzenler gibi geldi.", "İkisi de askerî terim ama aynı döneme ait değiller. Onlu sistem, atlı birlikler ve ordu millet anlayışı İslamiyet öncesi Türklerde görülür; gulâm sistemi sonraki İslam devletleriyle ilişkilidir. Şıklarda dönem ayrımını kullan."),
}

def main():
 p=argparse.ArgumentParser();p.add_argument('--repo-root',type=Path,default=Path(__file__).resolve().parents[4]);p.add_argument('--output-dir',type=Path);a=p.parse_args()
 rows={json.loads(x)['question_group_id']:json.loads(x) for x in (a.repo_root/'data/private/history-tutor-curated-question-bank-v1/questions.jsonl').read_text().splitlines()}
 out=[]
 for qid,(student,target) in EXAMPLES.items():
  row=rows[qid];out.append({'id':'scenario-calibration-v1:'+qid,'question_group_id':qid,'question_form':row['question_form'],'exam_state':'finished','answer_visible':True,'student_visible':row['student_visible'],'teacher_only_evidence':row['teacher_only_evidence'],'learner_message':student,'teacher_target':target,'review_status':'review_required'})
 d=a.output_dir or a.repo_root/'data/private/history-tutor-scenario-calibration-v1';d.mkdir(parents=True,exist_ok=True);(d/'items.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf-8');(d/'manifest.json').write_text(json.dumps({'schema':'eristem-history-tutor-scenario-calibration-v1','training_allowed':False,'records':len(out),'review_required':True},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()
