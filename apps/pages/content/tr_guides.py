"""Turkish: the guides. A few long answers to questions people actually search for, each written once.

Written for Turkish searchers, not translated line by line; the shapes mirror en_guides.py exactly (same keys,
same number of sections, paragraphs, items and questions). Examples are Turkish ones. Instagram's and Google's
features carry the names of their Turkish apps: Keşfet, Hikâyeler, Öne Çıkanlar, İstatistikler, Google İşletme
Profili, and Google's local ranking factors alaka düzeyi, mesafe, belirginlik.

Two places differ from the English on purpose. The rule on labelling paid posts is the Turkish one (the
Advertising Board's guideline for social media influencers), without article numbers or fines. And the cost
guide gives no market prices in lira, only our own ({w_spark} + KDV): the rest is said in words.

No invented anecdotes, no invented numbers: where the founder's own experience belongs, it is added by him."""

PAGES = {
    "guides": {
        "title": "Rehberler: Google Haritalar, Site Fiyatları ve Instagram",
        "description": "Kurucunun kaleminden sade rehberler: güzellik salonu açmak, Google Haritalar'a işletme eklemek, bir sitenin kaça çıktığı, Instagram'da büyümek.",
        "eyebrow": "Rehberler",
        "h1": ("Rehberler. ", "Bir arkadaşımıza anlatır gibi."),
        "lede": "En çok sorulan sorulara, satış konuşması olmadan uzun yanıtlar. Her biri ne yapacağınızı, hangi sırayla yapacağınızı ve neye vakit harcamamanız gerektiğini söyler.",
        "list": ["g_salon", "g_maps", "g_cost", "g_followers", "g_influencer"],
        "ask_title": "Yanıtlamadığımız bir sorunuz mu var?",
        "ask_text": "Bize yazın. İyi bir soruysa yanıtı bir sonraki rehber olur.",
    },
    # ------------------------------------------------------------------------------------------------
    "g_followers": {
        "guide": True, "parent": "guides", "offer": "packages",
        "title": "Instagram'da Takipçi Arttırma: Hilesiz, Adım Adım",
        "description": "Instagram'da takipçi arttırma, sırasıyla: profili düzeltin, sizi takip etmeyenler için paylaşın, aranınca bulunun, ücretli tanıtımın ne yaptığını bilin.",
        "eyebrow": "Rehber · Instagram",
        "h1": ("Instagram'da takipçi arttırma, ", "işe yarayan sırayla."),
        "lede": "Instagram'da takipçi arttırma iki sayının çarpımıdır: hesabınızı kaç yeni kişinin gördüğü ve onlardan kaçının takip etmeye karar verdiği. "
                "Tavsiyelerin çoğu yalnızca ilkini anlatır. Bu rehber ikincisinden başlar; çünkü düzeltmesi daha hızlıdır ve yaptığınız diğer her şey ancak o zaman karşılığını verir.",
        "published": "2026-12-21", "updated": "2026-12-27",
        "takeaways": [
            "Önce profili düzeltin: her yeni ziyaretçi kararını orada, birkaç saniyede verir.",
            "Hesabı tek bir konuya ve tek bir tür insana ayırın.",
            "Sizi henüz takip etmeyenler için paylaşın: kısa video ve bir arkadaşa gönderilmeye değer gönderiler.",
            "Toplu satılan takipçiden uzak durun. Sonradan paylaştığınız her şeyin erişimini düşürür.",
        ],
        "sections": [
            {"h": "1. Profilden başlayın, çünkü insanlar orada karar verir",
             "paras": ["Birini hesabınıza ne getirirse getirsin, bir Reels, bir yorum, bir tavsiye, o kişi profilinize düşer ve ona birkaç saniye ayırır. Profil “bu ne ve bana göre mi?” sorusunu yanıtlamıyorsa ziyaret orada biter, onu getiren emek de boşa gider."],
             "items": [
                 ("Ad alanı", "Aramada çıkar. “Ayşe · Ekşi mayalı ekmek” yazan hesabı ekmek arayanlar bulur; “Ayşe ✨” yazanı bulamaz."),
                 ("Biyografi", "Tek satır: ne paylaşıyorsunuz ve kimin için. Ardından takip etmek için bir neden ve tek bir bağlantı."),
                 ("İlk dokuz gönderi", "Tek bir hesaba ait gibi görünmeli. Takipçinin ne alacağını en iyi gösteren üç gönderiyi sabitleyin."),
                 ("Öne Çıkanlar", "Menü gibi kullanın: fiyatlar, nasıl sipariş verilir, öncesi ve sonrası, buradan başlayın."),
                 ("Herkese açık hesap", "Kilitli kapıyı kimse takip etmez; paylaştığınız hiçbir şey de yeni insanlara ulaşamaz."),
             ]},
            {"h": "2. Hesabın ne hakkında olduğuna karar verin",
             "paras": [
                 "Instagram gönderileri, bir konuya ilgi göstermiş insanlara önerir. Tek bir konuda paylaşan hesap ona net bir işaret verir; pazartesi yemek, salı futbol, çarşamba gün batımı paylaşan hesap hiçbir işaret vermez.",
                 "Bu, sıkıcı olmak demek değildir. Bir yabancının herhangi üç gönderiye bakıp sonraki otuzun ne hakkında olacağını anlayabilmesi demektir. Konuyu tek cümleyle yazın, “yemek yapmayı sevmeyenler için hafta içi pratik akşam yemekleri” gibi, ve yeni fikirleri bu cümleyle sınayın.",
             ]},
            {"h": "3. Keşfete nasıl düşülür: sizi henüz takip etmeyenler için paylaşın",
             "paras": [
                 "Hikâyeler çoğunlukla sizi zaten takip edenlere ulaşır. Büyüme, Instagram'ın Keşfet'te ve önerilerde yabancılara gösterdiği biçimlerden gelir: en başta Reels, ardından insanların kaydettiği ve paylaştığı kaydırmalı gönderiler.",
                 "Instagram'ın başındaki yönetici, bir gönderinin arkadaşlara ne sıklıkta gönderildiğinin, onu yeni insanlara göstermek için en güçlü işaretlerden biri olduğunu açıkça söyledi. Yani paylaşmadan önce sorulacak yararlı soru “beğenirler mi?” değil, “bunu kim kime, neden gönderir?” sorusudur.",
             ],
             "items": [
                 ("Ne olduğunu ilk iki saniyede söyleyin", "Ekranda ve sözle. İnsanlar izlemeye devam edip etmeyeceğine neredeyse anında karar verir."),
                 ("Tek bir şey öğretin, gösterin ya da çözün", "Bir tarif, bir hata, bir öncesi ve sonrası. Her şeyi anlatan gönderi kimseye gönderilmez."),
                 ("Takip etme nedeniyle bitirin", "“Her salı bunlardan bir tane paylaşıyorum” demek, “devamı için takip edin” demekten daha çok işe yarar."),
             ]},
            {"h": "4. Aranınca bulunun",
             "paras": ["İnsanlar Instagram'da Google'da arar gibi arar; Instagram da bir gönderinin ne hakkında olduğuna karar vermek için sözcüklerinizi okur."],
             "items": [
                 ("Açıklamaları sade sözcüklerle yazın", "Kitlenizin arama kutusuna yazacağı sözcükleri kullanın. Açıklamada “damlayan musluk nasıl tamir edilir” yazıyorsa gönderi bu aramada bulunabilir."),
                 ("Birkaç isabetli hashtag", "Gönderiyi tarif eden üç ila beş hashtag, otuz genel hashtag'den iyidir."),
                 ("Konumu etiketleyin", "Yerel bir işletme için konum etiketi ve açıklamadaki semt ya da şehir adı, yakındaki insanları getirir."),
                 ("Görseli tarif edin", "Alternatif metni ekran okuyucular okur; Instagram'ın görseli anlamasına da yardım eder."),
             ]},
            {"h": "5. Başkalarının kitlesine dürüstçe konuk olun",
             "paras": ["Doğru yabancıların önüne çıkmanın en hızlı yolu, zaten takip ettikleri birinden geçer."],
             "items": [
                 ("Ortak gönderiler", "Başka bir hesapla ortak paylaşılan gönderi iki profilde de görünür, iki kitleye de ulaşır. Sizin büyüklüğünüzde ve istediğiniz kitleye sahip hesapları seçin."),
                 ("Okunmaya değer yorumlar", "Alanınızdaki büyük bir gönderinin altına yazılan yararlı bir yorumu o gönderinin kitlesi görür. Kopyalanıp yapıştırılmış bir “harika paylaşım” yorumuna kimse bakmaz."),
                 ("Herkese, erkenden yanıt verin", "İlk saatlerdeki yanıtlar gönderiyi canlı tutar; insanlar da karşılık veren hesapları takip eder."),
             ]},
            {"h": "6. Bir yıl sürdürebileceğiniz bir tempo seçin",
             "paras": ["Bir yıl boyunca haftada üç gönderi, üç hafta boyunca günde bir gönderiden iyidir. Yoğun olduğunuzda da tutturabileceğiniz sayıyı seçin, işi tek bir günde toplu yapın ve akışına bırakın. Hesaplar basamak basamak büyür: haftalarca az şey olur, sonra bir gönderi yayılır ve ardından gelen her şeyi yukarı taşır. O gönderiyi ancak hâlâ orada olursanız yakalarsınız."]},
            {"h": "7. Sayılarınıza haftada bir bakın",
             "paras": ["İstatistikler'i açın ve üç şeye bakın: hangi gönderiler sizi takip etmeyen en çok kişiye ulaştı, hangi gönderiler takip getirdi ve profil ziyaretlerinin kaçı takibe döndü. İlk ikisine benzeyenlerden daha çok üretin. Ziyaret yüksek, takip düşükse birinci adıma dönün: profil insanları elinden kaçırıyor."]},
            {"h": "8. Nelere hiç girmemeli",
             "paras": ["Instagram'da takipçi kasma diye arayınca çıkan kestirmelerin çoğu, verdiğinden fazlasını götürür."],
             "items": [
                 ("Toplu satılan takipçi", "Asla beğenmez, yorum yazmaz. Böylece kitlenizin tepki veren payı düşer ve Instagram bir sonraki gönderinizi daha az gerçek insana gösterir."),
                 ("Takip et, takipten çık", "Nezaketen geri takip edenleri getirir; hesabın kısıtlanmasına da yol açabilir."),
                 ("Etkileşim grupları", "Her gönderiden dakikalar sonra aynı hesapların beğenmesi bir kalıptır; fark edilen şey de kalıplardır."),
                 ("Alakasız ödüllü çekilişler", "Telefon dağıtırsanız telefon isteyenler gelir. Kendi ürününüzü verirseniz yaptığınız şeyi isteyen insanlar gelir."),
             ]},
            {"h": "9. Ücretli tanıtımın yeri",
             "paras": [
                 "Buraya kadar anlatılanların hepsi organik takipçi arttırma yollarıdır. Para ödemek hiçbirinin yerini tutmaz; onları çarpar. Instagram'ın kendi reklamları erişimi açık artırma fiyatıyla satın alır; net bir teklifi ve bütçesi olanlara uyar. Bizimki gibi tanıtım ise profilinizi sabit bir aylık fiyatla kendi ağımızdaki gerçek insanlara gösterir ve takip etmelerini rica eder; kararı kendileri verir.",
                 "İki durumda da para ziyaretçi satın alır; kaçının kalacağına profil karar verir. Bu rehber o yüzden birinci adımdan başlıyor.",
             ]},
        ],
        "cta": {"title": "Siz paylaşırken gerçek insanlar gelsin ister misiniz?",
                "text": "Aylık paketlerimiz profilinizi kendi ağımızın ziyaretçilerine gösterir. Takipçi, beğeni ve yorum aynı kişilerden, gün gün gelir.",
                "to": "promotion", "label": "Paketlerin nasıl işlediğini görün"},
        "faqs": [
            ("1.000 takipçiye ulaşmak ne kadar sürer?", "Ne sıklıkta paylaştığınıza ve gönderilerinizin ne kadar yayıldığına bağlıdır. Profilini düzelten ve haftada birkaç kez kısa video paylaşan hesaplar genellikle birkaç ay içinde düzenli bir artış görür; dürüstçe verilebilecek sabit bir sayı yoktur."),
            ("Hashtag'ler hâlâ işe yarıyor mu?", "Birkaç isabetli hashtag, Instagram'ın gönderiyi anlamasına yardım eder. Bulunmanın küçük bir parçasıdır; açıklama, hesabın konusu ve insanların verdiği tepki daha önemlidir."),
            ("Daha büyük görünmek için toplu takipçi almaya değer mi?", "Hayır. Yazılımdan gelen takipçi tepki vermez; etkileşim oranınız düşer, gerçek erişiminiz de onunla birlikte düşer. Markalar ve müşteriler de bunu görebilir."),
            ("Profesyonel hesaba geçmeli miyim?", "İstatistikler'i görmek istiyorsanız evet. İçerik üreticisi ya da işletme hesabı kimlere ulaştığınızı ve hangi gönderilerin takipçi getirdiğini gösterir; geçişin bir ücreti yoktur."),
        ],
        "related": ["marketing", "g_influencer", "influencer"],
    },
    # ------------------------------------------------------------------------------------------------
    "g_influencer": {
        "guide": True, "parent": "guides", "offer": "packages",
        "title": "Influencer Nasıl Olunur? Yeni Başlayanlar İçin Sade Rehber",
        "description": "Instagram'da influencer nasıl olunur: konunuzu seçin, gerçek bir kitle kurun, markaların size ulaşmasını kolaylaştırın ve ilk anlaşmayı iyi yönetin.",
        "eyebrow": "Rehber · İçerik üreticileri",
        "h1": ("Influencer nasıl olunur: ", "sıfırdan başlayarak."),
        "lede": "Influencer, belirli bir grup insanın sözünü dinlediği kişidir. Geri kalan her şey, takipçi sayısı, marka anlaşmaları, "
                "para, bundan sonra ve bunun sayesinde gelir. Bu rehber, influencer nasıl olunur sorusunu adımların gerçekleştiği sırayla yanıtlar.",
        "published": "2026-12-21", "updated": "2026-12-21",
        "takeaways": [
            "Yüz kez paylaşım yapabileceğiniz bir konu ve tarif edebileceğiniz bir kitle seçin.",
            "Markalar bir sayıya değil, gerçek ve tepki veren bir kitleye para öder.",
            "Biyografinize bir iletişim e-postası koyun ve hesabınızın tek sayfalık özetini hazır tutun.",
            "Ücretli paylaşımları her zaman belirtin. Türkiye'de Reklam Kurulu kılavuzu bunu ister, Instagram'ın kuralı da budur.",
        ],
        "sections": [
            {"h": "1. Neyin satıldığını anlayın",
             "paras": [
                 "Bir içerik üreticisine para ödeyen marka iki şey satın alır: belirli bir insan grubunun dikkatini ve o grubun üreticiye duyduğu güveni. Rastgele bir milyon takipçi ikisini de sunmaz. Hepsi patika koşusuyla ilgilenen ve ayakkabı konusunda sözünüze güvenen iki bin kişi ikisini de sunar.",
                 "Yani iş “ünlü olmak” değildir. İş şudur: tanımlı bir grubun tek bir konuda başvurduğu kişi olmak.",
             ]},
            {"h": "2. Konuyu ve kitleyi seçin",
             "paras": ["Üç soru bunu çözer."],
             "items": [
                 ("Bu konuda yüz kez paylaşım yapabilir misiniz?", "Bugün otuz gönderi fikri yazın. On ikide tıkanıyorsanız konu ya fazla dar ya da aslında sizin konunuz değil."),
                 ("Kimin için?", "“İlk maratonuna hazırlanan otuzlu yaşlardaki kadınlar” bir kitledir. “Sporu seven herkes” değildir."),
                 ("Markalar bu insanlara bir şey satıyor mu?", "Şirketler kitlenize zaten reklam veriyorsa anlaşma çıkar. Onlara kimse bir şey satmıyorsa çıkmaz."),
             ]},
            {"h": "3. Hesabı düzgün kurun",
             "paras": ["Profesyonel hesaba (içerik üreticisi) geçin. Bunun bir ücreti yoktur ve size İstatistikler'i açar: sizi kimler takip ediyor, nerede yaşıyorlar, hangi gönderiler yeni insanlara ulaşıyor. Konuyu ad alanına yazın, hesabın kimin için olduğunu söyleyen bir biyografi yazın ve bir iletişim e-postası ekleyin. Markalar e-postaya bakar; birçoğu hiç mesaj göndermez."]},
            {"h": "4. İlk kitleyi kurun",
             "paras": [
                 "İlk bin takipçi en yavaş gelendir ve yabancılar için paylaşmaktan gelir: ne olduğunu ilk iki saniyede söyleyen, tek bir şeyi anlatan, bir arkadaşa gönderilmeye değer kısa video. Bir yıl sürdürebileceğiniz bir tempo tutturun.",
                 "Takipçi artırma rehberimiz bu adımı profilden başlayarak tek tek anlatır.",
             ]},
            {"h": "5. Büyüklükten çok etkileşime bakın",
             "paras": ["Etkileşim, bir gönderideki beğeni ve yorumların takipçi sayınıza oranıdır. Bir markanın ilk baktığı şey budur; çünkü kitlenin dinleyip dinlemediğini gösterir. Yorumları yanıtlayın, açıklamalarda gerçek sorular sorun ve tepki vermeyecek takipçileri asla eklemeyin: yazılımın yolladığı hesaplar sayıyı büyütür, oranı küçültür. Bu, sattığınız şeyin tam tersidir."]},
            {"h": "6. Sizinle çalışmayı kolaylaştırın",
             "paras": ["Bir hesap birkaç bin etkileşimli takipçiye ulaştığında küçük markalar bakmaya başlar. Şunları hazır tutun."],
             "items": [
                 ("Biyografide bir iletişim e-postası", "Her gün bakılan bir adres."),
                 ("Tek sayfalık bir özet", "Kimsiniz, konu ne, kitle kim (İstatistikler'den yaş, ülke ve dil), ortalama erişim ve etkileşim, gönderilerinizden örnekler. Buna medya kiti denir."),
                 ("Para almadan önce örnekler", "Zaten kullandığınız ürünler hakkında paylaşım yapın ve markayı etiketleyin. Sizinle bir iş birliğinin nasıl görüneceğini gösterir."),
             ]},
            {"h": "7. İlk anlaşmaları yönetin",
             "paras": [
                 "İlk teklifler çoğu zaman bir gönderi karşılığında üründür. Ürünü zaten isteyecek idiyseniz adil bir başlangıçtır. Para teklif edildiğinde resmî bir fiyat listesi yoktur: markanın bütçesini sorun; işi, gönderi sayısını ve içeriğinizi kendi reklamlarında yeniden kullanmak isteyip istemediklerini fiyatlayın. Bu sonuncusu ayrıca para eder.",
                 "Esasları yazıya dökün, bir e-posta bile olur: ne paylaşacaksınız, ne zamana kadar, marka önceden onaylayacak mı, ne kadar ve ne zaman ödeme alacaksınız.",
             ]},
            {"h": "8. Ücretli paylaşımları belirtin",
             "paras": ["Para ya da ürün aldıysanız bunu açıkça söyleyin. Türkiye'de Ticaret Bakanlığı Reklam Kurulu'nun sosyal medya etkileyicileri için yayımladığı kılavuz, ücretli iş birliklerinin #reklam ya da #işbirliği gibi etiketlerle açıkça belirtilmesini ister; Instagram'da bunun için “ücretli ortaklık” etiketi de vardır. Takipçi reklamı affeder. Sonradan öğrenmeyi affetmez."]},
            {"h": "9. Kariyeri erken bitiren şeyler",
             "paras": ["En başta sahte takipçi: markalar ve ajansları ani sıçramalara ve sessiz kitlelere bakar, başarısız geçen tek bir kontrol o kapıyı kapatır. İkincisi, kullanmayacağınız şeyleri tanıtmak: ürün güvenin kendisidir ve çabuk harcanır."]},
        ],
        "cta": {"title": "Kitle, kimsenin atlayamadığı kısımdır.",
                "text": "Aylık paketlerimiz profilinizi her gün gerçek insanlara gösterir; takip etmelerini, beğenmelerini ve yorum yazmalarını rica eder. Kararı kendileri verir. Komisyon yok, sözleşme yok.",
                "to": "influencer", "label": "İçerik üreticileri için ne yaptığımızı görün"},
        "faqs": [
            ("Influencer olmak için belli bir takipçi sayısına ulaşmak gerekir mi?", "Bir eşik yoktur. Net bir konuda birkaç bin etkileşimli takipçisi olan hesaplar ürün teklifi ve ücretli paylaşım alır; sayıdan çok takipçilerin kim olduğu ve tepki verip vermediği önemlidir."),
            ("Yüzümü göstermeden influencer olabilir miyim?", "Evet, yıldızın yapılan iş olduğu konularda: yemek, el işi, tasarım, evcil hayvanlar, seyahat. Bir ses ve tutarlı bir üslup, yüzün yaptığı işi görür."),
            ("Ne kadar ücret istemeliyim?", "Standart bir tarife yoktur. Markanın bütçesinden, işin kapsamından ve içeriğinizi nasıl kullanmak istediklerinden yola çıkın. Erişiminiz ve sonuçlarınız büyüdükçe fiyatınızı yükseltin."),
            ("Ajansa ya da menajere ihtiyacım var mı?", "Başlangıçta hayır. Menajerler anlaşmalardan pay alır; bu, yönetilecek çok anlaşma olduğunda anlamlıdır. O zamana kadar net bir profil, bir e-posta adresi ve tek sayfalık bir özet yeter."),
        ],
        "related": ["influencer", "g_followers", "tiktok"],
    },
    # ------------------------------------------------------------------------------------------------
    "g_maps": {
        "guide": True, "parent": "guides", "offer": "webplans",
        "title": "Google İşletme Profili: Google Haritalar'a İşletme Ekleme",
        "description": "Google Haritalar'a işletme ekleme, adım adım: Google İşletme Profili oluşturun ya da sahiplenin, doğrulayın, eksiksiz doldurun ve canlı tutun.",
        "eyebrow": "Rehber · Yerel işletmeler",
        "h1": ("Google İşletme Profili: Haritalar'a nasıl girilir, ", "orada nasıl seçilir."),
        "lede": "Google Haritalar'a işletme ekleme işi Google İşletme Profili ile yapılır. Profil oluşturmanın bir ücreti yoktur ve bir akşamınızı alır. "
                "Orada seçilmek biraz daha özen ister; rakiplerinizin çoğu da bu özeni göstermemiştir.",
        "published": "2026-12-21", "updated": "2026-12-21",
        "takeaways": [
            "Önce işletmenizi aratın: profil zaten var olabilir ve yalnızca sahiplenmeniz gerekebilir.",
            "Ana kategori, vereceğiniz en önemli karardır.",
            "Google sizi doğrulayana kadar hiçbir şey düzgün görünmez.",
            "Sizi seçtiren; fotoğraflar, eksiksiz bilgiler ve düzenli gelen gerçek yorumlardır.",
        ],
        "sections": [
            {"h": "1. Zaten orada olup olmadığınıza bakın",
             "paras": ["Google Haritalar'da işletmenizin adını ve bulunduğu ilçeyi ya da şehri aratın. Google, herkese açık bilgilerden çoğu zaman kendiliğinden bir kayıt oluşturur. Bulursanız açın ve işletmeyi sahiplenme seçeneğini seçin; Google buna “hak talebinde bulunma” der. Bulamazsanız google.com/business adresine gidin, elinizde tutacağınız bir Google hesabıyla giriş yapın ve işletmeyi ekleyin. Kapınız henüz açılmadıysa da başlayabilirsiniz: açılış tarihini girin. Bir salon için o ayın bütün sırasını [güzellik salonu nasıl açılır](g_salon) rehberinde yazdık."]},
            {"h": "2. Temel bilgileri özenle girin",
             "paras": ["Hangi aramalarda çıkabileceğinizi bu alanlar belirler."],
             "items": [
                 ("Ad", "Tabelanızda ve faturalarınızda yazan gerçek ad. Ada “Kadıköy'ün en iyi tesisatçısı” gibi sözcükler eklemek Google'ın kurallarına aykırıdır ve profilin askıya alınmasına yol açabilir."),
                 ("Ana kategori", "İşletmenin tamamını en iyi anlatan kategori: “Tesisatçı”, “Kuaför”, “Diş kliniği”. Geri kalanlar için ek kategoriler ekleyin."),
                 ("Adres ya da hizmet bölgesi", "Müşteriler size geliyorsa adresi verin. Siz onlara gidiyorsanız adresi gizleyin ve hizmet verdiğiniz bölgeleri sayın."),
                 ("Telefon ve web sitesi", "Açılan bir numara ve kendi siteniz."),
             ]},
            {"h": "3. Doğrulayın",
             "paras": ["Google, işletmenin gerçek ve size ait olduğunu doğrulamak zorundadır. Yöntemi o seçer: iş yerinizi, tabelanızı ve aletlerinizi gösteren kısa bir video, bir telefon araması ya da kısa mesaj, bir e-posta ya da kod içeren bir posta kartı. Size sunulan yöntemi izleyin. Bu tamamlanana kadar profiliniz ve yaptığınız değişiklikler herkese gösterilmeyebilir."]},
            {"h": "4. Her şeyi doldurun",
             "paras": ["Eksiksiz bir profilin bir aramayla eşleşme olasılığı daha yüksektir; okuyan kişi için de çok daha ikna edicidir."],
             "items": [
                 ("Çalışma saatleri", "Tatil günleri dahil. Google açık derken sizi kapalı bulan müşteri bir daha gelmez."),
                 ("Hizmetler ya da ürünler", "Hepsi, müşterilerin kullandığı sözcüklerle. Yapabildiğiniz yerde fiyat ekleyin."),
                 ("Açıklama", "Ne yapıyorsunuz, kimin için ve nerede; düz cümlelerle."),
                 ("Fotoğraflar", "Dışarısı, insanlar kapıyı tanısın diye. İçerisi, ekip ve en çok da yaptığınız iş. Düzenli olarak yenilerini ekleyin."),
                 ("Özellikler", "Otopark, tekerlekli sandalye erişimi, yalnızca randevuyla çalışma, konuşulan diller."),
             ]},
            {"h": "5. Yorumları doğru biçimde isteyin",
             "paras": [
                 "Profiliniz size, yorum kutusunu doğrudan açan kısa bir bağlantı ve bir QR kodu verir. İş bitince bağlantıyı gönderin ya da kodu kasanın yanına asın. Yalnızca emin olduğunuz müşterilerden değil, herkesten isteyin: hem insanların hem Google'ın güvendiği şey, düzenli gelen sıradan ve dürüst yorumlardır.",
                 "Her yorumu yanıtlayın; iyisini kısaca, kötüsünü sakince. Yorum için asla para ödemeyin, yorum takası yapmayın, karşılığında indirim önermeyin. Google'ın kurallarına aykırıdır ve profiller bu yüzden yorumlarını kaybeder.",
             ]},
            {"h": "6. Canlı tutun",
             "paras": ["Bir iki haftada bir fotoğraf ya da kısa bir güncelleme ekleyin, tatilden önce saatleri değiştirin ve insanların sorduğu soruları yanıtlayın. En son iki yıl önce dokunulmuş bir profil, kapanmış olabilecek bir işletme gibi görünür."]},
            {"h": "7. Aramada çıkmıyorsanız",
             "paras": ["Google, yerel sonuçların üç şeye bağlı olduğunu söylüyor."],
             "items": [
                 ("Alaka düzeyi", "Profilinizin aramayla ne kadar örtüştüğü. Kategori, hizmetler ve açıklama bunu belirler."),
                 ("Mesafe", "Arayan kişiye ne kadar uzak olduğunuz. Bunu değiştiremezsiniz; tek bir adresle bütün şehirde çıkmamanızın nedeni budur."),
                 ("Belirginlik", "İşletmenin ne kadar tanındığı: yorumlar, başka sitelerde adının geçmesi ve kendi web siteniz."),
             ]},
            {"h": "8. Web sitesi ne katar",
             "paras": ["Profil sitenize bağlantı verir; Google da ne yaptığınızı anlamak için siteyi okur. Her hizmet ve hizmet verdiğiniz her bölge için bir sayfa, profildekiyle aynı ad, adres ve telefon numarasıyla, yukarıdaki her şeyi destekler. Aramadan önce kontrol eden müşteriler de kararını orada verir."]},
        ],
        "cta": {"title": "Bir kerede, düzgünce yapılsın mı istersiniz?",
                "text": "Planlarımız web sitesini kurar, Google İşletme Profili'ni kurup güncel tutar ve yavaş iş birikirken talep getiren reklamları yürütür.",
                "to": "local", "label": "Yerel işletmeler için web sitelerini görün"},
        "faqs": [
            ("Google Haritalar'da yer almak için ödeme gerekir mi?", "Hayır. Google İşletme Profili'nin bir ücreti yoktur. Haritalar'daki reklamlar ayrı, ücretli bir üründür."),
            ("Doğrulama ne kadar sürer?", "Google'ın size sunduğu yönteme bağlıdır. Video, telefon ve e-posta genellikle hızlıdır; posta kartı, postanın süresi kadar sürer."),
            ("Dükkânım ya da ofisim olmadan Haritalar'da yer alabilir miyim?", "Evet. Müşterisine giden bir işletme hizmet bölgesi belirtir ve adresini gizler."),
            ("Profilim neden askıya alındı?", "Genellikle bir kurala aykırılık yüzünden: adda fazladan sözcükler, gerçekte size ait olmayan bir adres ya da aynı işletme için birden fazla profil. Nedeni düzeltin, sonra Google'dan profili yeniden etkinleştirmesini isteyin."),
        ],
        "related": ["local", "g_cost", "websites"],
    },
    # ------------------------------------------------------------------------------------------------
    "g_cost": {
        "guide": True, "parent": "guides", "offer": "webplans",
        "title": "Web Tasarım Fiyatları: Küçük İşletme İçin Ne Kadar Tutar?",
        "description": "Web tasarım fiyatları neye göre değişir? Site sahibi olmanın üç yolu, her birinin maliyeti, unutulan sabit giderler ve ödemeden önce soracağınız sorular.",
        "eyebrow": "Rehber · Web siteleri",
        "h1": ("Web tasarım fiyatları ", "işi kimin yaptığına göre değişir."),
        "lede": "Web tasarım fiyatları için tek bir rakam yok; çünkü “web sitesi” bir pazar günü kendi yaptığınız tek sayfa da olabilir, bir işletmeye "
                "müşterilerini getiren bir sistem de. Ne ödeyeceğiniz tek bir karardan çıkar: işi kim yapacak, siz mi, bir serbest çalışan mı, bir ekip mi.",
        "published": "2026-12-21", "updated": "2026-12-27",
        "takeaways": [
            "Kendiniz yaparsanız az para, çok zaman harcarsınız.",
            "Serbest çalışan tek seferlik bir ücret alır; ajans daha yüksek bir ücret ya da aylık plan.",
            "Alan adı, barındırma, bakım ve içerik, siteyi kim kurarsa kursun süren giderlerdir.",
            "Önemli olan sayı sitenin kaça mal olduğu değil, her müşterinin kaça geldiğidir.",
        ],
        "sections": [
            {"h": "1. Kendiniz yaparsanız web sitesi kurma maliyeti",
             "paras": [
                 "Hazır site kurma araçları aylık küçük bir abonelik ücreti alır; alan adı ve barındırma ya buna dahildir ya da az bir farkla eklenir. Bir şablon seçer, metni yazar, görselleri eklersiniz.",
                 "Asıl bedel zamanınızdır: aracı öğrenmek, her sayfayı yazmak, fotoğraf bulmak ve telefonda bir şey bozuk göründüğünde düzeltmek. Yeni başlayan ve internette bir adrese ihtiyacı olan bir işletme için mantıklı bir ilk adımdır.",
             ]},
            {"h": "2. Serbest çalışan biriyle anlaşırsanız",
             "paras": [
                 "Serbest çalışan (freelance) bir tasarımcı ya da yazılımcı tek seferlik bir ücret alır. Küçük bir işletme sitesinde bu ücret, kaç sayfa olduğuna ve metinleri kimin yazdığına göre değişir.",
                 "Şablona değil, size benzeyen bir site alırsınız. Sonrasını sorun: kim güncelleyecek, kim düzeltecek ve bunun bedeli ne olacak. Serbest çalışanların yaptığı birçok site iyi bitirilir, sonra yıllarca kendi hâline bırakılır.",
             ]},
            {"h": "3. Ajanslarda kurumsal web tasarım fiyatları",
             "paras": [
                 "Ajans bir ekip getirir: tasarım, metin, yazılım ve çoğu zaman reklam. Tek seferlik kurulumlar genellikle daha yüksek bir bütçeyle başlar; site büyüdükçe ve karmaşıklaştıkça artar.",
                 "Bizim de aralarında olduğumuz bazı ajanslar, büyük bir ilk fatura yerine aylık planla çalışır. Planlarımız aylık {w_spark} + KDV ile başlar; web sitesini, CRM kurulumunu ve siteye müşteri getiren aylık çalışmayı kapsar: reklam, içerik ve Google'da, Haritalar'da ve yapay zekâ yanıtlarında görünürlük.",
             ]},
            {"h": "4. Tekliflerde yazmayan sabit giderler",
             "paras": ["Site yayına girdikten sonra her ay ya da her yıl ödenenler. Siteyi kim kurarsa kursun bunlar vardır. Yeni bir yer açıyorsanız kira, sigorta ve malzemenin yanına yazın; [güzellik salonu açmanın maliyeti](g_salon) için hazırladığımız hesap buna bir örnektir."],
             "items": [
                 ("Alan adı", "Yıllık bir ücret; yaygın uzantılarda genellikle düşüktür."),
                 ("Barındırma (hosting)", "Aylık ya da yıllık ödenir; bir site kurma aracının ya da bir planın parçası değilse."),
                 ("Alan adınızla e-posta", "Çoğu sağlayıcıda ayrı bir abonelik."),
                 ("Bakım", "Güncellemeler, yedekler ve bozulanın onarılması. Birinin yapması gerekir."),
                 ("İçerik", "Yeni fotoğraflar, yeni sayfalar, değişen fiyatlar. Hiç değişmeyen site yavaş yavaş bulunmaz olur."),
                 ("Reklam", "Ziyaretçiyi altı ay sonra değil şimdi istiyorsanız, bunların üstüne bir reklam bütçesi gerekir."),
             ]},
            {"h": "5. İnternet sitesi fiyatları neyle yükselir",
             "paras": ["Çoğunlukla beş şeyle: sayfa sayısı, birden fazla dil, insanların sitede yapabildiği her işlem (randevu, ödeme, üye girişi), metinleri kimin yazdığı ve tasarımın size özel mi yapıldığı, yoksa bir şablondan mı uyarlandığı. İki teklif arasında büyük fark varsa, fark genellikle bunlardan birinde saklıdır."]},
            {"h": "6. Asıl önemli sayı",
             "paras": [
                 "Bir web sitesi yayına girdiğinde bitmiş olmaz. Bir müşteri getirdiğinde bitmiş olur. Çok ucuza mal olan ve kimseyi getirmeyen site pahalı olandır; daha pahalıya mal olan ve ayda on talep getiren site ise kendini öder.",
                 "Bu yüzden bir teklifi, yayından sonra ne yaptığına göre değerlendirin: insanlar siteyi nasıl bulacak, aramalar ve mesajlar nasıl sayılacak ve bu sayılara her ay kim bakacak.",
             ]},
            {"h": "7. Kimseye ödeme yapmadan önce sorulacak sorular",
             "paras": ["Yanıtlar size fiyattan fazlasını anlatır."],
             "items": [
                 ("Alan adı ve site kimin olacak?", "Sizin olmalı, sizin adınıza kayıtlı."),
                 ("Metinleri kim yazacak, fotoğrafları kim verecek?", "Sizseniz, site sizin hızınızda biter."),
                 ("Yayından sonra ne olacak?", "Değişiklikler, düzeltmeler ve bunların nasıl ücretlendirileceği."),
                 ("İşe yaradığını nasıl anlayacağım?", "Aramalar, mesajlar ve randevular tahmin edilmemeli, sayılmalı."),
                 ("İşe yaramazsa ne olacak?", "Açıkça sorun ve sorunun nasıl yanıtlandığını dinleyin."),
             ]},
        ],
        "cta": {"title": "Müşterisiyle birlikte gelen bir site.",
                "text": "Siteyi baştan sona kurar, talep getiren aylık çalışmayı yürütürüz. İlk 90 günde işletmenize müşteri getirmezse ödediğinizi iade ederiz.",
                "to": "websites", "label": "Web sitesi planlarını görün"},
        "faqs": [
            ("Web sitesi sahibi olmanın en ucuz yolu nedir?", "Kendi doldurduğunuz hazır bir site kurma aracı. Aylık küçük bir abonelik ücretine ve kendi zamanınıza mal olur."),
            ("Web sitesi kurma fiyatları için teklif istemeden önce ne hazırlamalıyım?", "Tek sayfalık bir liste: hangi sayfalar olacak, kaç dilde olacak, ziyaretçi sitede ne yapabilecek ve metinleri kim yazacak. Aynı listeyi iki üç kişiye verin; gelen rakamlar ancak o zaman karşılaştırılabilir."),
            ("Aynı site için teklifler neden bu kadar farklı?", "Çünkü nadiren aynı siteyi tarif ederler. Biri metinleri, fotoğrafları ve yayından sonraki işi içerir; diğeri yalnızca sayfaları."),
            ("Aylık plan, tek seferde ödemekten pahalı mı?", "Yalnızca siteyi sayarsanız birkaç yılda daha pahalıya gelebilir. Aylık plan, tek seferlik kurulumun size bıraktığı bakımı ve ziyaretçi getiren çalışmayı da karşılar."),
            ("Sterr Marketing'de bir site ne kadar?", "Planlar aylık {w_spark} + KDV ile başlar; web sitesini, CRM kurulumunu ve müşteri getiren aylık çalışmayı kapsar. Reklam bütçesi ayrıdır ve platformlara ödenir."),
        ],
        "related": ["websites", "local", "g_maps"],
    },
}
