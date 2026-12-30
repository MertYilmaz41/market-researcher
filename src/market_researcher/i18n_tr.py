"""Turkish interface text: English template -> Turkish template (see i18n.py).

Placeholders must match the English ones (tests/test_i18n.py checks it). Number formats like
{n:,} and {s:.0%} are rendered the Turkish way (1.460, %73), so templates keep them as they are;
where the English writes "{x:.0f}%", Turkish writes "%{x:.0f}".
Terms: review = inceleme, % positive = % olumlu, demand = talep, tag = etiket,
underserved = karşılanmamış, well served = iyi karşılanmış, score = puan.
"""

TR: dict[str, str] = {
    # ---- notices: before a run
    "Demand not proven": "Talep kanıtlanmadı",
    "Games with fewer than {n} reviews don't prove that players want the idea.":
        "{n} incelemeden az olan oyunlar, oyuncuların bu fikri istediğini kanıtlamaz.",
    "The method recommends at least {n} reviews, ideally {ideal}+.":
        "Yöntem en az {n}, ideal olarak {ideal}+ inceleme önerir.",
    "Above 70% isn't underserved": "%70 üstü karşılanmamış sayılmaz",
    "Games above {max:g}% positive satisfied their players: they score on demand alone, below disappointed audiences with the same demand.":
        "%{max:g} üstü olumlu oyunlar oyuncularını memnun etmiş: yalnızca talepten puan alırlar ve aynı talepteki "
        "hayal kırıklığına uğramış kitlelerin altında kalırlar.",
    "Keep '% positive to' at {max:g} or lower to focus on disappointed audiences.":
        "Hayal kırıklığına uğramış kitlelere odaklanmak için '% olumlu (en çok)' değerini {max:g} veya altında tutun.",
    "Very low ratings included": "Çok düşük puanlar dahil",
    "Ratings under {min:g}% are often troll-bombed or broken listings.":
        "%{min:g} altındaki puanlar çoğu zaman trol saldırısı ya da bozuk mağaza sayfalarıdır.",
    "The method starts at {min:g}%.": "Yöntem %{min:g}'ten başlar.",
    "This may take a while": "Bu biraz sürebilir",
    "The first run of a tag with these settings can take about {min} min "
    "because Steam and SteamSpy limit request speed.":
        "Bu ayarlarla bir etiketin ilk taraması yaklaşık {min} dk sürebilir, "
        "çünkü Steam ve SteamSpy istek hızını sınırlıyor.",
    "Later runs of the same tag load from the cache in seconds.":
        "Aynı etiketin sonraki taramaları önbellekten saniyeler içinde yüklenir.",

    # ---- notices: after a tag run
    "No game has all these tags": "Bu etiketlerin hepsine sahip oyun yok",
    "No game on Steam with 10+ reviews is tagged {tag}.": "Steam'de {tag} etiketli, 10+ incelemeli oyun yok.",
    "Remove a tag or pick a broader one.": "Bir etiketi kaldırın ya da daha geniş bir etiket seçin.",
    "Very broad tag": "Çok geniş etiket",
    "'{tag}' has {n:,} games. The method works best on specific genres with a clear player fantasy.":
        "'{tag}' etiketinde {n:,} oyun var. Yöntem, net bir oyuncu fantezisi olan belirli türlerde en iyi çalışır.",
    "Try a narrower tag, e.g. {examples}.": "Daha dar bir etiket deneyin, örneğin {examples}.",
    "Audience already well served": "Kitle zaten iyi karşılanıyor",
    "Only {under:,} of the {rated:,} rated games with demand are underserved; {well:,} are {good}%+ positive.":
        "Talep gören {rated:,} oyundan yalnızca {under:,} tanesi karşılanmamış; {well:,} tanesi %{good}+ olumlu.",
    "Players here already have good games. Compare tags in the Markets view (mr markets).":
        "Buradaki oyuncuların zaten iyi oyunları var. Etiketleri Pazarlar görünümünde karşılaştırın (mr markets).",
    "No games with enough reviews": "Yeterli incelemesi olan oyun yok",
    "None of the {n:,} games tagged '{tag}' has {min:,}+ reviews.":
        "'{tag}' etiketli {n:,} oyunun hiçbirinde {min:,}+ inceleme yok.",
    "Lower 'Minimum reviews' in Filters, or try a more popular tag.":
        "Filtrelerde 'En az inceleme' değerini düşürün ya da daha popüler bir etiket deneyin.",
    "No games in the rating range": "Puan aralığında oyun yok",
    "{n:,} games have {min:,}+ reviews, but none is {lo:g}-{hi:g}% positive. Players seem happy with this genre.":
        "{n:,} oyunun {min:,}+ incelemesi var ama hiçbiri %{lo:g}-{hi:g} olumlu değil. "
        "Oyuncular bu türden memnun görünüyor.",
    "Widen the '% positive' range in Filters, or try another tag.":
        "Filtrelerde '% olumlu' aralığını genişletin ya da başka bir etiket deneyin.",
    "Nothing left to rank": "Sıralanacak oyun kalmadı",
    "Every candidate turned out to be DLC, a soundtrack or failed to load.":
        "Adayların hepsi DLC ya da film müziği çıktı veya yüklenemedi.",
    "Try another tag or wider filters.": "Başka bir etiket ya da daha geniş filtreler deneyin.",
    "Few candidates": "Az aday",
    "Only {n} game(s) passed the filters.": "Filtrelerden yalnızca {n} oyun geçti.",
    "Try a related tag or a wider '% positive' range for more to compare.":
        "Karşılaştıracak daha çok oyun için ilgili bir etiket ya da daha geniş bir '% olumlu' aralığı deneyin.",
    "Not every candidate analyzed": "Her aday analiz edilmedi",
    "Analyzed the top {n} of {total} candidates (by review count).":
        "{total} adaydan inceleme sayısına göre ilk {n} tanesi analiz edildi.",
    "Raise 'Games to analyze' in Filters to include more.":
        "Daha fazlasını dahil etmek için Filtrelerde 'Analiz edilecek oyun' değerini artırın.",
    " and {n} more": " ve {n} tane daha",
    "{n} game(s) couldn't be analyzed": "{n} oyun analiz edilemedi",
    "Skipped: {names}{more}. Reason: {reason}": "Atlananlar: {names}{more}. Sebep: {reason}",
    "Run again later; games that loaded are cached.": "Daha sonra tekrar çalıştırın; yüklenen oyunlar önbellekte.",
    "{name} ({rating:.0f}%)": "{name} (%{rating:.0f})",
    "Steam rates some games differently": "Steam bazı oyunları farklı puanlıyor",
    "The search's English reviews put {n} game(s) in {lo:g}-{hi:g}% positive, but all languages don't: {names}. "
    "They stay in the ranking, scored on all languages.":
        "Aramadaki İngilizce incelemeler {n} oyunu %{lo:g}-{hi:g} olumlu aralığına koydu ama bütün diller koymuyor: "
        "{names}. Bu oyunlar sıralamada kalır ve bütün dillerin rakamlarıyla puanlanır.",
    "Review texts unavailable": "İnceleme metinleri alınamadı",
    "Couldn't load review texts for {n} game(s), so their complaints weren't mined.":
        "{n} oyunun inceleme metinleri yüklenemedi; bu yüzden şikayetleri çıkarılamadı.",
    "Run again later to fill them in.": "Eksikleri doldurmak için daha sonra tekrar çalıştırın.",
    "No real opportunity found": "Gerçek bir fırsat bulunamadı",
    "Try another tag, e.g. {examples}.": "Başka bir etiket deneyin, örneğin {examples}.",
    "Only weak opportunities": "Yalnızca zayıf fırsatlar",
    "The best score is {score:.0f}/100.": "En iyi puan {score:.0f}/100.",
    "Compare with another tag before committing to this genre.":
        "Bu türe karar vermeden önce başka bir etiketle karşılaştırın.",
    "Analysis complete": "Analiz tamamlandı",
    "Ranked {n} game(s). Top opportunity: {name} (score {score:.0f}).":
        "{n} oyun sıralandı. En iyi fırsat: {name} (puan {score:.0f}).",
    "Click a game on the map or in the table for details.":
        "Ayrıntılar için haritada ya da tabloda bir oyuna tıklayın.",

    # ---- notices: single game
    "Not a game": "Oyun değil",
    "AppID {appid} is a {kind}, not a game, so this analysis doesn't apply.":
        "AppID {appid} bir oyun değil ({kind}), bu yüzden bu analiz geçerli değil.",
    "Use the base game's AppID from its Steam store page.":
        "Ana oyunun Steam mağaza sayfasındaki AppID'yi kullanın.",
    "No store page": "Mağaza sayfası yok",
    "This game is delisted or region-locked, so price and category data are missing.":
        "Bu oyun mağazadan kaldırılmış ya da bölgeye kilitli, bu yüzden fiyat ve kategori bilgisi yok.",
    "Its audience may be orphaned; check the game manually.":
        "Kitlesi sahipsiz kalmış olabilir; oyunu elle kontrol edin.",
    "Only {n:,} reviews; the method needs {min}+ to show real demand.":
        "Yalnızca {n:,} inceleme var; yöntem gerçek talebi göstermek için {min}+ inceleme ister.",
    "Treat the score as unreliable.": "Puanı güvenilmez kabul edin.",
    "{rating:.0f}% positive overall, but {adjusted:.0f}% once review bombs are removed":
        "genel olarak %{rating:.0f} olumlu, ama inceleme bombardımanları çıkarılınca %{adjusted:.0f}",
    "{rating:.0f}% positive": "%{rating:.0f} olumlu",
    "Players are satisfied": "Oyuncular memnun",
    "Look for games under 70% positive.": "%70'in altında olumlu olan oyunlara bakın.",
    "Free game": "Ücretsiz oyun",
    "It's free to play, so the Box Method revenue estimate doesn't apply.":
        "Oyun ücretsiz, bu yüzden Box Method gelir tahmini uygulanmaz.",
    "Complaints couldn't be mined.": "Şikayetler çıkarılamadı.",
    "Try again later.": "Daha sonra tekrar deneyin.",
    "No review numbers": "İnceleme sayıları yok",
    "Steam didn't send this game's review numbers, and SteamSpy has none yet.":
        "Steam bu oyunun inceleme sayılarını göndermedi, SteamSpy'da da henüz yok.",
    "No negative reviews to mine": "İncelenecek olumsuz inceleme yok",
    "There are no English negative reviews, so there are no complaints to learn from.":
        "İngilizce olumsuz inceleme yok, bu yüzden öğrenilecek şikayet de yok.",

    # ---- errors
    "the data service": "veri servisi",
    "{host} timed out": "{host} zaman aşımına uğradı",
    "{host} didn't answer in time.": "{host} zamanında yanıt vermedi.",
    "Check your internet connection and try again.": "İnternet bağlantınızı kontrol edip tekrar deneyin.",
    "Can't reach {host}": "{host} adresine ulaşılamıyor",
    "The connection to {host} failed.": "{host} bağlantısı kurulamadı.",
    "{host} is busy": "{host} meşgul",
    "{host} is rate-limiting or temporarily down ({error}).":
        "{host} istekleri sınırlıyor ya da geçici olarak kapalı ({error}).",
    "Wait a minute and try again. Data already downloaded is kept in the cache.":
        "Bir dakika bekleyip tekrar deneyin. İndirilmiş veriler önbellekte kalır.",
    "{host} refused the request": "{host} isteği reddetti",
    "{host} answered HTTP {status}.": "{host} HTTP {status} ile yanıt verdi.",
    "Try again later. If it keeps happening, the service may have changed.":
        "Daha sonra tekrar deneyin. Devam ederse servis değişmiş olabilir.",
    "Unexpected answer from {host}": "{host} beklenmedik bir yanıt verdi",
    "{host} returned something other than the expected data. The service may have changed.":
        "{host} beklenen veriden farklı bir şey döndürdü. Servis değişmiş olabilir.",
    "Try again later. If it persists, the data source needs an update.":
        "Daha sonra tekrar deneyin. Sürerse veri kaynağının güncellenmesi gerekir.",
    "Unexpected error": "Beklenmedik hata",
    "Try again. If it keeps happening, run the CLI with MR_DEBUG=1 for details.":
        "Tekrar deneyin. Devam ederse ayrıntılar için CLI'ı MR_DEBUG=1 ile çalıştırın.",
    " or ": " ya da ",
    "Did you mean {names}?": "Şunu mu demek istediniz: {names}?",
    "Check the spelling. Examples: {examples}.": "Yazımı kontrol edin. Örnekler: {examples}.",
    "Tag not found": "Etiket bulunamadı",
    "Steam has no tag '{tag}'.": "Steam'de '{tag}' diye bir etiket yok.",

    # ---- risk flags
    "{period}: {n:,} reviews ({share:.0%} of all), {neg:.0%} negative. "
    "Likely a review bomb or controversy, not poor execution.":
        "{period}: {n:,} inceleme (tümünün {share:.0%} kadarı), {neg:.0%} olumsuz. "
        "Muhtemelen kötü yapımdan değil, bir inceleme bombardımanı ya da tartışmadan.",
    "{period}: {down:,} negative reviews, {x:.0f}x the usual; {neg:.0%} of that period's reviews were negative, against {base:.0%} in the others. Likely a review bomb or controversy; check whether the complaints are about the game.":
        "{period}: {down:,} olumsuz inceleme, olağanın {x:.0f} katı; o dönemin incelemelerinin {neg:.0%} kadarı olumsuz, diğer dönemlerde {base:.0%}. Muhtemelen bir inceleme bombardımanı ya da tartışma; şikâyetlerin oyunla ilgili olup olmadığına bakın.",
    "{period}: {n:,} reviews ({share:.0%} of all) in one period. A sale, an update, a streamer or a viral moment may have caused it; check before reading it as lasting demand.":
        "{period}: tek dönemde {n:,} inceleme (tümünün {share:.0%} kadarı). Bir indirim, bir güncelleme, bir yayıncı "
        "ya da viral bir an getirmiş olabilir; kalıcı talep saymadan önce bakın.",
    # The old wording, still stored in runs saved before the flag was renamed (Nov 2026).
    "{period}: {n:,} reviews ({share:.0%} of all) in one period. Check whether a streamer/viral moment drove demand.":
        "{period}: tek dönemde {n:,} inceleme (tümünün {share:.0%} kadarı). "
        "Talebi bir yayıncının ya da viral bir anın getirip getirmediğine bakın.",
    "Excluding spike periods: {n:,} reviews, {rating:.0f}% positive.":
        "Sıçrama dönemleri hariç: {n:,} inceleme, %{rating:.0f} olumlu.",
    "Rated {lately:.0f}% positive in the last 12 months vs {overall:.0f}% all time "
    "({n:,} recent reviews): the problems may already be fixed.":
        "Son 12 ayda %{lately:.0f} olumlu, tüm zamanlarda %{overall:.0f} ({n:,} yeni inceleme): "
        "sorunlar çoktan düzeltilmiş olabilir.",
    "Only {share:.1%} of its reviews ({n:,}) came in the last 12 months. The audience may have moved on.":
        "İncelemelerinin yalnızca {share:.1%} kadarı ({n:,}) son 12 ayda geldi. Kitle başka oyunlara geçmiş olabilir.",
    "Currently {discount}% off. Review counts may be inflated by deep sales.":
        "Şu an %{discount} indirimde. Büyük indirimler inceleme sayılarını şişirmiş olabilir.",
    "Sells for ${price:.2f}. Low price inflates units and reviews.":
        "${price:.2f} fiyatla satılıyor. Düşük fiyat satış ve inceleme sayısını şişirir.",
    "Online multiplayer ({modes}): needs netcode, hard for small teams.":
        "Çevrim içi çok oyunculu ({modes}): ağ kodu gerektirir, küçük ekipler için zor.",
    "Tags {tags}: technically demanding to do well.": "{tags} etiketleri: iyi yapmak teknik açıdan zor.",
    "Tags {tags}: niche audience, harder to reach and market to.":
        "{tags} etiketleri: niş kitle, ulaşması ve pazarlaması daha zor.",
    "No store data (delisted or region-locked). The audience may be orphaned; verify manually.":
        "Mağaza verisi yok (kaldırılmış ya da bölgeye kilitli). Kitle sahipsiz kalmış olabilir; elle doğrulayın.",
    "Store type is '{type}', not a game.": "Mağaza türü '{type}', oyun değil.",
    "{share:.0%} of negative reviews compare it to AAA games (GTA etc.). "
    "Part of the disappointment is scope an indie can't deliver.":
        "Olumsuz incelemelerin {share:.0%} kadarı oyunu AAA oyunlarla (GTA vb.) karşılaştırıyor. "
        "Hayal kırıklığının bir kısmı bağımsız bir ekibin karşılayamayacağı bir kapsamdan.",

    # ---- risk labels (config.RISK_LABELS)
    "Review bomb": "İnceleme bombardımanı",
    "Rating without spikes": "Sıçramasız puan",
    "Review spike": "İnceleme sıçraması",
    # scoring.verdict / scoring.why: the game panel's one-line reading of the score
    "Many buyers ({n:,} reviews)": "Çok alıcı ({n:,} inceleme)",
    "Solid demand ({n:,} reviews)": "Sağlam talep ({n:,} inceleme)",
    "Few buyers ({n:,} reviews)": "Az alıcı ({n:,} inceleme)",
    "most of them unhappy ({rating:.0f}% positive)": "çoğu memnun değil (%{rating:.0f} olumlu)",
    "many of them unhappy ({rating:.0f}% positive)": "birçoğu memnun değil (%{rating:.0f} olumlu)",
    "only mildly unhappy ({rating:.0f}% positive)": "yalnızca biraz memnuniyetsiz (%{rating:.0f} olumlu)",
    "and players mostly like it ({rating:.0f}% positive)": "oyuncular çoğunlukla seviyor (%{rating:.0f} olumlu)",
    "{buyers}, {unhappy}.": "{buyers}, {unhappy}.",
    # risk.checks: why a check passed
    "none": "yok",
    "full price": "tam fiyat",
    "{d}% off": "%{d} indirimde",
    "free to play": "ücretsiz",
    "${price:.2f}": "${price:.2f}",
    "no online modes": "çevrim içi mod yok",
    "no niche tags": "niş etiket yok",
    "few AAA comparisons": "AAA karşılaştırması az",
    "reviews not read": "incelemeler okunmadı",
    "no demanding tags": "zorlayıcı etiket yok",
    "{share:.1%} of reviews in the last 12 months": "incelemelerin {share:.1%} kadarı son 12 ayda",
    "no review history": "inceleme geçmişi yok",
    "too few recent reviews": "son dönem incelemesi çok az",
    "last 12 months: {lately:.0f}% positive": "son 12 ay: %{lately:.0f} olumlu",
    # notices.slow_reviews
    "Steam's review service is slow": "Steam'in inceleme servisi yavaş",
    "Some pages take 40 s or more. The search keeps going; a game whose reviews fail still gets ranked.":
        "Bazı sayfalar 40 sn ya da daha uzun sürüyor. Arama devam ediyor; incelemeleri alınamayan bir oyun da sıralamaya girer.",
    "Deep discount": "Büyük indirim",
    "Very cheap": "Çok ucuz",
    "Online multiplayer": "Çevrim içi çok oyunculu",
    "Niche audience": "Niş kitle",
    "AAA expectations": "AAA beklentisi",
    "Hard tech": "Zor teknoloji",
    "Fading demand": "Azalan talep",
    "Already improved": "Zaten iyileşmiş",

    # ---- score card (scoring.explain)
    "Demand": "Talep",
    "Dissatisfaction": "Memnuniyetsizlik",
    "Fixability": "Düzeltilebilirlik",
    " ({adjusted:.0f}% with review-bomb periods removed)": " (inceleme bombardımanı dönemleri çıkarılınca %{adjusted:.0f})",
    "{fix:.0%} of complaint mentions are things a small team can fix (bugs, UI, performance...), not scope or genre. "
    "Not counted in the score: it is close to 100% for almost every game.":
        "Şikayetlerin {fix:.0%} kadarı küçük bir ekibin düzeltebileceği şeyler (hatalar, arayüz, performans...), "
        "kapsam ya da tür değil. Puana katılmaz: neredeyse her oyunda %100'e yakın.",
    "Reviews couldn't be mined, so {fix:.0%} is assumed.": "İncelemeler çıkarılamadı, bu yüzden {fix:.0%} varsayıldı.",
    "Reviews were read, but none matched a complaint category, so {fix:.0%} is assumed.":
        "İncelemeler okundu ama hiçbiri bir şikâyet kategorisine uymadı, bu yüzden {fix:.0%} varsayıldı.",

    # ---- review numbers and recent demand (report.py)
    "Steam's own numbers": "Steam'in kendi rakamları",
    "Steam's review histogram": "Steam inceleme grafiği",
    "SteamSpy estimate": "SteamSpy tahmini",
    " (SteamSpy says {rating:.0f}%)": " (SteamSpy'a göre %{rating:.0f})",
    "; {n:,} reviews from review-bomb periods count toward demand, not % positive":
        "; inceleme bombardımanı dönemlerinden {n:,} inceleme talebe sayılır, % olumluya sayılmaz",
    "{n:,} ({share:.0%})": "{n:,} ({share:.0%})",
    ", {rating:.0f}% positive": ", %{rating:.0f} olumlu",
    "{games:,} games, {demand:,} with demand, {under:,} underserved, {well:,} well served "
    "(unmet share {gap:.0%})":
        "{games:,} oyun, {demand:,} talep gören, {under:,} karşılanmamış, {well:,} iyi karşılanmış "
        "(karşılanmama oranı {gap:.0%})",
    ", {revenue} underserved revenue": ", karşılanmamışların geliri {revenue}",
    ", median price {median} (middle half {lo}-{hi}": ", medyan fiyat {median} (ortadaki yarı {lo}-{hi}",
    "; well served {price}": "; iyi karşılanmışlar {price}",

    # ---- complaints (mining/lexicon.py) and trends
    "Bad controls / clunky feel": "Kötü kontroller / hantal his",
    "Satisfying, tactile interactions": "Tatmin edici, dokunsal etkileşimler",
    "Game-breaking bugs": "Oyunu bozan hatalar",
    "Flawless execution and polish": "Kusursuz yapım ve cila",
    "Confusing UI / UX": "Kafa karıştırıcı arayüz / kullanım",
    "Seamless, intuitive UX as a selling point": "Satış noktası olarak akıcı, sezgisel kullanım",
    "Too little content / shallow progression": "Az içerik / sığ ilerleme",
    "Deep, early progression systems": "Erkenden başlayan derin ilerleme sistemleri",
    "Poor performance / optimization": "Kötü performans / optimizasyon",
    "Smooth performance on modest hardware": "Mütevazı donanımda akıcı performans",
    "Abandoned by developers / no updates": "Geliştiriciler bırakmış / güncelleme yok",
    "Ship complete, then keep updating and talking to players":
        "Eksiksiz çıkar, sonra güncellemeye ve oyuncularla konuşmaya devam et",
    "Not a real simulation / unrealistic": "Gerçek simülasyon değil / gerçekçi değil",
    "Authentic simulation depth in the core activity": "Ana etkinlikte gerçekçi simülasyon derinliği",
    "Players expect AAA-scale scope": "Oyuncular AAA ölçeğinde kapsam bekliyor",
    "Out of indie scope: don't chase it, position the game honestly":
        "Bağımsız ekip kapsamının dışında: peşinden koşma, oyunu dürüstçe konumlandır",
    "Not worth the price / pay-to-win": "Fiyatına değmez / parayla kazanma",
    "Fair price, no pay-to-win": "Adil fiyat, parayla kazanma yok",
    "Cheaters / hackers": "Hileciler / hackerlar",
    "Fair, protected multiplayer": "Adil, korunan çok oyunculu mod",
    "still common lately": "son zamanlarda hâlâ yaygın",
    "less common lately": "son zamanlarda daha az",
    "rarely mentioned lately": "son zamanlarda nadiren anılıyor",

    # ---- progress (pipeline)
    "Starting...": "Başlıyor...",
    "Listing games tagged {tag} from the Steam store": "Steam mağazasından {tag} etiketli oyunlar listeleniyor",
    "Checking store type: {name}": "Mağaza türü kontrol ediliyor: {name}",
    "Analyzing games": "Oyunlar analiz ediliyor",
    "Analyzed {name}": "Analiz edildi: {name}",
    "Reading every rated game from the Steam store": "Steam mağazasından puanlı bütün oyunlar okunuyor",
    "A tag counts the games that have it among their first 7 tags, so it has fewer games than its search finds.":
        "Bir etiket, onu ilk 7 etiketi arasında taşıyan oyunları sayar; bu yüzden aramasının bulduğundan daha az oyunu olur.",
    "Cancelled": "İptal edildi",

    # ---- web server
    "Steam tags": "Steam etiketleri",
    "Minimum reviews": "En az inceleme",
    "% positive from": "% olumlu (en az)",
    "% positive to": "% olumlu (en çok)",
    "Games to analyze": "Analiz edilecek oyun",
    "Reviews read per game": "Oyun başına okunan inceleme",
    "'% positive from' must not be higher than '% positive to'":
        "'% olumlu (en az)', '% olumlu (en çok)' değerinden büyük olamaz",
    "Check the filters": "Filtreleri kontrol edin",
    "Fix the highlighted values and try again.": "İşaretli değerleri düzeltip tekrar deneyin.",
    "AppID must be a positive number.": "AppID pozitif bir sayı olmalı.",
    "Game not found": "Oyun bulunamadı",
    "SteamSpy has no data for AppID {appid}.": "SteamSpy'da AppID {appid} için veri yok.",
    "Check the number on the game's Steam store page (store.steampowered.com/app/<AppID>/). "
    "Unreleased or very new games may not be listed yet.":
        "Numarayı oyunun Steam mağaza sayfasından kontrol edin (store.steampowered.com/app/<AppID>/). "
        "Çıkmamış ya da çok yeni oyunlar henüz listelenmemiş olabilir.",
    "This run no longer exists. It may have been deleted, or the server was restarted while it was running.":
        "Bu tarama artık yok. Silinmiş olabilir ya da çalışırken sunucu yeniden başlatılmış olabilir.",
    "This run doesn't exist.": "Böyle bir tarama yok.",
    "The run hasn't finished yet.": "Tarama henüz bitmedi.",

    # ---- shared by the CLI and the report
    "Game": "Oyun",
    "Games": "Oyunlar",
    "Name": "Ad",
    "Score": "Puan",
    "Reviews": "İnceleme",
    "% Pos": "% Olumlu",
    "Price": "Fiyat",
    "Tag": "Etiket",
    "Unmet share": "Karşılanmama oranı",
    "Ranking": "Sıralama",
    "Risks": "Riskler",
    "Top complaint": "En büyük şikayet",
    "With demand": "Talep gören",
    "Underserved": "Karşılanmamış",
    "Underserved revenue": "Karşılanmamış gelir",
    "Well served ({pct}%+)": "İyi karşılanmış (%{pct}+)",
    "Market:": "Pazar:",
    "{tag}: opportunity ranking": "{tag}: fırsat sıralaması",
    "({rating} without review bombs)": "(inceleme bombardımanı hariç {rating})",
    "Est. revenue (x45)": "Tahmini gelir (x45)",
    "Complaint": "Şikayet",
    "% of neg.": "Olumsuzların %'si",
    "Lately": "Son zamanlarda",
    "Design pillar": "Tasarım ilkesi",
    "Great idea, bad execution?": "İyi fikir, kötü yapım mı?",
    "No English negative reviews to mine.": "İncelenecek İngilizce olumsuz inceleme yok.",
    "Review numbers: {source}": "İnceleme rakamları: {source}",
    "Risk checks": "Risk kontrolleri",
    "Serious": "Ciddi",
    "Caution": "Dikkat",
    "Note": "Not",

    # ---- CLI (cli.py)
    "use at most {n} tags": "en fazla {n} etiket kullanın",
    "Fetching games tagged '{tag}'...": "'{tag}' etiketli oyunlar alınıyor...",
    "{message} (page {done}/{total})": "{message} (sayfa {done}/{total})",
    "Checking store type (games only)...": "Mağaza türü kontrol ediliyor (yalnızca oyunlar)...",
    "{tag}: {n} of {total} games with >={min} reviews and {lo:g}-{hi:g}% positive":
        "{tag}: {total} oyundan {n} tanesinin >={min} incelemesi var ve %{lo:g}-{hi:g} olumlu",
    "AppID": "AppID",
    "Est. units (x45)": "Tahmini satış (x45)",
    "Est. revenue (x30-x100)": "Tahmini gelir (x30-x100)",
    "unlisted": "mağazada yok",
    "Bold review counts = 500+ (ideal demand). Revenue is at the US price, after VAT, refunds "
    "and Steam's share, before discounts and the publisher's share.":
        "Kalın inceleme sayıları = 500+ (ideal talep). Gelir ABD fiyatıyla hesaplanır; "
        "KDV, iade ve Steam payı düşülmüş, indirimler ve yayıncı payı düşülmemiştir.",
    "Excluded non-games: {names}": "Oyun olmadığı için çıkarılanlar: {names}",
    "Next: mr analyze <AppID>, or mr report --tag ...": "Sonraki adım: mr analyze <AppID> ya da mr report --tag ...",
    "Fetching SteamSpy, Steam store data and reviews...": "SteamSpy, Steam mağaza verileri ve incelemeler alınıyor...",
    "Report written to {path} (the run is also saved: mr runs, or Past runs in mr ui)":
        "Rapor {path} dosyasına yazıldı (tarama da kaydedildi: mr runs ya da mr ui'de Geçmiş taramalar)",
    "Markets: tags by earlier entrants' hit rate (>={min} reviews, {lo:g}-{hi:g}% positive)":
        "Pazarlar: önceki oyunlarının hit oranına göre etiketler (>={min} inceleme, %{lo:g}-{hi:g} olumlu)",
    "Ranked by the earlier entrants' hit rate: of the games the store dates 48-24 months ago, the share now at 500+ reviews and 80%+ positive. In a backtest it was the one market measure that predicted how new games did; well-served games, market size and the unmet share (underserved / (underserved + well served)) did not.":
        "Önceki oyunların hit oranına göre sıralı: mağazanın 48-24 ay önce çıkmış gösterdiği oyunlardan şu an 500+ incelemede %80+ olumlu olanların payı. Geriye dönük testte yeni oyunların nasıl iş çıkaracağını öngören tek pazar ölçüsü buydu; iyi karşılanmış oyun sayısı, pazar büyüklüğü ve karşılanmama oranı (karşılanmamış / (karşılanmamış + iyi karşılanmış)) öngörmedi.",
    "Earlier hits": "Önceki hitler",
    "Sorted by the low end of that rate's 95% range, so a tag with few such games needs a clearly higher rate to rank high.":
        "Sıralama bu oranın %95 aralığının alt ucuna göredir; bu yüzden bu tür oyunu az olan bir etiketin üstlere çıkması için oranının belirgin şekilde yüksek olması gerekir.",
    "Skipped {n} tags SteamSpy can't search (search them one by one with mr discover).":
        "SteamSpy'ın arayamadığı {n} etiket atlandı (onları mr discover ile tek tek arayın).",
    "Could not read {tag}:": "{tag} okunamadı:",
    "Reading the Steam tag list": "Steam etiket listesi okunuyor",
    "Next: mr report --tag <Tag>": "Sonraki adım: mr report --tag <Etiket>",
    "No saved runs yet. Run mr report --tag ..., or search in mr ui.":
        "Henüz kayıtlı tarama yok. mr report --tag ... çalıştırın ya da mr ui'de arama yapın.",
    "Saved runs": "Kayıtlı taramalar",
    "Date": "Tarih",
    "Kind": "Tür",
    "Search": "Arama",
    "Rows": "Satır",
    "markets": "pazarlar",
    "tag": "etiket",
    "Reviews: {n} ({rating} positive)   Price: {price}   Owners (SteamSpy): {owners}":
        "İnceleme: {n} ({rating} olumlu)   Fiyat: {price}   Sahip (SteamSpy): {owners}",
    "Reviews in the last 12 months: {recent}": "Son 12 aydaki incelemeler: {recent}",
    "Released: {date}   Categories: {categories}": "Çıkış: {date}   Kategoriler: {categories}",
    "Top tags: {tags}": "Öne çıkan etiketler: {tags}",
    "Box Method: ~{units} units (x45), revenue {low} - {high} (x30-x100) after VAT, refunds and Steam's share":
        "Box Method: ~{units} satış (x45), KDV, iade ve Steam payından sonra gelir {low} - {high} (x30-x100)",
    "Revenue uses an average price of {average} ({parts}; the rest: US price {us})":
        "Gelir, ortalama {average} fiyatla hesaplandı ({parts}; kalanı ABD fiyatı {us})",
    "{share} of reviews in {language}: {price}": "incelemelerin {share} kadarı {language}: {price}",
    "Turkish": "Türkçe",
    "Simplified Chinese": "Basitleştirilmiş Çince",
    "Russian": "Rusça",
    "Brazilian Portuguese": "Brezilya Portekizcesi",
    "Korean": "Korece",
    "Japanese": "Japonca",
    "Traditional Chinese": "Geleneksel Çince",
    "Opportunity score: {score:.0f}/100": "Fırsat puanı: {score:.0f}/100",
    "Review texts unavailable:": "İnceleme metinleri alınamadı:",
    "Severity": "Önem",
    "Check": "Kontrol",
    "Finding": "Bulgu",
    "No risk flags.": "Risk işareti yok.",
    "No review histogram available; spike checks skipped.": "İnceleme grafiği yok; sıçrama kontrolleri atlandı.",
    "What went wrong ({n} negative reviews)": "Neler ters gitti ({n} olumsuz inceleme)",
    "Lately ({n} from last 12 mo)": "Son zamanlarda (son 12 aydan {n})",
    "Design pillar (do this instead)": "Tasarım ilkesi (bunun yerine bunu yap)",
    "Half most helpful, half newest reviews; reviews written under 2 h of play count half.":
        "Yarısı en faydalı, yarısı en yeni incelemeler; 2 saatten az oynanarak yazılan incelemeler yarım sayılır.",
    "{complaint} - what players say:": "{complaint} - oyuncular ne diyor:",
    "{idea} of negative reviews still praise the idea or its potential.  Fixable complaints: {fix} of mentions.":
        "Olumsuz incelemelerin {idea} kadarı yine de fikri ya da potansiyelini övüyor.  "
        "Düzeltilebilir şikayetler: anılanların {fix} kadarı.",
    "(common phrases in {n} positive reviews): {phrases}": "({n} olumlu incelemede sık geçen ifadeler): {phrases}",
    "Players liked:": "Oyuncuların sevdikleri:",

    # ---- the Markdown report (templates/report.md.j2)
    "Underserved Audience Report: {tag}": "Karşılanmamış Kitle Raporu: {tag}",
    "Generated {date} by market-researcher.": "market-researcher tarafından {date} tarihinde oluşturuldu.",
    "Filters: >= {min} reviews, {lo}-{hi}% positive, games only.":
        "Filtreler: >= {min} inceleme, %{lo}-{hi} olumlu, yalnızca oyunlar.",
    "Analyzed the {n} highest-demand of {candidates} candidates (out of {total} games in the tag).":
        "{candidates} adaydan en çok talep gören {n} tanesi analiz edildi (etiketteki {total} oyun içinden).",
    '"Well served" = {pct}%+ positive; the gap is the share of underserved among those two groups.':
        '"İyi karşılanmış" = %{pct}+ olumlu; boşluk, bu iki grup içinde karşılanmamışların payıdır.',
    "(score {score})": "(puan {score})",
    "Steam store": "Steam mağazası",
    "Released {date}": "Çıkış {date}",
    "Demand:": "Talep:",
    "{n} reviews, {owners} owners (SteamSpy). Box Method: ~{units} units at {price}, revenue {low} - {high} after VAT, refunds and Steam's share.":
        "{n} inceleme, {owners} sahip (SteamSpy). Box Method: {price} fiyatla ~{units} satış, KDV, iade ve Steam payından sonra gelir {low} - {high}.",
    "Recent demand:": "Yakın dönem talebi:",
    "{recent} of its reviews came in the last 12 months.": "İncelemelerinin {recent} kadarı son 12 ayda geldi.",
    "Satisfaction:": "Memnuniyet:",
    "{rating} positive": "{rating} olumlu",
    ", {rating} with review bombs removed": ", inceleme bombardımanları çıkarılınca {rating}",
    "Tags:": "Etiketler:",
    "{pct} of negative reviews still praise the idea or its potential.":
        "Olumsuz incelemelerin {pct} kadarı yine de fikri ya da potansiyelini övüyor.",
    "What players love (keep it)": "Oyuncuların sevdiği (korunmalı)",
    "Common phrases in {n} positive reviews: {phrases}": "{n} olumlu incelemede sık geçen ifadeler: {phrases}",
    "Players liked: {phrases}": "Oyuncuların sevdikleri: {phrases}",
    "Mistakes to avoid": "Kaçınılacak hatalar",
    "Don't:": "Yapma:",
    "{complaint} (in {pct} of negative reviews).": "{complaint} (olumsuz incelemelerin {pct} kadarında).",
    "Do:": "Yap:",
    "Review texts unavailable: {error}": "İnceleme metinleri alınamadı: {error}",
    "Excluded / notes": "Çıkarılanlar / notlar",
    "Not games: {names}": "Oyun olmayanlar: {names}",
    "No store page (delisted or region-locked), analyzed anyway: {names}":
        "Mağaza sayfası yok (kaldırılmış ya da bölgeye kilitli), yine de analiz edildi: {names}",
    "Estimates use the undiscounted price, before Steam's cut, regional pricing and discounts. Review mining is":
        "Tahminler indirimsiz fiyatı kullanır; Steam payı, bölgesel fiyatlar ve indirimler düşülmemiştir. İnceleme analizi",
    "keyword-based and English-only; read the quotes before trusting the percentages.":
        "anahtar kelimeye dayalıdır ve yalnızca İngilizcedir; yüzdelere güvenmeden önce alıntıları okuyun.",
    # Opportunity summary (local LLM)
    "The model {model} isn't downloaded": "{model} modeli indirilmemiş",
    "The opportunity summary is written by {model}, a local model run by Ollama.":
        "Fırsat özetini, Ollama'nın çalıştırdığı yerel model {model} yazıyor.",
    "Download it once in a terminal: ollama pull {model}": "Bir terminalde bir kez indirin: ollama pull {model}",
    "Ollama isn't running": "Ollama çalışmıyor",
    "The opportunity summary is written by a local model, and Ollama runs it.":
        "Fırsat özetini yerel bir model yazıyor ve onu Ollama çalıştırıyor.",
    "Start the Ollama app (or install it from ollama.com), then try again.":
        "Ollama uygulamasını başlatın (ya da ollama.com'dan kurun), sonra tekrar deneyin.",
    "Writing the opportunity summary with {model} (about a minute)...":
        "Fırsat özeti {model} ile yazılıyor (yaklaşık bir dakika)...",
    "Opportunity summary": "Fırsat özeti",
    "Written by the local model {model} from the evidence of the top {n} games below. It can be wrong: check it against the games.":
        "Yerel model {model}, aşağıdaki ilk {n} oyunun verilerinden yazdı. Yanılabilir: oyunlarla karşılaştırarak okuyun.",
    "What players love": "Oyuncuların sevdiği",
    "Shared complaints": "Ortak şikayetler",
    "A better game would": "Daha iyi bir oyun",
    "Caveats": "Dikkat",
    # Game summary (local LLM)
    "Open the game again: its analysis is no longer in memory.": "Oyunu yeniden açın: analizi artık bellekte değil.",
    "This game isn't part of the run.": "Bu oyun bu aramada yok.",
    "Analyze this game again to star it.": "Yıldızlamak için bu oyunu yeniden analiz edin.",
    "This game isn't on the shortlist.": "Bu oyun kısa listede yok.",
    "Read by the local model": "Yerel modelin yorumu",
    "Written by the local model {model}. It can be wrong: check it against the reviews.":
        "Yerel model {model} yazdı. Yanılabilir: incelemelerle karşılaştırarak okuyun.",
    "Complaints no category covers:": "Hiçbir kategoriye girmeyen şikayetler:",
    "The local model {model} is reading the game (under a minute)...":
        "Yerel model {model} oyunu okuyor (bir dakikadan kısa)...",
    "({model}, {seconds:.0f} s; it can be wrong)": "({model}, {seconds:.0f} sn; yanılabilir)",
    "Removed {n:,} expired entries. Cache file: {before:.0f} MB -> {after:.0f} MB.":
        "Süresi dolmuş {n:,} kayıt silindi. Önbellek dosyası: {before:.0f} MB -> {after:.0f} MB.",
    "The cache takes {mb:,.0f} MB": "Önbellek {mb:,.0f} MB yer kaplıyor",
    "Old downloads stay on disk until you remove them.": "Eski indirmeler siz silene kadar diskte kalır.",
    "Clean it up with the cache button in the top bar. Saved runs and the shortlist are kept.":
        "Üst bardaki önbellek düğmesinden temizleyin. Kayıtlı taramalar ve kısa liste silinmez.",
    "A search is running": "Bir arama sürüyor",
    "Track record: not measured; the tag is too broad ({n:,} games with 10+ reviews).":
        "Geçmiş başarı: ölçülmedi; etiket çok geniş (10+ incelemeli {n:,} oyun).",
    "Track record: only {n} games released {first} to {last}; too few to tell.":
        "Geçmiş başarı: {first} ile {last} arasında yalnızca {n} oyun çıktı; bir şey söylemek için çok az.",
    "Track record: {hits} of {n} games released {first} to {last} became hits ({rate:.0%}; "
    "500+ reviews at 80%+ positive in their first 2 years).":
        "Geçmiş başarı: {first} ile {last} arasında çıkan {n} oyundan {hits} tanesi başarılı oldu ({rate:.0%}; "
        "ilk 2 yılında %80+ olumlu 500+ inceleme).",
    "Reading review histories": "İnceleme geçmişleri okunuyor",
    "The cache can't be cleaned while a search is using it.": "Bir arama kullanırken önbellek temizlenemez.",
    "Wait for it to finish or cancel it, then try again.": "Bitmesini bekleyin ya da iptal edin, sonra tekrar deneyin.",
    # regional prices
    "No regional prices": "Bölgesel fiyat yok",
    "Steam lists no price for this game in any region: it is free, unreleased or delisted.":
        "Steam bu oyun için hiçbir bölgede fiyat göstermiyor: ücretsiz, henüz çıkmamış ya da mağazadan kaldırılmış.",
    "Prices shown without dollar figures": "Fiyatlar dolar karşılığı olmadan gösteriliyor",
    "The exchange rates couldn't be loaded: {error}": "Döviz kurları yüklenemedi: {error}",
    "United States": "Amerika Birleşik Devletleri",
    "Canada": "Kanada",
    "Mexico": "Meksika",
    "Brazil": "Brezilya",
    "Argentina": "Arjantin",
    "Chile": "Şili",
    "Colombia": "Kolombiya",
    "Costa Rica": "Kosta Rika",
    "United Kingdom": "Birleşik Krallık",
    "Germany": "Almanya",
    "Switzerland": "İsviçre",
    "Norway": "Norveç",
    "Poland": "Polonya",
    "Ukraine": "Ukrayna",
    "Russia": "Rusya",
    "Kazakhstan": "Kazakistan",
    "Azerbaijan": "Azerbaycan",
    "Turkey": "Türkiye",
    "Israel": "İsrail",
    "Saudi Arabia": "Suudi Arabistan",
    "United Arab Emirates": "Birleşik Arap Emirlikleri",
    "Qatar": "Katar",
    "Kuwait": "Kuveyt",
    "South Africa": "Güney Afrika",
    "India": "Hindistan",
    "Indonesia": "Endonezya",
    "Malaysia": "Malezya",
    "Singapore": "Singapur",
    "Philippines": "Filipinler",
    "Thailand": "Tayland",
    "China": "Çin",
    "Taiwan": "Tayvan",
    "Japan": "Japonya",
    "South Korea": "Güney Kore",
    "Australia": "Avustralya",
    "New Zealand": "Yeni Zelanda",
    "--prices: reading every region's price for {n} games (about a minute each the first time)":
        "--prices: {n} oyun için her bölgenin fiyatı okunuyor (ilk seferde her biri yaklaşık bir dakika)",
    "Regional prices: {game}": "Bölgesel fiyatlar: {game}",
    "Regional prices": "Bölgesel fiyatlar",
    "Country": "Ülke",
    "In dollars": "Dolar olarak",
    "vs US": "ABD'ye göre",
    "Not sold": "Satılmıyor",
    "({pct} off now)": "(şu an {pct} indirimli)",
    "Undiscounted prices from the Steam store, cheapest first.": "Steam mağazasından indirimsiz fiyatlar, en ucuzdan başlayarak.",
    "Exchange rates by [Exchange Rate API](https://www.exchangerate-api.com), {date}.":
        "Kurlar: [Exchange Rate API](https://www.exchangerate-api.com), {date}.",
    "Couldn't load the regional prices of {game}": "{game} için bölgesel fiyatlar yüklenemedi",
    "Peru": "Peru",
    "Uruguay": "Uruguay",
    "Pakistan": "Pakistan",
    "Vietnam": "Vietnam",
    "Hong Kong": "Hong Kong",
    # the score since #12: similar games' hits
    " Penalty -{points} ({names}).":
        " Ceza -{points} ({names}).",
    "(penalty -{points:.0f} for {names})":
        "({names} için -{points:.0f} ceza)",
    "25% hits or more = 100, minus points for risk flags. In a backtest over 12,000 games this predicted how new games in the niche did; demand and dissatisfaction added nothing, so they are shown but not counted.":
        "%25 veya daha fazla hit = 100; risk işaretleri puan düşürür. 12.000 oyunluk geriye dönük bir testte bu, nişteki yeni oyunların nasıl iş çıkaracağını öngördü; talep ve memnuniyetsizlik bir şey katmadı, bu yüzden gösterilir ama puana katılmaz.",
    "Analyzed {n} game(s). The score counts how often each game's similar games became hits, so it needs the list of every rated Steam game (~4 min the first time, then cached for a week).":
        "{n} oyun analiz edildi. Puan, her oyunun benzer oyunlarının ne sıklıkla hit olduğunu sayar; bu yüzden Steam'deki tüm puanlı oyunların listesi gerekir (ilk seferde ~4 dk, sonra bir hafta önbellekten).",
    "Couldn't read the similar games, so there are no scores":
        "Benzer oyunlar okunamadı, bu yüzden puan yok",
    "Every analyzed game scored 0: their similar games rarely became hits, or risk penalties were as big as the score.":
        "Analiz edilen her oyunun puanı 0: benzer oyunları nadiren hit oldu ya da risk cezaları puan kadar büyüktü.",
    "None of the analyzed games has {n}+ similar games released 48 to 24 months ago, so none has a score.":
        "Analiz edilen oyunların hiçbirinin 48 ile 24 ay önce çıkmış {n}+ benzer oyunu yok, bu yüzden hiçbirinin puanı yok.",
    "Not counted:":
        "Puana katılmayanlar:",
    "Not counted: demand {demand}, dissatisfaction {dissatisfaction} at {rating} positive, fixability {fixability}":
        "Puana katılmayanlar: talep {demand}, {rating} olumluda memnuniyetsizlik {dissatisfaction}, düzeltilebilirlik {fixability}",
    "Not measured yet: it needs the list of every rated Steam game (~4 min the first time, then cached for a week).":
        "Henüz ölçülmedi: Steam'deki tüm puanlı oyunların listesi gerekiyor (ilk seferde ~4 dk, sonra bir hafta önbellekten).",
    "Only {n} similar games (sharing 2 of its first 3 tags: {tags}) were released {first} to {last}; too few to tell.":
        "{first} ile {last} arasında yalnızca {n} benzer oyun (ilk 3 etiketinden 2'sini paylaşan: {tags}) çıktı; bir şey söylemek için çok az.",
    "Opportunity score: not measured":
        "Fırsat puanı: ölçülmedi",
    "Score not measured yet":
        "Puan henüz ölçülmedi",
    "Scores not measured yet":
        "Puanlar henüz ölçülmedi",
    "Similar games often became hits":
        "Benzer oyunlar sık sık hit oldu",
    "Similar games rarely became hits":
        "Benzer oyunlar nadiren hit oldu",
    "Similar games sometimes became hits":
        "Benzer oyunlar ara sıra hit oldu",
    "Similar games share 2 of its first 3 Steam tags; counted are those released 48 to 24 months ago, and a hit has 500+ reviews at 80%+ positive.":
        "Benzer oyunlar, oyunun ilk 3 Steam etiketinden 2'sini paylaşır; 48 ile 24 ay önce çıkanlar sayılır ve hit, %80+ olumluyla 500+ incelemesi olan oyundur.",
    "Similar games' hits":
        "Benzer oyunların hitleri",
    "Similar games:":
        "Benzer oyunlar:",
    "Steam's store search doesn't list this game (it needs 10+ reviews), so its similar games can't be found.":
        "Steam mağaza araması bu oyunu listelemiyor (10+ inceleme gerekir), bu yüzden benzer oyunları bulunamıyor.",
    "The ranking fills in by itself once the list is read.":
        "Liste okununca sıralama kendiliğinden dolar.",
    "The score (0-100) counts how often the game's similar games became hits.":
        "Puan (0-100), oyunun benzer oyunlarının ne sıklıkla hit olduğunu sayar.",
    "This game is {detail}, so it isn't an underserved audience: a new game has less to do better. The score doesn't count this either way.":
        "Bu oyun {detail}, yani karşılanmamış bir kitle değil: yeni bir oyunun daha iyi yapabileceği şey daha az. Puan bunu ne olumlu ne olumsuz sayar.",
    "Too few similar games":
        "Çok az benzer oyun",
    "demand {demand}, dissatisfaction {dissatisfaction}, fixability {fixability}":
        "talep {demand}, memnuniyetsizlik {dissatisfaction}, düzeltilebilirlik {fixability}",
    "{full:.0%}+ = 100%.":
        "{full:.0%}+ = %100.",
    "{hits} of {n} similar games (sharing 2 of its first 3 tags: {tags}) released {first} to {last} now have 500+ reviews at 80%+ positive ({rate:.0%}).":
        "{first} ile {last} arasında çıkan {n} benzer oyundan (ilk 3 etiketinden 2'sini paylaşan: {tags}) {hits} tanesinin şu an %80+ olumluyla 500+ incelemesi var ({rate:.0%}).",
    "{n:,} reviews. Log scale: {lo} reviews = 0%, {hi:,}+ = 100%. Not counted: once the similar games are known, it adds nothing.":
        "{n:,} inceleme. Logaritmik ölçek: {lo} inceleme = %0, {hi:,}+ = %100. Puana katılmaz: benzer oyunlar bilindiğinde bir şey katmıyor.",
    "{rating}. {max:g}%+ positive = 0%, {min:g}% = 100%. Not counted: in the backtest, how unhappy (or happy) a game's players were said nothing about how new games did.":
        "{rating}. %{max:g}+ olumlu = %0, %{min:g} = %100. Puana katılmaz: geriye dönük testte bir oyunun oyuncularının ne kadar memnuniyetsiz (ya da memnun) olduğu, yeni oyunların nasıl iş çıkaracağı hakkında bir şey söylemedi.",
}
