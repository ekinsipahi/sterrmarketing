"""Turkish pages. Written for Turkish searchers, not translated line by line. The pages and the kinds of block are
those of en.py; which blocks a page has, and in which order, follows what people here ask.
The website pages are in tr_web.py, the guides in tr_guides.py and the one on opening a beauty salon, which only Turkish
has, in tr_salon.py; this file holds the rest and joins them.

Placeholders are the same as in en.py: {p_starter} {p_rising} {p_pro} (package prices, US dollars),
{r_starter} {r_rising} {r_pro} (typical follower ranges), {w_spark} {w_momentum} {w_dominance} (website plan
prices, in lira; shown "+ KDV"). The website plans are not paid online in Turkish: the visitor writes to us and
is invoiced.

House rules are those of en.py: numbers are typical ranges; likes, comments and views are only sold inside
packages; nobody chooses which posts get attention or which country followers come from; we never ask for the
password of an Instagram or TikTok account (an account here has its own, so say which one is meant); the delivery
network is "kendi ağımız"; no reply-time promise; no customer counts or invented reviews.

A block may carry "id" (an anchor other pages link to) and "to" + "to_label" (a button to another page)."""
from . import tr_guides, tr_salon, tr_web

CHROME = {
    "nav": {"home": "Ana sayfa", "promotion": "Instagram", "tiktok": "TikTok", "marketing": "İşletmeler için Instagram",
            "influencer": "İçerik üreticileri için",
            "websites": "Web sitesi", "local": "Yerel işletmeler", "plumbers": "Tesisatçılar", "electricians": "Elektrikçiler",
            "salons": "Kuaför ve berberler", "beauty": "Güzellik salonları", "guides": "Rehberler", "g_followers": "Instagram'da büyümek",
            "g_influencer": "Influencer nasıl olunur", "g_maps": "Google Haritalar", "g_cost": "Bir site kaça çıkar",
            "g_salon": "Güzellik salonu açmak", "contact": "İletişim", "about": "Hakkımızda", "terms": "Koşullar", "privacy": "Gizlilik"},
    "skip": "İçeriğe geç",
    "menu": "Menü",
    "close": "Kapat",
    "theme_to_light": "Açık temaya geç",
    "theme_to_dark": "Koyu temaya geç",
    "account": "Hesabım",
    "start": "Başla",
    "start_from": "Ayda {p_starter} ile başlayın",
    "tagline": "Yerel işletmelere Google Haritalar, web sitesi ve yapay zekâ yanıtlarıyla müşteri; Instagram ve TikTok'a gerçek insanlar.",
    "buybar": "Paketler ayda {p_starter} fiyatla başlar",
    "footer_social": "Instagram ve TikTok",
    "footer_websites": "Web siteleri",
    "footer_company": "Şirket",
    "footer_contact": "Bize ulaşın",
    "footer_legal": "Sterr Marketing, Sterr Technologies OÜ tarafından işletilir. Sicil numarası 17591465, Tornimäe tn 5, 10145 Tallinn, Estonya. Ödemeleri Stripe alır.",
    "google_reviews": "Google yorumlarımızı okuyun",
    "google_profile": "Google İşletme Profilimiz",
    "instagram_founder": "Instagram'da Dt. Ekin Sipahi",
    "whatsapp": "WhatsApp",
    "write_to_us": "Bize yazın",
    "faq_title": "İlk sorulan sorular",
    "related_title": "Okumaya devam edin",
    "breadcrumb_home": "Ana sayfa",
    "consent_text": "Hangi sayfaların işe yaradığını görmek için ziyaretleri Google Analytics ile saymak istiyoruz. Siz kabul etmedikçe hiçbir şey sayılmaz.",
    "consent_yes": "Kabul ediyorum",
    "consent_no": "Hayır, teşekkürler",
    "not_found_title": "Bu sayfa burada değil.",
    "not_found_text": "Adres değişmiş olabilir. En çok aranan sayfalar şunlar:",
    "lang_switch": "English",
    "plans_title": ("Bir ay, ", "üç boy."),
    "plans_lead": "Her paket aynı hizmettir, yalnızca gücü farklıdır: takipçi, beğeni, yorum ve izlenme birlikte, aynı gerçek insanlardan gelir.",
    "audience_section": ("Ödemeden önce bilin: ", "sizi gerçekte kim görecek."),
    "audience_section_lead": "Çoğu hizmet bunu gizler. Biz yayımlıyoruz; çünkü yanlış kitleden gelen bir takipçi, hiç gelmemiş bir takipçiden daha az işinize yarar.",
    "audience_points": ["Ağımızın son 30 gününden alınır.", "Ülkeyi kimse seçmez: gelen kitle budur.", "Kitlenizin dili burada küçük görünüyorsa önce bize yazın."],
    "closing_title": ("Hazır olduğunuzda başlayın. ", "Üç adım yeter."),
    "closing_text": "Paketi seçin, Google ile ya da e-postanızla hesabınızı açın, ödemeyi Stripe'ta yapın; Instagram ya da TikTok kullanıcı adınızı da orada yazarsınız. Dilediğiniz gün hesabınızdan iptal edersiniz.",
    "closing_web_title": ("Planlara bakın ", "ya da önce bize sorun."),
    "closing_web_text": "Bir plan seçip bize yazın, faturayla başlayalım; ya da önce WhatsApp'tan işletmenizi anlatın. İkisinde de yazdığınızı bir insan okur.",
    "closing_web_cta": "Planları görün: aylık {w_spark} + KDV",
    "web_plans_title": ("Üç plan. ", "Hepsi web sitenizle başlar."),
    "web_plans_lead": "Aylıktır. Reklam bütçesi ayrıdır; doğrudan Google'a ya da Meta'ya ödenir.",
    "web_start": "{name} ile başla",
    "web_ask": "{name} planını sorun",
    "web_start_note": "Önce hesabınız, sonra Stripe'ta güvenli ödeme. Aylık faturalanır, dilediğiniz an iptal edersiniz.",
    "web_ask_note": "Fiyatlar aylıktır ve + KDV'dir. Bize yazın, faturayla başlayalım.",
    "web_canceled": "Ödemeden ayrıldınız, hiçbir ücret alınmadı.",
    "web_hero_points_title": "Her planda olanlar",
    "work_title": ("Karar vermeden önce ", "açıp bakabileceğiniz işler."),
    "work_lead": "Bunlar bizim kurduğumuz ve işlettiğimiz siteler. Açıp gezin, sonra müşterilerimizin Google'da hakkımızda yazdıklarını okuyun.",
    "founder_eyebrow": "Bu işin arkasında kim var",
    "founder_title": ("Başında, ", "yazabileceğiniz biri var."),
    "founder_text": "Sterr Marketing'i 2026'da Dt. Ekin Sipahi kurdu; kendisi diş hekimidir. Bu sitede gördüğünüz klinik "
                    "sitelerini ve hasta platformunu ekibimiz kurdu ve işletiyor; Instagram ve TikTok büyütme işini ise bizzat kendisi "
                    "yürütüyor. Aklınıza takılan bir şey varsa, herhangi bir ödeme yapmadan önce ona Instagram'dan yazın.",
    "founder_role": "Kurucu",
    "verify_title": "Güvenmeden önce bizi kontrol edin",
    "verify_items": [
        ("Şirket", "Sterr Technologies OÜ, Tallinn, Estonya (AB). Sicil numarası 17591465."),
        ("Kuruluş", "2026"),
        ("Ödemeler", "Stripe alır. Kartınızı biz hiç görmeyiz."),
        ("Hesabınız", "Yalnızca kullanıcı adınız yeter. Burada kimse sizden Instagram ya da TikTok şifrenizi istemez."),
    ],
    # Bir platformun paket sayfasından ötekine giden yol (satın alma kutusunun sonunda).
    "other_platform": {"instagram": "Hesabınız TikTok'ta mı? Oradaki paketlere bakın",
                       "tiktok": "Hesabınız Instagram'da mı? Oradaki paketlere bakın"},
    # Paket sayfasının schema.org serviceType değeri: tek platform ya da ikisi (ana sayfa, içerik üreticileri).
    "service_type": {"instagram": "Instagram tanıtımı", "tiktok": "TikTok tanıtımı", "both": "Instagram ve TikTok tanıtımı"},
    # Cloudflare'ın bot kontrolü, sayfanın altındaki kutusunda (apps/core/turnstile.py).
    "ts_title": "Kısa bir kontrol",
    "ts_wait": "İnsan olduğunuz kontrol ediliyor. Basışınız birazdan iletilir.",
    "ts_ask": "İnsan olduğunuzu göstermek için kutuyu işaretleyin. Basışınız hemen ardından iletilir.",
    "ts_error": "Güvenlik kontrolü yüklenemedi. Sayfayı yenileyin ya da bize WhatsApp'tan yazın.",
    # --- guides -------------------------------------------------------------------------------------
    "guide_by": "Yazan",
    "guide_role": "Kurucu, Sterr Marketing",
    "guide_published": "Yayın tarihi",
    "guide_updated": "Güncelleme",
    "guide_points": "Kısaca",
    "guide_contents": "Bu rehberde",
    "guide_all": "Tüm rehberler",
    "guide_read": "Rehberi okuyun",
}

PAGES = {
    # ------------------------------------------------------------------------------------------------
    "home": {
        # Önce yerel işletmeler.
        "title": "Yerel İşletme Tanıtımı ve Google Haritalar | Sterr Marketing",
        "description": "Yerel işletmeler için telefonu çaldıran site, Google İşletme Profili, gerçek yorumlar ve yapay zekâ yanıtları. Aylık {w_spark} + KDV.",
        "eyebrow": "Yerel işletmeler için tanıtım",
        "h1": ("Yerel işletme tanıtımı, ", "gelen aramayla ölçülür."),
        "lede": "Yakınınızdaki biri sizin işinize ihtiyaç duyar. Bir haritaya, bir profile, bir siteye ve giderek daha sık bir yapay zekâ "
                "yanıtına bakar ve tek bir ismi arar. Dördünü de sizin için kurar ve işletiriz; o isim sizinki olabilsin diye. Gelen her "
                "arama ve mesaj, kontrol edebileceğiniz tek bir listeye düşer.",
        "points": ["Web siteniz baştan sona kurulur ve bakılır", "Google İşletme Profiliniz doğru kurulur",
                   "Gerçek müşterilerden, doğru şekilde istenen yorumlar", "90 günde müşteri gelmezse paranız iade"],
        "steps_title": ("İlk mesajınızdan ", "ilk yeni müşterinize."),
        "steps": [
            ("İşletmenizi anlatırsınız", "Ne yaptığınızı, nerede çalıştığınızı ve hangi işlerden daha çok istediğinizi. WhatsApp'tan, e-postayla ya da iletişim sayfamızdaki kısa notla."),
            ("Siteyi kurar, profili düzeltiriz", "Kendi alan adınızda web siteniz; doğru kategori, hizmetler, fotoğraflar ve çalışma saatleriyle bir Google İşletme Profili."),
            ("Yakındakiler sizi bulmaya başlar", "Reklamlar bugün arayanları getirir; profil, yorumlar ve site önümüzdeki aylar için birikmeye devam eder."),
            ("Gelenleri görürsünüz", "Her arama, mesaj ve talep tek bir listede; her ay bir rapor: neye mal oldu, ne işe yaradı, sırada ne değişecek."),
        ],
        "doors_title": ("İhtiyacınız olanla başlayın. ", "Gerisini biz yaparız."),
        "doors": [
            {"key": "local", "label": "Yerel bir işletme için", "title": "Telefonu çaldıran bir site",
             "text": "Site, Google İşletme Profili, yorumlar ve çevresindeki yapay zekâ yanıtları; her ay sizin için kurulur ve işletilir.",
             "price": "aylık {w_spark} + KDV ile başlar", "cta": "Planları görün"},
            {"key": "websites", "label": "Her küçük işletme için", "title": "Siteyi kuran ve müşteriyi getiren ekip",
             "text": "Web sitesini yazar, tasarlar, reklam ve içerikle ziyaretçi getirir, her talebi sayabileceğiniz bir listeye düşürürüz.",
             "price": "aylık {w_spark} + KDV ile başlar", "cta": "Fiyatın içinde ne var, görün"},
            {"key": "g_maps", "label": "Kendiniz yapın", "title": "Google Haritalar'a işletme ekleme",
             "text": "Bir Google İşletme Profilini nasıl kuracağınızı ve bakacağınızı, bir arkadaşımıza anlatır gibi adım adım.",
             "price": "Dt. Ekin Sipahi'nin rehberi", "cta": "Rehberi okuyun"},
            {"key": "promotion", "label": "Instagram hesabınız için", "title": "Instagram'da takip, beğeni ve yorum",
             "text": "Sabit aylık fiyatla hesabınızı kendi ağımızın ziyaretçilerine gösterir, takip etmelerini, beğenmelerini ve yorum yazmalarını rica ederiz.",
             "price": "ayda {p_starter} fiyatla başlar", "cta": "Nasıl işlediğini görün"},
            {"key": "tiktok", "label": "TikTok hesabınız için", "title": "TikTok'ta takipçi arttırma",
             "text": "Ağımızın ziyaretçileri bir ay boyunca profilinizle ve en yeni videonuzla karşılaşır. Kalıp kalmayacağına her biri kendisi karar verir.",
             "price": "ayda {p_starter} fiyatla başlar", "cta": "Bir ay ne getirir, görün"},
            {"key": "guides", "label": "Para harcamadan önce", "title": "Sade rehberler",
             "text": "Beş uzun yanıt: bir güzellik salonu açmak, haritaya girmek, bir sitenin fiyatı, büyüyen bir hesap ve bir markayla ilk anlaşma.",
             "price": "Kurucunun kaleminden", "cta": "Rehberleri okuyun"},
        ],
        "honest_title": ("Size söz vermeyeceklerimiz, ", "çünkü kimse yerine getiremez."),
        "honest": [
            ("“Google Haritalar'da ilk sıra”", "Haritada bir sırayı kimse satın alamaz, sipariş edemez. Google yerel sonuçları alaka, mesafe ve öne çıkma ölçütlerine göre sıraladığını söyler; biz değiştirebileceğiniz kısımlar üzerinde çalışırız."),
            ("“Yüzlerce beş yıldızlı yorum”", "Asla yorum yazmayız, satın almayız, yorum karşılığında bir şey teklif etmeyiz. Gerçek müşterilerinizin yorum bırakmasını kolaylaştırır, yanıtlamanıza yardım ederiz."),
            ("“Pazartesiye müşteri”", "Reklam aramaları hızlı getirebilir. Getirmeye devam eden bir profil ve site, aylarca süren düzenli bir iştir. Hangisinin hangisi olduğunu her ay söyleriz."),
        ],
        "faqs": [
            ("Sterr Marketing yerel bir işletme için ne yapar?", "Web sitenizi kurar ve ona müşteri getiren işi yürütürüz: Google İşletme Profiliniz, yorumlarınız, Google ya da Meta reklamları ve yapay zekâ asistanlarının sizi nasıl anlattığı. Gelen her arama ve mesaj tek bir listeye düşer; her ay bir rapor alırsınız."),
            ("Fiyatı ne kadar?", "Planlar aylık {w_spark} + KDV ile başlar; web sitesini, profil çalışmasını, CRM'in kurulmasını ve aylık çalışmayı kapsar. Reklam bütçesi ayrıdır ve doğrudan Google'a ya da Meta'ya gider."),
            ("Müşteri gelmezse ne olur?", "Sistem ilk 90 günde işletmenize müşteri getirmezse ödediğinizi iade ederiz."),
            ("Nasıl başlarım?", "Yerel işletme sayfasından bir plan seçip bize yazın, faturayla başlayalım; ya da önce WhatsApp'tan işletmenizi anlatın. Başlamadan önce doldurulacak bir brif yoktur; gerisini sonra sizinle birlikte ayarlarız."),
            ("Instagram ve TikTok'ta da çalışıyor musunuz?", "Evet. Hesabınızı sabit bir aylık fiyatla kendi ağımızı ziyaret eden gerçek insanlara gösterir, sizi takip etmelerini rica ederiz. Kararı kendileri verir. Instagram ya da TikTok şifrenizi asla istemeyiz."),
        ],
    },
    # ------------------------------------------------------------------------------------------------
    # The one Instagram page: what a package is, and each thing inside it (followers, likes, comments, engagement)
    # as a section with its own anchor. There is no page per metric. It is written for somebody who types
    # "instagram takipçi satın al" and is ready to pay: what the money buys, which package is enough, what to ask a
    # seller, how to see whether it worked, what to do before paying. The guide g_followers is for those who are not.
    "promotion": {
        "offer": "packages",
        "title": "Instagram Takipçi Satın Al: Aylık Paket, Sizi Seçen İnsanlar",
        "description": "Instagram takipçi satın al: profilinize insan getiririz, isteyen takip eder; beğeni ve yorum onlarla gelir. Ayda {p_starter} ile başlar, dilediğiniz gün iptal.",
        "eyebrow": "Instagram profilleri için aylık tanıtım",
        "h1": ("Instagram takipçi satın al: ", "bir ay boyunca, sizi görüp seçen insanlar."),
        "lede": "Instagram takipçi satın al diye arayınca önünüze fiyat listeleri çıkar: bini şu kadar, on bini bu kadar. Biz adet satmayız, "
                "bir ay satarız. Ay boyunca hesabınızı kendi ağımızı kullananlara gösterir, takip etmelerini, son gönderinizi beğenmelerini ve "
                "yorum yazmalarını rica ederiz. Gelen takipçi, profilinize bakıp buna kendisi karar vermiş bir insandır; beğeni ve yorum da "
                "takipçilerle birlikte gelir.",
        "points": ["Yalnızca gerçek insanlar: bot yok, yazılım yok", "Beğeni ve yorum, takip eden kişilerden", "Sabit aylık fiyat; dilediğiniz gün iptal"],
        "blocks": [
            {"kind": "prose", "id": "package", "title": ("Instagram etkileşim satın al: ", "takip, beğeni ve yorum aynı ziyaretten."),
             "paras": [
                 "Etkileşim, gönderinizi görüp tepki veren insandan doğar. Bir gönderinize takılıp sizi takip eden kişi, çoğunlukla o gönderiyi beğenen ve altına bir şey yazan kişidir. Bu, tek insanın tek kararıdır; parçalara bölüp ayrı ayrı satmayız. Beğeni ve yorum her paketin içindedir.",
                 "Kartlardaki rakamlar tipik ayların aralığıdır; çünkü kararı insanlar verir ve hiçbir ay ötekine benzemez. Ödemeniz onaylanınca profiliniz ağa girer, ilk rakamlar birkaç gün sonra panelinizde belirir.",
             ]},
            {"kind": "plans"},
            {"kind": "example", "id": "price", "title": ("Instagram takipçi fiyatları: ", "hangi hesaba hangisi yeter."),
             "lead": "Aynı aralık küçük hesapta çok, büyük hesapta az görünür. O yüzden önce cüzdanınıza değil, bugünkü takipçi sayınıza bakın.",
             "cols": ["", "Ayda", "Fark nerede", "Kime yeter"],
             "rows": [
                 ("Starter Creator", "{p_starter}", "En küçük boy; öteki ikisi bunun katlarıdır", "Takipçisi henüz 1.000'i bulmamış hesaba: aralığın alt ucu bile bugünkü sayıdan büyüktür"),
                 ("Rising Influencer", "{p_rising}", "Starter'ın iki katı aralık, iki katından az para", "Birkaç bin takipçisi olan ve düzenli paylaşan hesaba"),
                 ("Pro Influencer", "{p_pro}", "Rising'in iki katı aralık, yine iki katından az para; üstüne öncelikli yerleşim", "Takipçisi on binleri bulmuş hesaba: 50.000 takipçiniz varken Starter'ın üst ucu bunun onda birini bulmaz"),
             ],
             "note": "Instagram takipçi paketleri arasında kararsız kalırsanız küçüğünden başlayın. Bir ay sonra elinizde tahmin değil, kendi rakamlarınız olur."},
            {"kind": "compare", "id": "followers", "title": ("Gerçek insan mı, toplu paket mi: ", "elinizde ne kalır."),
             "lead": "Instagram takipçi arttırma adı altında iki ayrı hizmet satılır: biri on dakikada 10.000 hesap yollar, öteki profilinizi insanlara gösterir ve kararı onlara bırakır. Aradaki fark satır satır aşağıda.",
             "cols": ["", "Toplu takipçi paketleri", "Paketlerimizle gelenler"],
             "rows": [
                 ("Kimdirler", "Yazılım hesapları ve boş profiller", "Profilinizi görüp takip etmeyi seçen insanlar"),
                 ("Ne zaman gelirler", "Ödemeden dakikalar sonra", "Ay boyunca, gün gün"),
                 ("Sonra ne yaparlar", "Hiçbir şey", "Kimi beğenir, kimi yorum yazar, kimi izler"),
                 ("Sizden ne istenir", "Çoğu zaman şifreniz", "Kullanıcı adınız"),
                 ("Ertesi ay", "Yazılım hesapları silindikçe sayı erir", "Sürdürürseniz yeni insanlar gelir; bırakırsanız gelmiş olanlar, her takipçi gibi, istedikleri kadar kalır"),
             ]},
            {"kind": "list", "id": "where", "title": ("“Güvenilir takipçi satın al” diyen siteye ", "dört soru."),
             "lead": "Takipçi satan siteler birbirine benzer, verdikleri yanıtlar benzemez. Bize de sorun; [şirketi kimin yönettiğini ve bunu nasıl doğrulayacağınızı](about) ayrıca yazdık.",
             "items": [
                 ("Takipçiler nereden geliyor?", "Belirsiz yanıt çoğu zaman yazılım demektir. Bizimki bir yer: kendi sitelerimiz ve araçlarımız. Oradaki insan önce profilinizi görür, sonra karar verir."),
                 ("Beğeniyi takipçiden ayrı satıyor musunuz?", "Satıyorsa o beğeni, profilinize hiç uğramadan gelir; rakamları yan yana koyan herkes bunu görür."),
                 ("Kitleyi ödemeden önce görebilir miyim?", "Takipçisi insan olan satıcı, onların kim olduğunu da söyleyebilir. Biz son 30 günü dillere göre bu sayfada yayımlıyoruz."),
                 ("Daha az gelirse ne olur?", "Yazılım her zaman tam sayıyı tutturur. İnsanla çalışınca zayıf aylar olur; nasıl telafi edildiğini sorun. Biz farkı kaydeder, sonraki aylarda ek ücret almadan tamamlarız; o arada iptal etmiş olsanız da."),
             ]},
            {"kind": "prose", "id": "likes", "title": ("Instagram beğeni satın al, ", "yanında beğenen de gelsin."),
             "paras": [
                 "Bizden yalnızca beğeni alamazsınız. Profilinizi kime göstersek üç ricamız olur: takip, beğeni, yorum. Bu yüzden beğeni ve yorum takipçilerle birlikte, genelde benzer sayılarda gelir. Bunları saymayız, o yüzden rakam da yazmayız; tek bir gönderi için söz de vermeyiz.",
                 "Bunun size bir faydası var. Ayrı satılan beğeni, üstünde durduğu gönderiyle birlikte eskir; beğenen kişi sizi takip ediyorsa bir sonrakine de denk gelebilir. Kimisi son gönderide kalmaz, profilde aşağılara da bakar; en iyi gönderinizi göstermek istiyorsanız onu sabitleyin.",
             ]},
            {"kind": "prose", "id": "comments", "title": ("Instagram yorum satın al: ", "cümleyi kim yazıyor, önce onu sorun."),
             "paras": [
                 "Satın alınmış yorumu tanımak kolaydır: vergi hukuku üzerine bir gönderinin altında on tane “Harika paylaşım 🔥”. Listeden yorum satmayız, kimsenin yerine yorum yazmayız. Ziyaretçilerimizin yazdığı, kendi cümlesidir: fotoğraftaki ürünle ilgili bir soru ya da kendi dilinde bir söz.",
                 "Yorum da takipçiyle birlikte gelir, tek başına satılmaz. Ziyaretçilerimiz birçok ülkede yaşar, çoğu Türkçe yazmaz. Siz Türkçe yanıt verin; çeviri Instagram'da iki taraf için de bir dokunuş uzaktadır.",
             ]},
            {"kind": "prose", "id": "views", "title": ("Reels ve hikâye izlenmesi: ", "burada satılmaz."),
             "paras": [
                 "Satın alınan izlenme, kimsenin izlemediği bir videoda artan bir sayaçtır. Paketlerimizde izlenme, profilinize gelen insanlardan doğar: bir Reels videosu açar, onları tuttuğu kadar izler, sonra giderler. Buna sayı biçmeyiz; Keşfet'te ya da Reels sekmesinde bir yer için de söz vermeyiz. Instagram dışında kimse veremez.",
             ]},
            {"kind": "example", "id": "engagement", "title": ("Instagram etkileşim arttırma: ", "önce şu hesabı yapın."),
             "lead": "Etkileşim oranı, bir gönderideki beğeni ve yorum toplamının takipçi sayısına bölünmesidir. Aşağıdakiler, hesabı göstermek için seçilmiş yuvarlak sayılardır; bir ölçüm değildir.",
             "cols": ["", "Takipçi", "Gönderi başına beğeni + yorum", "Etkileşim oranı"],
             "rows": [
                 ("Önce", "2.000", "100", "%5,0"),
                 ("5.000 bot takipçiden sonra", "7.000", "100", "%1,4"),
                 ("İlk 2.000 gibi davranan 5.000 takipçiden sonra", "7.000", "350", "%5,0"),
             ],
             "note": "Ortadaki satır toplu takipçi paketidir: profilde daha büyük bir sayı, üçte ikiden fazla düşmüş bir oran. Satın alınan etkileşim, ancak takip eden insanla birlikte geldiğinde anlamlıdır; o da son satırdır."},
            {"kind": "prose", "title": ("Etkileşim veren takipçi, ", "ay sonunda nasıl belli olur?"),
             "paras": [
                 "Etkileşim veren takipçi, her gönderinize koşan takipçi değildir. Kendi takip ettiğiniz hesapları düşünün: geçen hafta kaçının gönderisini beğendiniz? Sizi takip edenler de öyledir; çoğu gün sessizdirler, bir gönderi ilgilerini çekince dokunur ya da yazarlar.",
                 "Bu yüzden tek bir gönderiye bakıp hüküm vermeyin. Paket başlarken son on gönderinizi açıp beğeni ile yorumun ortalamasını alın, ay biterken aynısını o ay paylaştıklarınız için yapın. Takipçiyle birlikte ortalama da yükseldiyse gelenler bakıyor demektir. Takipçi artmış, ortalama yerinde saymışsa nedenini satana sorun; satan biz olsak bile.",
                 "Ortalamayı panelimizde aramayın; orada yeni takipçi ve profil ziyareti sayılır. İşletme ya da içerik üreticisi hesabı kullanıyorsanız Instagram'ın İstatistikler ekranı, etkileşimin ne kadarının takipçilerden geldiğini ayrıca gösterir.",
             ]},
            {"kind": "compare", "id": "boost", "title": ("Gönderiyi öne çıkarmak mı, ", "profili tanıtmak mı?"),
             "lead": "Instagram'ın Öne Çıkar düğmesi ile bizim paketlerimiz farklı şeyler satın alır. Paranızın hangisine gittiğini bilin.",
             "cols": ["", "Instagram'ın Öne Çıkar düğmesi", "Aylık tanıtım paketimiz"],
             "rows": [
                 ("Neye para ödersiniz", "Tek bir gönderi için, açık artırmayla satılan reklam alanına", "Sabit fiyatlı bir aylık tanıtıma"),
                 ("Ne hazırlarsınız", "Gönderi, kitle, bütçe ve gün sayısı", "Kullanıcı adınız"),
                 ("İnsanlar sizi nerede görür", "Akışta ve Reels'te, “Sponsorlu” etiketiyle", "Kendi ağımızın içinde, uğramaya değer bir profil olarak"),
                 ("Neyi kontrol edebilirsiniz", "Erişimi ve tıklamayı, Instagram'ın kendi rakamlarında", "Günlük yeni takipçiyi ve ziyareti, ziyaretlerin geldiği ülkeleri"),
             ]},
            {"kind": "prose", "title": ("Profiliniz nerede gösterilir, ", "kime gösterilir."),
             "paras": [
                 "Kendi sitelerimizden ve araçlarımızdan oluşan, ayda 180'den fazla ülkeden 15.000'i aşkın ziyaretçisi olan bir ağ işletiyoruz (Kasım 2026 ölçümü). Tanıttığımız herkes bu ağı paylaşır. Ziyaretçiye bir öneri gösterebildiğimiz noktalarda ona bir profil öneririz. Ziyaretçi profile bakar ve karar verir; kimsenin yerine yazılım hareket etmez.",
             ]},
            {"kind": "audience"},
            {"kind": "list", "title": ("Kartı çıkarmadan önce ", "üç küçük hazırlık."),
             "items": [
                 ("Bugünkü rakamı yazın", "Takipçi sayınızı ve yukarıda anlattığımız ortalamayı bir yere not edin. Ay bitince neyin değiştiğini hafızanız değil, bu not söyler."),
                 ("Kullanıcı adı değişecekse şimdi değişsin", "Paket, ödeme sayfasında yazdığınız ada bağlanır. Ay ortasında değiştirirseniz bize haber verin; yoksa ziyaretçiyi artık kimsenin olmadığı bir adrese göndeririz."),
                 ("Telefonunuz yanınızda olsun", "Bankanız ödeme için çoğunlukla telefonunuza bir onay gönderir. Kartın internet alışverişine ve yurt dışı işlemlere açık olması gerekir; kapalıysa bankanızın uygulamasından açabilirsiniz."),
             ]},
            {"kind": "callout", "title": "Instagram büyütme işine para harcamadan mı başlamak istiyorsunuz?",
             "text": "Rehberimizden başlayın. Biyografiyi, ziyaretçinin ilk baktığı dokuz gönderiyi, Reels'i ve aranınca bulunmayı bu sırayla anlatır. Para değil zaman ister; aynı emek, sonradan bir paket eklediğinizde yeniden işinize yarar.",
             "to": "g_followers", "to_label": "Okuyun: Instagram'da adım adım büyümek"},
        ],
        "faqs": [
            ("Fiyatlar dolar, kartım TL. Ne ödeyeceğim, taksit var mı?", "Üç sabit fiyat var: ayda {p_starter}, {p_rising} ya da {p_pro}. Bankanız bunu ödeme günündeki kendi kuruyla liraya çevirir; bu yüzden karttan çekilen tutar her ay biraz oynayabilir. Bizde taksit yoktur, paket zaten ay ay ödenir. Üstüne bir şey eklemeyiz; başka birine ödenecek reklam bütçesi de yoktur."),
            ("Gelenler bir süre sonra takibi bırakır mı?", "Bir kısmı bırakır; o düğme satıcıda değil, takipçinin telefonundadır. “Düşmeyen takipçi satın al” ilanındaki sözü bu yüzden kimse tutamaz. Panelinizde bizden gelen yeni takipçiler ile hesabınızın güncel sayısı ayrı ayrı yazar; başlarken not ettiğiniz sayıyla yan yana koyunca kaçının kaldığını kabaca görürsünüz."),
            ("Instagram'da takipçi kazandıran hesaplar işe yarar mı?", "Çoğu “takip et, takip edelim” düzeniyle çalışır: karşı taraf sizi paylaştıklarınız için değil, karşılığını almak için takip eder; sonra susar ya da çıkar. Instagram takipçi artırma uygulamalarının çoğu da aynı takası sizin adınıza yapar, bunun için hesabınızla giriş yapmanızı ister. Biz böyle bir takas kurmayız, sizden kimseyi takip etmenizi istemeyiz."),
            ("“Organik takipçi satın al” kendi içinde çelişmiyor mu?", "Kelimenin dar anlamıyla evet: organik, para verilmeden gelen demektir; burada tanıtımın parasını siz verirsiniz. Satılmayan tek şey karardır: kişi profilinize bakar, takip eder ya da etmez. Bir satıcı “organik” derken bunu kastetmiyorsa kelime süstür. Hiç para vermeden [Instagram'da takipçi arttırma](g_followers) yolunu ise rehberimizde yazdık."),
            ("Gönderiyi ya da ülkeyi seçebilir miyim?", "Hayır. Beğeni ve yorumu son gönderiniz için rica ederiz, ziyaretçilerimiz de nerede yaşıyorsa orada yaşar. Umduğunuz bir şehir ya da ülke varsa söyleyin: oradan başlarız, sözünü vermeyiz."),
            ("“Instagram beğeni ve yorum satın al” yazdım, takipçi istemiyorum. Olur mu?", "Bizde olmaz; üçü aynı ziyaretten çıkar, biri ötekinden ayrılmaz. Takipçi sayınız size yetiyorsa paket almayın. Tek bir gönderiye bakılsın istiyorsanız yukarıdaki tabloda anlattığımız Öne Çıkar düğmesi o işe daha uygundur."),
            ("Hesabım için güvenli mi?", "Hesabınıza hiç giriş yapmayız, ona otomatik hiçbir şey dokunmaz. İnsanlar herkese açık bir profile gelir ve takip eder. Paket sürerken hesabın herkese açık kalması gerekir; kişisel ya da işletme hesabı olması fark etmez."),
            ("İki hesabım var, bir Instagram takipçi paketi ikisine yeter mi?", "Yetmez; bir paket tek bir kullanıcı adı içindir. İkinci hesap için panelinizden ikinci bir paket eklersiniz. İkisi aynı yerde durur; birini bırakıp ötekini sürdürebilirsiniz."),
            ("Ödeme nasıl oluyor, Apple Pay ya da Google Pay geçer mi?", "Önce burada Google ile ya da e-postanızla hesabınızı açarsınız, sonra Stripe'ın sayfasında ödersiniz; Instagram kullanıcı adınızı da orada yazarsınız. Kartınız telefonunuzda Apple Pay ya da Google Pay'e ekliyse onunla da olur, değilse kart bilgilerini elle girersiniz."),
        ],
        "related": ["marketing", "g_followers", "influencer"],
    },
    # ------------------------------------------------------------------------------------------------
    # The one TikTok page, for somebody who types "tiktok takipçi satın al": what happens after the payment, what the
    # first invoice holds, how to see whether the newcomers watch, how a package differs from TikTok's own Tanıt button,
    # and who should keep the money. The product is the one on the Instagram page, the text is not: NoTemplatedPages
    # measures what the two have in common. Likes, comments and views are sections with their own anchors; there is no
    # page per metric.
    "tiktok": {
        "offer": "packages",
        "title": "TikTok Takipçi Satın Al: Aylık Tanıtım, Kararı İzleyen Verir",
        "description": "TikTok takipçi satın al, beğeni ve yorum da yanında gelsin: sizi bir ay boyunca ağımızdaki insanlarla tanıştırırız. Paketler ayda {p_starter} ile başlar.",
        "eyebrow": "TikTok tanıtım",
        "h1": ("TikTok takipçi satın al: ", "bir ay boyunca yeni insanlarla tanışın."),
        "lede": "“TikTok takipçi satın al” bizde şu demek: profilinizi bir ay boyunca kendi ağımızın ziyaretçilerine gösterir, sizi takip "
                "etmelerini, son videonuza beğeni ve yorum bırakmalarını rica ederiz. Evet diyen takipçiniz olur, hayır diyen de çıkar. "
                "İnsanı yazılımdan ayıran da budur: yazılım hiç hayır demez.",
        "points": ["Tek aylık fiyat; beğeni ve yorum içinde", "Yalnızca kullanıcı adı yeter, TikTok şifrenizi istemeyiz",
                   "İptal dilediğiniz gün; ödediğiniz ay sonuna kadar sürer"],
        "blocks": [
            {"kind": "list", "title": ("TikTok'ta takipçi arttırma: ", "ödediniz, sırada ne var?"),
             "lead": "Tanışma görüşmesi yok, doldurulacak brif yok.",
             "items": [
                 ("Kullanıcı adınız zaten bizde", "Onu ödeme sayfasında yazdınız; hesap hakkında başka bir şey sormayız. Hesabın herkese açık olması gerekir, kilitli bir profil kimseye gösterilemez."),
                 ("İnsanlar uğramaya başlar", "Azar azar gelir, bütün aya yayılırlar. Paneliniz yeni takipçileri ve profil ziyaretlerini sayar; ilk rakamlar birkaç gün sonra belirir."),
                 ("Siz çekmeye devam edersiniz", "Her ziyaretçiden en yeni videonuzu izlemesini isteriz. Bu akşam paylaştığınız video, yarın gelenlerin karşısına çıkan videodur."),
             ]},
            {"kind": "prose", "id": "package", "title": ("Parasını ödediğiniz şey, ", "bir ay boyunca tanıştırılmaktır."),
             "paras": [
                 "TikTok'ta takipçi kasma işi iki türlü yapılır. Birincisinde hesap alırsınız: bir yazılım, siz daha sekmeyi kapatmadan sizi bin kez takip eder ve o hesapların hiçbiri bir video açmaz. “Tik tok takipçi satın al” yazınca çıkan tekliflerin çoğu böyledir. İkincisinde tanıştırmanın parasını öder, kararı tanıştığınız kişiye bırakırsınız.",
                 "Biz ikincisini yaparız. TikTok tanıtım paketlerimizde kesin bir sayı değil bir aralık yazması bundandır. Beğeni ve yorumun takipten ayrı satılmaması da: hepsi aynı ziyaretçiden gelir.",
             ]},
            {"kind": "plans"},
            {"kind": "list", "id": "price", "title": ("TikTok takipçi fiyatları: ", "ilk faturada ne var, ne yok."),
             "lead": "Fiyatlar yukarıdaki kartlarda, hepsi aylık. Abonelik sözünü duyan haklı olarak küçük yazıyı arar; o da burada.",
             "items": [
                 ("Tek satır", "Faturada yalnızca seçtiğiniz paket yazar: {p_starter}, {p_rising} ya da {p_pro}. Kurulum bedeli ya da reklam bütçesi diye ikinci bir satır yoktur; beğeni ve yorum da o tek satırın içindedir."),
                 ("Süre", "Ay, takvimle değil ödemenizle başlar: ayın 20'sinde ödediyseniz ertesi ayın 20'sine kadar sürer. İlk haftaya bakıp ayı hesaplamak için erkendir."),
                 ("Ekstredeki ad", "Kart ekstrenizde STERRMARKETING yazar; dolar tutarını bankanız o günkü kuruyla liraya çevirir. Ay sonunda “bu neydi?” diye bankayı aramanıza gerek kalmaz."),
                 ("İkinci ay", "Yenilenmeden üç gün önce e-posta göndeririz, son gün bir tane daha. İstemiyorsanız panelinizden iptal edersiniz; eski faturalarınız da oradadır."),
             ]},
            {"kind": "prose", "id": "comments", "title": ("TikTok yorum satın al: ", "yorumlar da videonun parçasıdır."),
             "paras": [
                 "TikTok'ta en iyi espriyi çoğu zaman videoyu çeken değil, altına yazan yapar; yorumlar da bu yüzden videonun devamı gibi okunur. On kez yazılmış “Çok doğru 😂” ise kalabalığın parayla toplandığını söyler.",
                 "Bizde yorum tek başına satılmaz; takipçilerle birlikte, genelde benzer sayılarda gelir. Ne yazılacağını biz de önceden bilmeyiz. Yazmayı kolaylaştırmak isterseniz videoda iki şey gösterip seçtirin: ketçap mı, mayonez mi? Bunun yanıtı her dilde tek kelimedir.",
             ]},
            {"kind": "prose", "id": "likes", "title": ("TikTok beğeni satın al, ", "kalbe dokunan da insan olsun."),
             "paras": [
                 "Beğeni için de kural aynı: ayrıca satılmaz, takiple birlikte gelir, sayısı da genelde benzerdir. TikTok'ta beğenilen video, beğenen kişinin kendi profilindeki kalpli sekmeye kaydolur; kişi, aklında kalanı sonra orada bulur. Yazılımın o sekmeyi açtığı görülmemiştir.",
                 "Kalmaya karar veren ziyaretçi, onu ikna eden videoyu çoğu zaman beğenir de; bu video sık sık sabitledikleriniz arasından çıkar. Kartlarda beğeni için rakam yoktur, tek bir video için söz de vermeyiz.",
             ]},
            {"kind": "prose", "id": "views", "title": ("İzlenme ve Keşfet: ", "bizden sayı beklemeyin."),
             "paras": [
                 "Bir video açan her ziyaretçi aynı zamanda bir izlenmedir. Bunları ne sayarız ne satarız. Sana Özel akışında, yani çoğu kişinin Keşfet dediği yerde neyin duracağına yalnızca TikTok karar verir; orada yer satan biri, kendisinin olmayan bir şeyi pazarlıyordur.",
             ]},
            {"kind": "list", "id": "followers", "title": ("TikTok'ta nasıl takipçi kazanılır: ", "kalmak için bir neden verin."),
             "lead": "Ziyaretçiyi getirmek bizim işimiz. Geldiğinde ne bulacağı sizin elinizde.",
             "items": [
                 ("Üç sabit video", "Sizi hiç tanımayan birinin de anlayacağı videoları seçin."),
                 ("Okunabilen kapaklar", "Profilde videolarınız üçerli sıralar halinde küçük resimlerdir. Dört büyük kelime, bulanık bir kareden daha çok şey anlatır."),
                 ("Tek konu", "Ekmek tarifi için gelip altında halı saha maçı bulan kişi, neyi takip edeceğini bilemez."),
                 ("Birkaç günde bir video", "İkinci hafta gelenler, ilk hafta gelenlerin görmediği bir şey bulmalı."),
             ]},
            {"kind": "prose", "title": ("Gelenler izliyor mu? ", "Bunu TikTok'un kendi ekranından okuyun."),
             "paras": [
                 "Etkileşim veren takipçi, videolarınıza geri dönen takipçidir. TikTok, her videonun istatistiklerinde izlenmelerin nereden geldiğini yazar: Sana Özel akışı, sizi takip edenlerin akışı, profiliniz, arama. Paket başlamadan önce son birkaç videonuzu açın; takipçilerden ve profilinizden gelen payı, toplam izlenmeyle birlikte bir yere yazın.",
                 "Ay sonunda yeni videolarda aynı iki satıra bakın. Büyümüşlerse gelenler takip etmekle kalmamış, izliyor da demektir. Takipçi artmış, bu satırlar yerinde kalmışsa sayı büyümüş, kitle büyümemiştir. Bizim panelimiz bunu saymaz, yalnızca yeni takipçiyi ve profil ziyaretini sayar. TikTok'un rakamı bizden bağımsızdır; zaten ona bakmalısınız.",
             ]},
            {"kind": "compare", "id": "promote", "title": ("TikTok tanıtım yapmanın iki yolu: ", "Tanıt düğmesi ve paketimiz."),
             "lead": "Tanıt (Promote) TikTok'un kendi düğmesidir: bir video, bir hedef ve bir bütçe seçersiniz, para bitene kadar video reklam olarak gösterilir. Biz başka bir iş yaparız; ikisi yan yana da yürür.",
             "cols": ["", "TikTok'un Tanıt düğmesi", "Aylık paketimiz"],
             "rows": [
                 ("Ne gösterilir", "Tek bir video", "Profiliniz, en üstte son videonuzla"),
                 ("Neye karar verirsiniz", "Her seferinde videoya, hedefe, kitleye ve bütçeye", "Kullanıcı adından sonra hiçbir şeye"),
                 ("Ne zaman biter", "Bütçe tükendiğinde", "İptal ettiğinizde; o zamana kadar her ay yenilenir"),
                 ("Ne zaman doğru seçim", "Zaten iyi giden ve izleyeni bir yere yönlendiren bir videonuz varsa", "Düzenli paylaşıyor ve hesabı daha çok kişi görsün istiyorsanız"),
             ]},
            {"kind": "prose", "id": "where", "title": ("Bu insanlar ", "nereden geliyor?"),
             "paras": [
                 "Kendi sitelerimizden ve araçlarımızdan. Bir ayda 180'den fazla ülkeden 15.000'den fazla kişi buralara uğruyor (Kasım 2026 ölçümü). Bu, ağın tamamıdır; hiçbir profil hepsini almaz. Bir şey önerebildiğimiz yerde profil öneririz, paketiniz sürerken sizinki de onların arasındadır.",
                 "Ülke sipariş edilemez. Ziyaretçilerin çoğu Türkçe konuşmaz; dillerin payı hemen aşağıda yazıyor. İzleyicilerinizin belli bir yerden gelmesini umuyorsanız bunu bize söyleyin: önce orada deneriz, söz vermeyiz.",
             ]},
            {"kind": "audience"},
            {"kind": "list", "title": ("Kimler ", "parasını cebinde tutmalı."),
             "items": [
                 ("Videosu olmayan hesaplar", "Boş profil, ziyaretçiyi dolu profille aynı fiyata geri çevirir. Önce on video koyun."),
                 ("Belli bir güne belli bir sayı isteyenler", "Kimin hangi gün uğrayacağı belli olmaz. Cumaya rakam yetiştirmek için doğru adres biz değiliz."),
                 ("Müşterisi tek bir semtte olan dükkânlar", "Ziyaretçilerimiz birçok ülkede yaşıyor. Yan sokaktaki insana haritadaki kayıt ve bir web sitesi daha kolay ulaşır."),
             ],
             "to": "local", "to_label": "Yerel dükkânlar için: web sitesi ve Google Haritalar"},
            {"kind": "callout", "title": "Hesap hazır mı, emin değil misiniz?",
             "text": "Ödemeden önce bize yazın ve hangi hesap olduğunu söyleyin. Bir ziyaretçinin gözüyle bakar, önce neyi düzelteceğinizi anlatırız; yanıt bir ay beklemek olsa bile.",
             "to": "influencer", "to_label": "Markalar küçük bir hesapta neye bakar"},
        ],
        "faqs": [
            ("Takipçi satın aldım diye hesabım kapanır mı?", "O kararı TikTok verir, onun adına söz veremeyiz. Kendi payımıza şunu söyleyebiliriz: hesabınıza girmeyiz, sizin adınıza kimseyi takip etmeyiz, yazılımla takip göndermeyiz. Profilinizi açıp takip düğmesine basan, bunu kendi hesabıyla yapan bir insandır."),
            ("TikTok takipçi arttırma siteleri neden şifre istiyor?", "Çoğu zaman sizin hesabınızı da işe koşmak için: giriş yaptığınız an hesabınız tanımadığınız kişileri takip etmeye başlar. Takipçi aldığınızı sanırken takipçi olursunuz. Bize ödeme sayfasında yazdığınız kullanıcı adı yeter; bizim adımıza TikTok şifrenizi soran olursa o biz değiliz."),
            ("“TikTok beğeni ve takipçi satın al” paketlerinde iki rakam yazar, sizde neden tek?", "İki rakam çoğu zaman iki ayrı yazılım demektir: biri takip eder, öteki beğenir, ikisi de izlemez. Bizde ikisi tek bir ziyarette istenir. Takip için bir aralık verebiliyoruz, çünkü onu sayıyoruz. Beğeni genelde benzer sayılarda gelir ama onu saymıyoruz; saymadığımız şeye rakam yazmayız."),
            ("Para ödemeden TikTok'ta takipçi arttırma olur mu?", "Olur. Tek konuda haftada birkaç kez paylaşın; ilk iki saniye videonun neyle ilgili olduğunu göstersin. Yorumlara yanıt verin, izleyicilerinizin zaten baktığı hesaplarla Düet yapın. Bizim sattığımız, bunları yapan bir hesaba fazladan ziyaretçidir."),
            ("TikTok'ta nasıl 1000 takipçi olunur?", "Belli bir sayıya söz veren paketimiz yok. Starter tipik bir ayda {r_starter} yeni takipçi getirir; düzenli paylaşan bir hesap için 1.000 çoğunlukla ilk ayın içindedir. Kimin canlı yayın açabileceğine ise takipçi sayısına ve yaşa bakarak TikTok karar verir."),
            ("TikTok hesap satın alma daha kolay bir yol mu?", "İlk gün öyle görünür. Ama hesabı kedi videolarıyla büyüten kişi gider, takipçiler kedi beklemeye devam eder; siz araba anlatınca birer birer çıkarlar. Biz hesap alıp satmayız, var olan hesabınıza insan getiririz."),
            ("Gelen takipçiler kalır mı?", "Bunlar insan: kimi kalır, kimi bir gün takibi bırakır. Onları tutan şey bir sonraki videodur."),
            ("Bir ay sonra bırakırsam ne olur?", "Bir daha ücret alınmaz, başlamış ay da yarıda kesilmez. Ay, aralığının altında bittiyse eksik takipçiler ek ücret alınmadan yine gelir."),
            ("Kart numarasını elle yazmadan ödeyebilir miyim?", "Kartınız telefonunuzda Apple Pay ya da Google Pay'e ekliyse evet; değilse bir kez elle yazarsınız. Ödemeyi Stripe alır; ondan önce sitemizde Google ile ya da e-postanızla hesabınızı açarsınız."),
        ],
        "related": ["influencer", "g_influencer", "about"],
    },
    # ------------------------------------------------------------------------------------------------
    # For businesses. The searchers of "sosyal medya danışmanlığı" want to hear what to do with their account: the
    # page says it (what the first row must show, who should wait) and sells the monthly package, not hours.
    "marketing": {
        "offer": "packages",
        "title": "Sosyal Medya Danışmanlığı ve Instagram Tanıtımı, Aylık",
        "description": "Sosyal medya danışmanlığı, Instagram için: yazın, profilinizin eksiğini söyleyelim; sonra ağımızdan insan getirelim. Ayda {p_starter}, sözleşme yok.",
        "eyebrow": "İşletmeler için Instagram",
        "h1": ("Sosyal medya danışmanlığı: ", "önce profil, sonra her gün yeni insanlar."),
        "lede": "Sosyal medya danışmanlığı çoğu zaman saatle satılır: içerik takvimi, strateji toplantısı, ay sonunda bir PDF. Biz yalnızca "
                "Instagram'a bakarız ve saat satmayız. Başlamadan önce yazarsanız profilinizde neyin eksik olduğunu söyleriz. Başlayınca gün "
                "gün kendi ağımızdan insanları işletme profilinize getirir; takip, beğeni ve yorum rica ederiz. Yanıtı onlar verir.",
        "points": ["Tek aylık fiyat; sözleşme yok, reklam bütçesi yok", "Hesap sizde kalır: kimse şifre istemez", "Takipçi ve profil ziyareti, gün gün sayılır"],
        "blocks": [
            {"kind": "list", "title": ("Bu hizmet nedir, ", "ne değildir."),
             "lead": "Ödemeden önce bilmek, ikinci ayda öğrenmekten iyidir.",
             "items": [
                 ("Kitledir", "Profilinizi kendi ağımızda gösteririz; insanlar sizin gibi bir işletmeyi akışlarında isteyip istemediklerine karar verir."),
                 ("Instagram yönetimi değildir", "Paylaşım yapmayız, açıklama yazmayız, mesajlara yanıt vermeyiz. Burada kimse hesabınıza giriş yapamaz; çünkü şifre kimsede yoktur."),
                 ("Reklam yönetimi değildir", "Hiçbir şey Reklam Yöneticisi'nden geçmez. Ayrıca reklam veriyorsanız ikisi birbirine karışmaz."),
                 ("Ölçülür", "Paneliniz yeni takipçileri ve profil ziyaretlerini her gün için sayar, ziyaretlerin geldiği ülkeleri de yazar."),
             ]},
            {"kind": "list", "title": ("İşletmeniz için sosyal medya pazarlama: ", "ziyaretçi önce neyi görmeli."),
             "lead": "Bir restoranın ziyaretçisi ile bir emlak ofisinin ziyaretçisi aynı şeyi aramaz. Ziyaretçiyi kim gönderirse göndersin, profilinizin ilk sırası işini yapmak zorundadır.",
             "items": [
                 ("Restoran ve kafe", "Yemekler, sonra salon; çalışma saatleri biyografide. Ziyaretçi iki gönderiden sonra ne sipariş edeceğini bilmeli."),
                 ("Kuaför ve berber", "Gerçek müşterilerde bitmiş işler, yakın tarihli, yanında bir randevu bağlantısı. Kesimi beğenen, nerede yaptıracağını merak eder."),
                 ("Emlak ofisi", "Evler ve onları gezdiren kişi. On kısa videodan tanınan bir yüzü aramak, bir logoyu aramaktan kolaydır."),
                 ("Diş hekimi ve klinik", "Ekip, odalar ve hastaların sormaya çekindiği sorulara açık yanıtlar. Kurucumuz diş hekimidir, bunu ona sorun."),
             ]},
            {"kind": "compare", "title": ("Bir işletmenin Instagram için para ödediği üç yol, ", "yan yana."),
             "lead": "Her biri farklı bir sorunu çözer. Birçok işletme birden fazlasını kullanır.",
             "cols": ["", "Aylık ajans sözleşmesi", "Instagram reklamları", "Bizim aylık paketimiz"],
             "rows": [
                 ("Neye para ödersiniz", "Saate: içerik, paylaşım, raporlama", "Açık artırma fiyatıyla reklam alanına", "Profilinize gelen gerçek insanlara"),
                 ("Ne kadar tutar", "Aylık bir ücret; çoğu zaman en az süre şartıyla", "Sizin belirlediğiniz bütçe ve onu yürütme emeği", "Ayda {p_starter} ile {p_pro} arası"),
                 ("Neyi teslim edersiniz", "Çoğunlukla hesaba erişim", "Bir reklam hesabı ve ödeme yöntemi", "Kullanıcı adınız"),
                 ("Size ne kalır", "İçeriği onaylamak", "Reklamları hazırlamak, rakamları izlemek", "Her zamanki gibi paylaşım yapmak"),
                 ("Nasıl ayrılırsınız", "Sözleşme ne diyorsa öyle", "Kampanyayı kapatırsınız", "Panelinizdeki tek düğmeyle"),
             ]},
            {"kind": "plans"},
            {"kind": "list", "title": ("Bir ay nasıl geçer, ", "sizin tarafınızdan."),
             "items": [
                 ("İlk gün", "Paketi seçer, hesabınızı açar, Stripe'ta ödersiniz; kullanıcı adını da orada yazarsınız. Ödeme onaylandığında profiliniz ağa girer."),
                 ("Her gün", "Ziyaretçiler küçük sayılarla gelir ve ilk gördüklerine tepki verir. Siz her zamanki gibi paylaşırsınız."),
                 ("Dilediğiniz an", "Panel, elinizdeki rakamlara önümüzdeki 30 gün için bir tahmin de ekler."),
             ]},
            {"kind": "prose", "title": ("Kimin işine yarar, ", "kim beklemeli."),
             "paras": [
                 "Profili ne sattığını zaten gösteren işletmenin işine yarar: bir yabancı, birkaç saniyede bunun ne olduğunu anlar. İçinde hiçbir şey olmayan hesap aynı ziyaretçiyi geri çevirir. Son gönderiniz bahardan kalmaysa önce iki hafta paylaşım yapın, sonra başlayın.",
                 "Başlamadan önce aşağıdaki grafiğe bakın. Ziyaretçilerimiz birçok ülkeden gelir ve çoğunlukla orada görünen dilleri konuşur. Müşterilerinizin hepsi tek bir şehirdeyse, yerel bir web sitesi ve Google Haritalar size daha çok yarar.",
             ],
             "to": "local", "to_label": "Yerel işletmeler için: web sitesi ve Google Haritalar"},
            {"kind": "audience"},
            {"kind": "callout", "title": "Instagram'dan fazlası mı gerekiyor?",
             "text": "Web sitesi planlarımızda siteyi kurar, reklam ve içerikle ziyaretçi getirir, CRM'i kurar ve işletmenin Google'da, Haritalar'da ve yapay zekâ yanıtlarında bulunmasını sağlarız. İvme planından itibaren organik Instagram büyümesi de buna dahildir.",
             "to": "websites", "to_label": "Web sitesi planlarını görün"},
        ],
        "faqs": [
            ("Sosyal medya danışmanlığı fiyatları neye göre değişir?", "Çoğu yerde saate ya da sözleşmeye göre: kaç toplantı yapılacağı ve içeriği kimin üreteceği fiyatı belirler. Bizde yalnızca paketin büyüklüğü değişir: ayda {p_starter}, {p_rising} ya da {p_pro}. Başlamadan önceki görüşü ayrıca faturalamayız."),
            ("Instagram yönetimi yapıyor, bizim adımıza paylaşıyor musunuz?", "Hayır. Şifre olmadan paylaşım yapamaz, yanıt yazamaz, hiçbir şeyi değiştiremeyiz; şifreyi de hiç istemeyiz. Hesabı siz yönetirsiniz, biz ona insan getiririz."),
            ("Instagram'da reklam veriyor musunuz?", "Bu hizmetin içinde hayır. Google ve Meta reklamları web sitesi planlarımızın parçasıdır; kitlenin yanında telefon ve randevu da isteyen işletmeler içindir."),
            ("Instagram işletme hesabı gerekir mi?", "Gerekmez, kişisel hesapla da başlayabilirsiniz. Yine de geçmenizi öneririz: profile iletişim düğmesi ekler ve İstatistikler'i açar. Bizim için tek şart, hesabın herkese açık kalmasıdır."),
            ("Bir ülke ya da şehir seçebilir miyiz?", "Sipariş olarak hayır. Müşterilerinizin nerede olduğunu söyleyebilirsiniz; oradan başlarız, sonucun sözünü vermeyiz. Diliniz grafikte yoksa ödemeden önce bize yazın."),
        ],
        "related": ["promotion", "websites", "local"],
    },
    # ------------------------------------------------------------------------------------------------
    # For creators: the packages as the step before "influencer işbirliği". Sold for both platforms (the switch in
    # the buy box). "Influencer nasıl olunur" belongs to the guide g_influencer.
    "influencer": {
        "offer": "packages",
        "title": "Influencer İşbirliği: Markalar Yazmadan Önce Gerçek Kitle",
        "description": "Influencer işbirliği kitleyle başlar: Instagram ya da TikTok profilinizi gerçek insanlara gösterir, takip rica ederiz. Ayda {p_starter}, komisyon yok.",
        "eyebrow": "İçerik üreticileri için",
        "h1": ("Influencer işbirliği ", "önce kitleyle başlar."),
        "lede": "Çoğu ajans, kitlesi hazır içerik üreticileriyle sözleşme yapar ve her influencer işbirliği üzerinden pay alır. Biz ondan önceki "
                "adımda, kitlenin kendisinde çalışırız. Anlaşmalara aracılık etmeyiz, komisyon almayız. Aylık bir fiyatla Instagram ya da "
                "TikTok profilinizi gerçek insanlara gösterir, takip etmelerini rica ederiz. Takip edenler, sonraki her anlaşmanın dayandığı kitledir.",
        "points": ["Komisyon yok, sözleşme yok, münhasırlık yok", "Beğenisi ve yorumuyla birlikte gerçek kişiler", "Hesap da, yaptığınız her anlaşma da sizde kalır"],
        "blocks": [
            {"kind": "list", "title": ("Markalarla işbirliği nasıl yapılır: ", "önce şu dört şeye bakılır."),
             "lead": "Takipçi sayısı fark edilmenizi sağlar. Mesajın gönderilip gönderilmeyeceğini bunlar belirler.",
             "items": [
                 ("Takipçiler gerçek mi", "Ani bir sıçrama, hiç gönderisi olmayan takipçiler, emojiden ibaret bir yorum bölümü: ajansların ilk aradığı şeylerdir."),
                 ("Büyüklük değil, tepki", "Beğeni ve yorumun takipçi sayısına oranı. İnsanların yanıt verdiği küçük bir hesap, marka için sessiz büyük bir hesaptan değerlidir."),
                 ("Kitle kim", "Nerede yaşıyorlar, hangi dili konuşuyorlar. Tek bir ülkede satış yapan marka, takipçilerin de orada olmasını ister."),
                 ("Hesabın bir konusu var mı", "Marka, belirli bir grup insanın önünde yer satın alır. Hangi grup olduğunu görebilmesi gerekir."),
             ]},
            {"kind": "prose", "title": ("Bir içerik üreticisi için ne yaparız, ", "neye dokunmayız."),
             "paras": [
                 "Profilinizi kendi ağımızın içinde tanıtırız. İnsanlar görür, takip, beğeni ve yorum rica ederiz, bir kısmı evet der. Büyüme de büyümeye benzer: bir gecede sıçrama olmaz, tepki kitleyle birlikte artar, yorumlar tam cümlelerle yazılır.",
                 "Markalarla pazarlık etmeyiz, hesaba da dokunmayız. Bir marka size yazdığında anlaşma sizindir. Bu sayfadaki grafik ağımızda kimlerin olduğunu dillere göre gösterir; belirli bir ülkedeki markalarla çalışmak istiyorsanız ödemeden önce ona bakın.",
             ]},
            {"kind": "example", "title": ("Yol ne kadar sürer: ", "1.000, 5.000 ve 10.000 takipçi."),
             "lead": "Hiçbir paket bir sayı için söz veremez. Her birinin tipik bir aylık aralığı vardır; aşağı yukarı ne bekleyeceğinizi o söyler.",
             "cols": ["Hedefiniz", "Uygun paket", "Tipik olarak ne kadar sürer"],
             "rows": [
                 ("1.000 takipçi", "Starter Creator", "Çoğunlukla ilk ay içinde"),
                 ("5.000 takipçi", "Rising Influencer", "Tipik bir seyirde bir ila üç ay"),
                 ("10.000 takipçi", "Pro Influencer", "Tipik bir seyirde bir ila üç ay"),
             ],
             "note": "Her paketin tipik aylık aralığından hesaplanmıştır. Aralığının altında biten ödenmiş bir ay bakiye bırakır; bunu sonradan, ek ücret almadan teslim ederiz."},
            {"kind": "plans"},
            {"kind": "list", "title": ("İlk işbirliği ", "nereden gelir."),
             "lead": "Kimse sizin adınıza bir anlaşma sipariş edemez. Ama ilkine evet demeyi kolaylaştırabilirsiniz.",
             "items": [
                 ("Zaten kullandığınız ürünler", "Onları paylaşın ve markayı etiketleyin. Sizinle çalışmanın neye benzediğini, kimse para ödemeden önce gösterir."),
                 ("Kendi yazdığınız bir mesaj", "Influencer işbirliği yapan markalar her zaman büyük değildir; küçüklerin içerik üreticisi arayan bir ekibi olmaz. Konuşmayı açmaya iki gönderiniz ve tek bir fikir yeter."),
                 ("Tek sayfalık rakamlar", "Kitlenizin yaşı, ülkeleri ve dilleri, bir gönderinin ortalama beğenisi ve yorumu. Sorulacağını bilerek hazır tutun."),
             ]},
            {"kind": "audience"},
            {"kind": "callout", "title": "“Influencer olmak istiyorum” diyor, sıfırdan mı başlıyorsunuz?",
             "text": "O zaman ilk iş profilin kendisidir: bir konu, bir biyografi, sürdürebileceğiniz bir tempo. Rehberimiz bunu sırasıyla anlatır; ilk marka yazdığında ne diyeceğiniz de içindedir.",
             "to": "g_influencer", "to_label": "Okuyun: influencer nasıl olunur"},
        ],
        "faqs": [
            ("Influencer işbirliği başvuru formunuz var mı?", "Hayır; çünkü marka anlaşması dağıtmıyoruz. İçerik üreticilerini temsil etmez, onların adına pazarlık yapmayız. Biz kitle üzerinde çalışırız; onunla yaptığınız her anlaşma sizindir."),
            ("Küçük bir hesapla ilk işbirliğimi nasıl alırım?", "Tek bir konuda kalın, zaten kullandığınız ürünleri gösterin ve biyografiye bir e-posta adresi yazın. Küçük hesaplarla çalışan marka yanıt veren takipçi arar; gönderilerinizin altındaki gerçek yorumlar, sessiz büyük bir sayıdan çok işinize yarar."),
            ("TikTok'ta markalarla çalışmak farklı mı?", "Bakılan şeyler aynıdır. TikTok'ta önce videolar konuşur; bir ürünü nasıl anlatacağınızı gösteren üç videoyu sabitleyin. TikTok'un, markaların içerik üreticisi aradığı kendi pazaryeri de vardır; giriş koşullarını kendisi belirler."),
            ("Mikro influencer sayılmak için takipçi sınırı ne?", "Herkesin kullandığı tek bir sınır yok. Konusu net küçük hesaplara, büyümelerinden çok önce ürün ve ücretli paylaşım teklif edilir; kitlesi sessiz büyük hesaplar ise es geçilir."),
            ("Markalar bu takipçileri gerçek görür mü?", "Profilinizi görüp takip etmeyi seçmiş gerçek insanlardır. Bir marka nasıl büyüdüğünüzü sorarsa tam olarak bunu söyleyebilirsiniz: gerçek insanlara yapılan ücretli tanıtım."),
            ("Komisyon alıyor musunuz?", "Hayır. Ne kazanırsanız kazanın, aylık paket fiyatını ödersiniz; başka hiçbir şey ödemezsiniz."),
        ],
        "related": ["promotion", "tiktok", "g_influencer"],
    },
    # ------------------------------------------------------------------------------------------------
    "about": {
        "title": "Sterr Marketing Hakkında: Kim Yönetiyor, Nasıl Doğrulanır",
        "description": "Sterr Marketing'i 2026'da Dt. Ekin Sipahi kurdu; Tallinn'deki Sterr Technologies OÜ işletiyor. Kimiz, nasıl çalışırız, bizi nereden doğrularsınız.",
        "eyebrow": "Hakkımızda",
        "h1": ("Küçük bir ekip, ", "yazabileceğiniz bir kurucu."),
        "lede": "Sterr Marketing iki iş yapar. Yerel işletmelere web sitesi, Google İşletme Profili ve yapay zekâ yanıtlarında anlatılma biçimiyle müşteri getirir; "
                "Instagram ve TikTok hesaplarını da kendi ağımızdaki gerçek insanlara gösterir. "
                "2026'da Dt. Ekin Sipahi tarafından kuruldu; Avrupa Birliği'nde kayıtlı bir şirket olan Sterr Technologies OÜ tarafından işletiliyor.",
        "story_title": ("Sterr ", "nereden geliyor."),
        "story": [
            "Ekin Sipahi diş hekimidir; Sterr de ona en yakın projelerle başladı. Arkasındaki ekip, klinik web sitelerini ve 16 dilde talep alan hasta platformu dentaltourism.tr'yi kurdu ve işletiyor.",
            "Sterr Marketing aynı işi herkese sunar: müşteri getirme çalışmasıyla birlikte gelen web siteleri ve bizzat Dt. Ekin Sipahi'nin yürüttüğü Instagram ve TikTok tarafı.",
            "Tek bir kuralımız var: doğru olan daha küçük bir sayı olsa bile doğruyu söylemek. Bu site bu yüzden ağımızda kimlerin olduğunu yayımlar, beğeniyi ve yorumu yalnızca gerçek büyümenin parçası olarak satar ve başkalarının söz verdiği yerde aralık verir.",
        ],
        "how_title": ("Nasıl çalışırız, ", "dört cümlede."),
        "how": [
            ("Ölçebildiğimizi satarız", "Paneliniz, kendi sistemimizin saydığı takipçileri ve profil ziyaretlerini gün gün, ülke ülke gösterir."),
            ("Hesabınıza hiç dokunmayız", "Şifre yok, giriş yok, sizin adınıza hareket eden yazılım yok."),
            ("Eksik kalanı tamamlarız", "Aralığının altında kalan ödenmiş bir ay bakiye bırakır; sonradan, ek ücret almadan teslim edilir."),
            ("Ayrılmak tek düğme", "Panelinizden iptal edersiniz. Kimse sizi vazgeçirmek için aramaz."),
        ],
        "company_title": "Şirket bilgileri",
        "rows": [
            ("Marka", "Sterr Marketing"),
            ("Ticari unvan", "Sterr Technologies OÜ"),
            ("Sicil", "Estonya Ticaret Sicili · 17591465"),
            ("Kayıtlı adres", "Tornimäe tn 5, 10145 Tallinn, Estonya"),
            ("Kuruluş", "2026"),
            ("Kurucu", "Dt. Ekin Sipahi"),
            ("Ödemeler", "Stripe"),
        ],
        "contact_title": ("Karar vermeden önce ", "bize yazın."),
        "contact_text": "Bir paket, bir web sitesi ya da bu sitedeki herhangi bir şey hakkında sorunuz mu var? WhatsApp'tan ya da e-postayla, isterseniz doğrudan kurucuya Instagram'dan yazın.",
        "related": ["local", "g_maps", "guides"],
    },
    # ------------------------------------------------------------------------------------------------
    # The form for a message. (Those of the account area are in apps/growth.)
    "contact": {
        "title": "Sterr Marketing İletişim: WhatsApp, E-posta ya da Kısa Not",
        "description": "Sterr Marketing ile iletişim: WhatsApp'tan ya da e-postayla yazın, isterseniz buraya üç satır bırakın. Her mesajı bir insan okur.",
        "eyebrow": "İletişim",
        "h1": ("İletişim: bize yazın. ", "Yazdığınızı bir insan okur."),
        "lede": "Bize ulaşmanın en hızlı yolu WhatsApp'tır. Not bırakmayı tercih ederseniz form üç şey sorar; biri isteğe bağlıdır.",
        "form": {"labels": {"name": "Adınız", "contact": "Telefon, WhatsApp ya da e-posta", "message": "Konu nedir?"},
                 "optional": "isteğe bağlı",
                 "contact_help": "Yanıtı hangisinden almak isterseniz.",
                 "message_ph": "Web sitesi için: ne satıyorsunuz, nerede.",
                 "required": "Lütfen burayı doldurun.", "submit": "Gönder", "error": "Lütfen işaretli alanları kontrol edin.",
                 "rate": "Bu bağlantıdan çok fazla mesaj gönderildi. Lütfen bunun yerine WhatsApp'tan yazın.",
                 "again": "Lütfen Gönder'e bir kez daha basın. Her mesajı bota karşı kontrol ediyoruz; bu mesaj çok hızlı geldi."},
        "about_plan": "{name} planı hakkında",
        "other_ways": "Ya da doğrudan ulaşın",
        "done_title": "Teşekkürler. Mesajınız bize ulaştı.",
        "done_text": "Gönderdiklerinizi okuyup belirttiğiniz yerden yanıt vereceğiz.",
        "paid_title": "Ödeme alındı. Hoş geldiniz.",
        "paid_text": "Planınız aktif, makbuz e-postanızda. İlk görüşmeyi ayarlamak için hesabınızın e-postasını ve ödemede verdiğiniz telefonu kullanacağız.",
    },
}
PAGES.update(tr_web.PAGES)
PAGES.update(tr_guides.PAGES)
PAGES.update(tr_salon.PAGES)

LEGAL = {
    "terms": {
        "title": "Koşullar | Sterr Marketing",
        "description": "sterrmarketing.com'un kullanımına, Sterr Technologies OÜ'nün web sitesi planlarına ve aylık Instagram ve TikTok aboneliklerine ilişkin koşullar.",
        "h1": "Koşullar",
        "sections": [
            ("Biz kimiz", ["Bu koşullar, Estonya'da kayıtlı bir limited şirket olan Sterr Technologies OÜ (sicil numarası 17591465), Tornimäe tn 5, 10145 Tallinn, Estonya (“Sterr Marketing”, “biz”) tarafından işletilen sterrmarketing.com'un (“Site”) kullanımını düzenler. Site'yi kullanarak ve Site üzerinden bir ödeme başlatarak bu koşulları kabul etmiş olursunuz."]),
            ("1. Instagram ve TikTok için aylık paketler", [
                "Büyüme yalnızca aylık paketler olarak, üç boyda satılır: ayda {p_starter}, {p_rising} ya da {p_pro}. Paket, iptal edilene kadar her ay yenilenen bir aboneliktir. Ödemeyi Stripe alır.",
                "Bir paketi başlatmak için önce Site'de bir hesap açarsınız: Google ile ya da size gönderdiğimiz bir kodla doğruladığınız bir e-posta adresiyle. Ayrıca Instagram ya da TikTok hesabınızın kullanıcı adına ihtiyaç duyarız; bunu telefon ve ödeme bilgilerinizle birlikte Stripe'ın ödeme sayfasında yazarsınız. Kullanıcı adı okunamazsa panelinizde sorarız; tanıtım, kullanıcı adı verildiğinde başlar. Instagram ya da TikTok hesabınızın şifresini asla istemeyiz.",
                "Her pakette profili kendi ağımızı ziyaret eden gerçek insanlara gösterir; takip etmelerini, beğenmelerini, izlemelerini ve yorum yazmalarını rica ederiz. Her kişi buna kendisi karar verir. Bu nedenle Site'deki aylık takipçi rakamları tipik aralıklardır; taahhüt ettiğimiz sabit sayılar değildir. Beğeni ve yorum takipçilerle birlikte gelir, bunlar için rakam verilmez. Teslimat her 30 günlük döneme yayılır ve paket sürerken hesabın herkese açık kalması gerekir. Beğeni, izlenme ve yorum tek başına satılmaz. Ne ilgi gören gönderiler ne de takipçilerin geldiği ülkeler seçilebilir: kitle, Site'de yayımlandığı üzere, o sırada ağımızda kimlerin bulunduğunu yansıtır.",
                "Her yenilemeden üç gün önce yenileme tarihini, tutarı ve nasıl iptal edeceğinizi içeren bir hatırlatma e-postası göndeririz. Panelinizdeki ya da ödeme sayfasındaki “Aboneliği iptal et” düğmesiyle, arama ya da onay gerekmeden dilediğiniz an iptal edebilirsiniz; iptal derhal e-postayla onaylanır. İptal, bir sonraki ödemeyi durdurur; ödenmiş dönem sonuna kadar sürer ve iptal o tarihten önce geri alınabilir. Hizmet ödemeyle birlikte başladığı için ödenmiş dönemlerin ücretleri iade edilmez.",
            ]),
            ("1.1 Devreden büyüme", [
                "Gerçek insanlara bağlı büyüme aydan aya değişir ve bir ay hedefinin altında bitebilir. Ödenmiş dönemlerin geçerli takipçi hedeflerini, önceki eksikleri kapatan teslimat da dahil olmak üzere, doğrulanmış teslimatla karşılaştırırız. Kalan bakiye, toplam geçerli hedeften doğrulanmış teslimatın çıkarılmasıyla bulunur ve hiçbir zaman sıfırın altına düşmez. Süren bir ay, yalnızca henüz bitmediği için eksik sayılmaz.",
                "Kalan bakiyeyi sonraki aylarda, o ayların normal büyümesine ek olarak ve ek ücret almadan tamamlarız. Aboneliğinizi iptal etmeniz, Stripe üzerinden otomatik ödemeleri durdurmanız ya da kayıtlı ödeme yöntemini kaldırmanız, ödenmiş dönemler için bu yükümlülüğü sona erdirmez: bakiye tamamlanana kadar karşılaştırmayı ve teslimatı sürdürürüz; yeniden abone olmanız ya da yeniden ödeme yapmanız gerekmez. Yalnızca ödeme yöntemini kaldırmak aboneliği iptal etmez; yenilemeleri durdurmak için iptal seçeneğini kullanın.",
                "Tamamlama için profilinizin herkese açık ve erişilebilir kalması gerekir. Bakiye, takipçi cinsinden ölçülen bir hizmet yükümlülüğüdür. Bu politika; emredici tüketici haklarını, geçerli iade haklarını ya da bir ödemeye itiraz etme hakkını sınırlamaz.",
            ]),
            ("2. Web sitesi ve müşteri getirme planları", [
                "Planlar (Kıvılcım {w_spark}, İvme {w_momentum}, Hakimiyet {w_dominance}; aylık, + KDV), Site'de anlatıldığı üzere bir web sitesinin kurulmasını, bir CRM'in kurulumunu, arama sonuçlarında, haritalarda ve yapay zekâ yanıtlarında görünürlük çalışmasını ve aylık reklam ve içerik çalışmasını kapsayan aylık aboneliklerdir. Platformlara ödenen reklam bütçeleri dahil değildir. İnternetten ödenen bir plan da Site'de açılan bir hesapla başlar. Ayrıntılı kapsam, başlamanızın ardından sizinle yazılı olarak kararlaştırılır.",
                "Kurduğumuz sistem ilk 90 gün içinde işletmenize müşteri getirmezse, talebiniz üzerine o dönem için ödediğiniz plan ücretlerini iade ederiz. Bunun dışında pazarlama sonuçları; pazarınız, teklifiniz ve taleplerin nasıl karşılandığı gibi birçok etkene bağlıdır ve Site'de gösterilen geçmiş işler her işletme için aynı sonuç anlamına gelmez.",
            ]),
            ("3. Rehberler", ["Site'deki rehberler genel bilgi niteliğindedir ve üzerlerinde gösterilen tarihte, bildiğimiz kadarıyla yazılmıştır. Instagram ve Google gibi platformlar ürünlerini ve kurallarını değiştirir; bir ayrıntıya göre hareket etmeden önce onların kendi yardım sayfalarına bakın."]),
            ("4. Fikri mülkiyet", ["Site'deki metinler, tasarım ve markalar Sterr Technologies OÜ'ye ya da lisans verenlerine aittir; yazılı izin olmadan kopyalanamaz ve ticari amaçla kullanılamaz. Örnek olarak gösterilen işler müşterinin onayıyla yayımlanır."]),
            ("5. Sorumluluk", ["Site olduğu gibi sunulur. Hukukun izin verdiği en geniş ölçüde, Site'nin kullanımından doğan dolaylı zararlardan ve bağlantı verdiğimiz üçüncü taraf sitelerin içeriğinden sorumlu değiliz."]),
            ("6. Kişisel veriler", ["Kişisel veriler, gizlilik politikasında anlatıldığı şekilde işlenir."]),
            ("7. Uygulanacak hukuk", ["Bu koşullar Estonya hukukuna tabidir. Tüketici sıfatıyla hareket ediyorsanız bu, yaşadığınız ülkenin emredici tüketici koruma kuralları uyarınca sahip olduğunuz hakları ortadan kaldırmaz."]),
            ("8. İletişim", ["{contact}"]),
        ],
    },
    "privacy": {
        "title": "Gizlilik Politikası | Sterr Marketing",
        "description": "Sterr Marketing (Sterr Technologies OÜ), sterrmarketing.com'da kişisel verileri nasıl toplar, kullanır ve korur.",
        "h1": "Gizlilik politikası",
        "sections": [
            ("Sorumlu kim", ["sterrmarketing.com'da işlenen kişisel verilerin veri sorumlusu, Sterr Technologies OÜ'dür (sicil numarası 17591465), Tornimäe tn 5, 10145 Tallinn, Estonya."]),
            ("1. Hangi verileri topluyoruz", [
                "Hesaplar: hesabınızı açtığınız e-posta adresi ve bu adresin doğrulandığı bilgisi. Bir şifre belirlerseniz yalnızca geri döndürülemez bir özetini (hash) saklarız; adresinize gönderdiğimiz kodu da yalnızca özet olarak saklarız. Google ile girişte, Google'ın doğruladığı e-postayı ve adı saklarız. Hesap açmadan önce seçtiğiniz paket ya da plan ve tamamlamadığınız bir kayıt, sunucumuzdaki oturumunuzda bekler; bunlardan hesap ya da sipariş oluşmaz. Instagram ya da TikTok hesabınızın şifresini asla istemeyiz.",
                "Paketler: seçtiğiniz paket ve ödeme sırasında Stripe'a verdiğiniz Instagram ya da TikTok kullanıcı adı ve telefon numarası. Aboneliğinizin durumunu ve dönemlerini, ayrıca panelinizde gösterilen teslimat rakamlarını saklarız.",
                "Ödemeler: Stripe işler. Ödeme sayfasına geçtiğinizde Stripe'a e-posta adresinizi, hesabınızın numarasını ve IP adresinizden üretilen, adresin geri okunamadığı bir işareti veririz. Kart bilgileriniz bize hiç ulaşmaz; yalnızca ödeme ve abonelik tanımlayıcılarını saklarız. Çalıntı kart deneyenleri durdurmak için Stripe'a, hesabınızla kaç ödeme sayfası açıldığını ve kaç kartın ne zaman reddedildiğini sorarız.",
                "Web sitesi planları: hesabınızın e-postası ve ödeme sırasında Stripe'a verdiğiniz ad, telefon ve işletme adı.",
                "Mesajlar: iletişim formuyla gönderdiğiniz ad, telefon numarası ya da e-posta adresi ve mesaj.",
                "Teknik veriler: IP adresi, tarayıcı bilgisi, satın almanın başlatıldığı sayfa ve varsa kampanya parametreleri (UTM, Google Ads tıklama kimliği).",
                "Bot kontrolü: ödeme başlatan, hesap açan, giriş yaptıran ve mesaj gönderen düğmeler ile formlar, bizim tarafımızdan ve Cloudflare Turnstile ile bota karşı kontrol edilir. Turnstile tarayıcınızdan ve bağlantınızdan gelen teknik sinyallere bakar, bazen bir kutuyu işaretlemenizi ister ve reklam çerezi yerleştirmez; Cloudflare bu verileri kontrol için işler.",
                "Analitik: yalnızca bildirim çubuğunda kabul ederseniz Google Analytics çerezlerle kullanım verisi toplar. Onayınız olmadan hiçbir analitik çerezi yerleştirilmez.",
            ]),
            ("2. Neden kullanıyoruz", ["Hesabınızı açmak ve e-posta adresinin size ait olduğunu kontrol etmek; sipariş ettiğiniz paketi ya da planı teslim etmek ve ilerlemesini panelinizde göstermek; bu konuda sizinle iletişim kurmak; mesajlarınızı yanıtlamak; kötüye kullanımı önlemek ve ödeme itirazlarını yönetmek; Site'nin performansını ölçmek; yasal yükümlülükleri yerine getirmek için."]),
            ("3. Hukuki dayanaklar", ["Sizinle yapılan sözleşmenin ifası, meşru menfaatlerimiz (güvenlik, hizmet kalitesi, uyuşmazlıklarda savunma), yasal yükümlülükler ve gerektiğinde açık rızanız (GDPR md. 6 ve KVKK md. 5)."]),
            ("4. Kimlerle paylaşılır", ["Kişisel verileri satmayız. Veriler yalnızca Site'yi ve hizmeti yürütmemize yardım eden sağlayıcılarla ve yalnızca gerektiği kadar paylaşılır: barındırma ve veritabanı, ödemeler (Stripe), e-posta gönderimi, web sitesi güvenliği ve bot kontrolü (Cloudflare), kendi teslimat ağımız (herkese açık kullanıcı adınız ve paketiniz) ve kabul ettiyseniz analitik. Yasanın gerektirdiği durumlarda yetkili makamlara açıklanabilir."]),
            ("5. Aktarımlar", ["Sağlayıcıların bir kısmı Avrupa Birliği'nde, bir kısmı Amerika Birleşik Devletleri'ndedir. AB dışına aktarımlar, standart sözleşme maddeleri gibi GDPR'ın öngördüğü güvencelere dayanır."]),
            ("6. Ne kadar süre saklıyoruz", ["Hesap ve paket verilerini hesabınız var olduğu sürece, sonrasında da muhasebe ve uyuşmazlıklar için yasanın gerektirdiği süreler boyunca saklarız. Sözleşmeye dönüşmeyen mesajları en fazla 24 ay saklarız. Tamamlamadığınız bir kayıt oturumunuzla birlikte, en geç son ziyaretinizden 60 gün sonra sona erer. Ardından veriler silinir ya da anonim hale getirilir."]),
            ("7. Güvenlik", ["Şifreli bağlantılar (HTTPS), kısıtlı erişim ve yetkilendirme."]),
            ("8. Haklarınız", ["Verilerinize erişim, verilerin düzeltilmesi ya da silinmesi, işlemenin kısıtlanması ya da işlemeye itiraz ve veri taşınabilirliği talebinde bulunabilir, onayınızı dilediğiniz an geri çekebilirsiniz. Estonya Veri Koruma Kurumu'na (Andmekaitse Inspektsioon) ya da yaşadığınız yerdeki makama şikâyette bulunabilirsiniz; Türkiye'deyseniz Kişisel Verileri Koruma Kurulu'na da başvurabilirsiniz."]),
            ("9. İletişim", ["{contact}"]),
        ],
    },
}
