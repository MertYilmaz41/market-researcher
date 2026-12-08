"""Keyword lexicon for complaint categories.

Each pattern is a regex fragment matched with word boundaries on lowercased text.
`negatable` categories ignore matches preceded by a negation ("no bugs", "never crashed").
Pillars follow CodeMonkey's "Turning Complaints into Design Pillars".
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Category:
    code: str
    label: str
    pillar: str
    fixable: bool  # can a small indie team fix this?
    negatable: bool
    patterns: tuple[str, ...]


# A vehicle crashing is not the game crashing (#14): "crashed my car", "i crashed the airplane", "crash site". Its
# subject before the word ("my plane crashed", "planes randomly crashing") is checked by CRASH_SUBJECT in
# keywords._hits, since a lookbehind can't vary in length. Not "rig" (a PC) nor "ai"/"drivers" ("frequent crashes"
# after "ai dialog", "video drivers"). Across the fixtures and 7,830 cached negative reviews (Nov 2026) the two drop
# 21 of 741 "crash" matches, all vehicle crashes (a few complain of a flight sim wrongly saying "you crashed").
VEHICLES = (r"(?:cars?|trucks?|lorr(?:y|ies)|bus(?:es)?|vans?|vehicles?|(?:air)?planes?|aircraft|jets?|helicopters?"
            r"|ships?|boats?|(?:motor)?bikes?|motorcycles?|trains?|tractors?|karts?|drones?)")
CRASH = (r"crash(?:es|ed|ing)?(?! into| (?:site|land\w*)\b)"
         r"(?! (?:(?:my|the|a|an|all|your|his|her|their|our|its|another|other|every|this|that) (?:\w+ )?)?" + VEHICLES + r"\b)")
CRASH_SUBJECT = r"\b" + VEHICLES + r"(?:\W+(?!game\b|it\b|pc\b|computer\b|steam\b|everything\b)\w+){0,2}\W+$"
# An abandoned place in the game world is not an abandoned game: "a spooky, but seemingly abandoned, ruin"
# (Ruinarch), "its abandoned school setting". "abandoned" followed by a place (at most one other word between,
# not "the", "it" etc.) doesn't count. Not "ship": "the devs have abandoned ship". In 4,046 cached negative
# reviews (Dec 2026) it drops 5 of 400 "abandon" matches, all places in the game (a village, buildings,
# structures, train tracks, a ruin); in the fixtures, only the school.
PLACES = (r"(?:ruins?|schools?|houses?|homes?|buildings?|structures?|cit(?:y|ies)|towns?|villages?|mines?|factor(?:y|ies)"
          r"|castles?|mansions?|hospitals?|asylums?|stations?|facilit(?:y|ies)|planets?|islands?|colon(?:y|ies)"
          r"|settlements?|warehouses?|church(?:es)?|temples?|bunkers?|labs?|laborator(?:y|ies)|prisons?|hotels?|farms?"
          r"|cabins?|places?|locations?|tunnels?|caves?|malls?|camps?|outposts?|forts?|fortress(?:es)?"
          r"|spaceships?|areas?|zones?|lands?|world|streets?|roads?|railways?|tracks?|bases?)")
ABANDONED = (r"abb?andon(?!ed[\s,]+(?:(?!(?:the|this|that|it|its|their|our|my|your|his|her|a|an|by|and|or|to|in"
             r"|after|before|for|game|games|development|project|support)\b)[a-z'-]+[\s,]+)?" + PLACES + r"\b)\w*")


CATEGORIES: tuple[Category, ...] = (
    Category(
        "controls", "Bad controls / clunky feel",
        "Satisfying, tactile interactions", True, False,
        (r"(?<!damage )(?<!good )(?<!great )(?<!tight )(?<!awesome )(?<!your )controls?(?! over| of | feel (?:great|good|tight))", r"control scheme", r"clunky", r"janky", r"jank", r"unresponsive", r"stiff", r"awkward",
         r"floaty", r"sluggish", r"input lag", r"keybind(?:ing)?s?", r"rebind",
         r"camera (?:is|was) (?:bad|awful|terrible|annoying)", r"invert(?:ed)? (?:camera|mouse|y)", r"hard to control",
         r"st(?:ee|ea)ring", r"sensitivity", r"wonky", r"handles like", r"feels? (?:\w+ )?(?:notchy|weird|off|floaty|heavy)",
         r"camera (?:\w+ ){0,2}(?:jumps|gets locked|is locked|is awful|sucks)", r"(?:bad|poor|terrible|awful|horrible) driving",
         r"driving (?:mechanics?|mechanism|model) (?:is|was|are|were) (?:\w+ )?(?:bad|poor|terrible|awful|horrible)",
         r"physics (?:is|are|was|were) (?:\w+ ){0,2}(?:bad|terrible|awful|broken|weird|janky|wonky|worst|horrible)",
         r"(?:bad|poor|terrible|awful|horrible|weird|broken|janky|wonky|no) (?:\w+ )?physics",
         r"bounc(?:es|ing|y)", r"back ?flips?", r"flipp(?:ed|ing)", r"on (?:its|it'?s|the|their) roof"),
    ),
    Category(
        "bugs", "Game-breaking bugs",
        "Flawless execution and polish", True, True,
        (r"bugs?", r"bugged", r"buggy", r"glitch(?:es|ed|y)?", CRASH,r"broken(?! promises?)",
         r"freez(?:e|es|ing)|froze", r"soft ?(?:lock|block)(?:ed)?", r"clip(?:s|ping)? through",
         r"(?:get|gets|got|getting) stuck(?! in (?:the )?mud)", r"stuck (?:in|on|at|inside) (?:the |a |an )?(?:walls?|floor|doors?|terrain|ground|loading|menus?|tutorial|place|objects?)",
         r"(?:does not|doesn'?t|won'?t|wont|will not) (?:even )?(?:run|launch|start|open)",
         r"got (?:the game|it) to (?:work|run|launch|start|open)", r"save (?:file )?(?:corrupt\w*|lost|deleted)", r"lost (?:my )?progress",
         r"game[- ]breaking", r"unplayable", r"(?:doesn'?t|don'?t) (?:always )?work", r"not working"),
    ),
    Category(
        "ui_ux", "Confusing UI / UX",
        "Seamless, intuitive UX as a selling point", True, False,
        (r"ui", r"user interface", r"interface", r"(?<!main )menus?", r"hud", r"confusing", r"unintuitive",
         r"not intuitive", r"(?:no|bad|poor|useless|terrible) tutorial", r"lack of (?:a )?tutorial",
         r"tutorials? (?:is|was|are|were) (?:\w+ )?(?:bad|useless|lacking|confusing|terrible|unusable|awful|boring|broken)",
         r"tutorials? (?:does not|doesn'?t|did not|didn'?t) (?:\w+ )?(?:help|explain|do|work|teach)", r"no explanation",
         r"doesn'?t explain", r"hard to (?:understand|figure)", r"no idea (?:what|how)", r"figure out (?:what|how)",
         r"(?:does not|doesn'?t|did not|didn'?t) (?:tell|show) (?:you|me)", r"(?:is|are|was|were) not clear", r"unclear",
         r"(?:bad|poor|horrid|terrible|awful|broken|machine|half[- ]baked|missing) translat\w*|poorly translated|translation (?:is|was) (?:\w+ )?(?:bad|poor|terrible|awful|broken|half[- ]baked)",
         r"(?:badly|horribly|poorly) explained|not (?:\w+ )?explained|explained (?:badly|poorly)",
         r"(?:can'?t|cannot|unable to) (?:even )?(?:read|see) (?:the )?(?:text|codes|it|anything)", r"(?:change|set) the language|language (?:settings|options)"),
    ),
    Category(
        "content", "Too little content / shallow progression",
        "Deep, early progression systems", True, False,
        (r"repetitive", r"boring", r"boredom", r"tedious", r"grind(?:y|ing)?", r"shallow", r"(?:no|zero) content",
         r"lack(?:s|ing)? (?:of )?(?:content|features|depth|variety)", r"bare[- ]?bones", r"sparse", r"busy ?work",
         r"copy[ /-]?past(?:e|ed)", r"over and over", r"waiting around", r"(?:lot of|lots of|just|besides|only) waiting",
         r"wait(?:ing)? (?:for )?\d+ ?(?:mins?|minutes|hours?)", r"not (?:a lot|much|anything) to do", r"nothing in (?:it|them)",
         r"(?:feels?|felt|is|was|looks?) (?:so |very |pretty |really )?(?:empty|barren|lifeless|soulless|souless)",
         r"(?:bad|poor|horrible|terrible|awful|lazy) (?:level|map) design", r"(?:bad|horrible|terrible|boring|ugly) (?:maps|tracks|levels)",
         r"(?:painfully|agonizingly|exhaustingly|excruciatingly|incredibly) slow", r"slow and boring",
         r"(?:promised|missing) features", r"features (?:\w+ ){0,2}(?:are missing|were missing|don'?t exist|do not exist|never exist)",
         r"not enough (?:content|to do|variety)", r"nothing to do", r"(?:only|just) (?:a few|one|two) (?:levels?|maps?|missions?|jobs?)",
         r"(?:no|lack of|shallow|bad|poor|slow|grindy) progression",
         r"progression (?:is|feels|was) (?:\w+ )?(?:slow|bad|shallow|boring|grindy|lacking)", r"same thing", r"gets old", r"(?:short|done) (?:in|after) \d+ (?:hours?|minutes?|mins?)",
         r"too short", r"rinse(?:,| and| &)? repeat", r"monoton\w*", r"repet+[ie]tive|repett?ative|repetition",
         r"tedium", r"dumbed down|watered down", r"hardly anything|almost nothing|barely anything",
         r"step backwards?|downgrade",
         r"(?:beat|finished|completed|done with) (?:\w+ ){0,2}in (?:about |under |like |less than )?(?:\d+|an?) (?:mins?|minutes|hours?|hrs?)",
         r"\d+(?:-\d+)? ?(?:hrs?|hours?) (?:\w+ )?(?:to complete|to completion|to beat)",
         r"(?:no|zero|little|barely any|without any) (?:\w+ )?(?:gameplay|replay ?(?:value|ability)|replayability|goals?|objectives?|challenge|reason to)"),
    ),
    Category(
        "performance", "Poor performance / optimization",
        "Smooth performance on modest hardware", True, True,
        (r"fps", r"frame ?rate", r"stutter(?:s|ing)?", r"lag(?:gy|s)?", r"(?:no|not|poorly|badly|zero|lack of) optimi[sz]\w*", r"optimi[sz](?:ed|ation)",
         r"unoptimi[sz]ed", r"(?:poor|bad|terrible|awful|atrocious|horrible|abysmal) performance",
         r"performance (?:issues?|problems?|crisis|is (?:bad|terrible|awful))", r"frames? (?:are|were|is|was) (?:\w+ )?(?:poor|bad|low|terrible)", r"loading (?:times?|screens?)", r"runs (?:\w+ )?(?:horribl\w*|horrific\w*|awful\w*|bad\w*|poorly|terribl\w*|like)", r"choppy", r"not smooth",
         r"(?:slow|long) loading|takes? (?:\w+ ){0,2}to load|wait(?:ing)? for (?:\w+ )?to load"),
    ),
    Category(
        "abandoned", "Abandoned by developers / no updates",
        "Ship complete, then keep updating and talking to players", True, False,
        (ABANDONED, r"no (?:more )?(?:\w+ ){0,2}updates?", r"not (?:being |having been |been )?updat(?:ed|ing)",
         r"remov(?:e|ed|ing) (?:\w+ ){0,2}(?:multiplayer|co-?op|online)", r"(?:took|taken) (?:\w+ )?(?:multiplayer|co-?op|online) out",
         r"(?:multiplayer|co-?op|online) (?:\w+ )?(?:removed|discontinued)", r"(?:no|not) (?:\w+ )?(?:mul\w*player|co-?op) anymore", r"(?:multiplayer|co-?op) (?:\w+ ){0,4}gone",
         r"nothing like (?:the |what )?(?:\w+ )?(?:trailer|advertised|promised|shown)", r"bait (?:and|&|n) switch", r"not (?:an?|really an?|even an?) mmo",
         r"not what (?:was|they|it was|the game was) (?:\w+ )?(?:advertised|promised|shown)", r"advertised as",
         r"mislead\w* (?:\w+ )?(?:advertis\w*|store page|trailers?|description|marketing)",
         r"lack of (?:\w+ )?(?:developers?|devs?) (?:\w+ )?(?:support|communication|response)", r"lack of communication",
         r"(?:devs?|developers?) (?:don'?t|do not|doesn'?t|never) (?:\w+ )?(?:care|listen|respond)",
         r"(?:devs?|developers?) (?:\w+ ){0,2}(?:toxic|arrogant|banned)", r"(?:development|dev) (?:\w+ )?(?:ceased|halted|ended|stopped)",
         r"stopped development", r"without (?:ever )?finishing", r"(?:game|it) went offline",
         r"(?:sunset(?:ted|ting)?|shuttered|terminat(?:e|ed|ing)) (?:a |the |this |it\b|its )", r"(?:will|'ll|gonna|going to) be (?:\w+ )?(?:shut ?down|sunset\w*)", r"(?:devs?|developers?|studio|company) (?:\w+ ){0,2}(?:moved on|went bankrupt|shut down|closed)",
         r"servers? (?:\w+ ){0,2}(?:shut down|shutdown|offline|closed|turned off)", r"left (?:it )?to (?:rot|ruin|die)", r"delisted", r"removed from (?:the )?(?:steam|store)",
         r"(?:hasn'?t|haven'?t|has not|hadn'?t) (?:had |received |gotten |got |been )?(?:an? |any )?updat(?:e|es|ed)",
         r"(?:dev|devs|developers?|team) (?:\w+ )?(?:left|gave up|disappeared|stopped|bailed|quit|dropped)",
         r"(?:devs?|developers?|team) (?:are|is|went|have gone|has gone) (?:\w+ )?(?:silent|quiet)",
         r"dead game", r"(?:game|development) is dead", r"(?:dropped|abandoned) (?:the|this) game", r"stopped updating",
         r"never (?:finished|updated)", r"(?:not|never going to be|didn'?t|bother(?:ed)? to) finish(?:ed)?", r"finished half",
         r"half[- ](?:baked|finished)", r"incomplete", r"(?:ended|ending|stopped|dropped) (?:\w+ )?support",
         r"cancel(?:l?ed)? (?:the |this )?(?:game|development|project)", r"still in early access",
         r"(?:took|take|taking) (?:the |our |your |their |initial )*(?:money|profits?|cash) and (?:ran|run)", r"snatch and (?:run|grab)",
         r"early access (?:forever|scam)", r"(?:cash|money) ?grab", r"unfinished"),
    ),
    Category(
        "realism", "Not a real simulation / unrealistic",
        "Authentic simulation depth in the core activity", True, False,
        (r"unrealistic\w*", r"not realistic", r"not (?:a|an|really a) (?:\w+ )?sim(?:ulator|ulation)?", r"nowhere near a sim\w*",
         r"arcade-?y", r"(?:too|more|feels?|very|pure(?:ly)?) arcade", r"not accurate", r"inaccurate",
         r"lacks? (?:of )?realism", r"(?:a |an )?(?:real|actual|proper|true|realistic) (?:\w+ )?sim(?:ulator|ulation)?s?", r"lack of realism", r"no (?:physics |real )?simulation",
         r"realism (?:is|isn'?t|was|wasn'?t) (?:\w+ )?(?:there|lacking|missing|bad|poor|non-?existent)"),
    ),
    # Not in the label sets (LABELING.md rule 4 left price out), so evaluate.py doesn't score them; each
    # pattern was kept only if 80%+ of its hits in all fixture sets were real complaints of that kind (Nov 2026).
    Category(
        "price", "Not worth the price / pay-to-win",
        "Fair price, no pay-to-win", False, True,  # not fixable: price is a business choice (see the fixability term)
        (r"over-?priced", r"(?:not|isn'?t|wasn'?t|ain'?t) worth (?:the |its |it'?s |the full |full )?(?:price|money|\$ ?\d+|cost|asking price|price tag)",
         r"wait (?:for|until|till) (?:a |it'?s |it to be |its )?(?:\w+ )?(?:sale|discount|\$ ?\d+)",
         r"(?:get|grab|buy|pick)(?: it| this)?(?: up)? (?:on|during|in|at) (?:a |an )?(?:\w+ ){0,2}(?:sale|discount)",
         r"worth (?:it )?(?:on|at|during) (?:a |an )?(?:\w+ ){0,2}(?:sale|discount)",
         r"pay[- ]?(?:2|to)[- ]?win", r"p2w", r"micro-?transactions?", r"mtx", r"predatory",
         r"pay ?wall(?:ed|s)?", r"locked (?:\w+ )?behind (?:a |the |an )?(?:\w+ )?(?:dlc|paywall|premium|purchase|expansion)",
         r"(?:real|irl|real[- ]life|real[- ]world) (?:\$|money|cash|currency)", r"pay (?:real money|more|for every|to (?:play|progress|unlock))",
         r"subscription", r"battle ?pass", r"(?:paid|cosmetic|overpriced|expensive) (?:\w+ )?dlcs?", r"monetiz\w+|monetis\w+",
         r"premium (?:currency|vehicles?|tanks?|mods?|planes?)", r"gacha", r"money[- ](?:hungry|grubb\w*)"),
    ),
    Category(
        "cheaters", "Cheaters / hackers",
        "Fair, protected multiplayer", True, True,
        (r"cheaters?", r"hackers?", r"aim ?bots?", r"wall ?hack(?:s|ing|ers?)?"),
    ),
    Category(
        "scope_unrealistic", "Players expect AAA-scale scope",
        "Out of indie scope: don't chase it, position the game honestly", False, False,
        (r"gta", r"grand theft auto", r"red dead", r"cyberpunk", r"skyrim", r"star citizen",
         r"aaa", r"triple[- ]a", r"(?:should|could) be (?:like|as big as)"),
    ),
)

NEGATION = r"\b(?:no|not|never|without|zero|(?:hardly|barely|scarcely)\W+(?:any|ever)|isn'?t|wasn'?t|aren'?t|didn'?t|haven'?t|hasn'?t)\b(?:\W+\w+){0,2}\W+$"
# A wider gap only before "a single / any / even one": "never had a single bug", "haven't come across any bugs" (#11).
# A plain 3-word gap would drop 87 matches across the fixtures and cached reviews, mostly complaints ("never seen
# so many bugs", "not to mention the crashes"); this drops 3, all true negations.
NEGATION_ANY = r"\b(?:no|not|never|without|zero|(?:hardly|barely|scarcely)\W+(?:any|ever)|isn'?t|wasn'?t|aren'?t|didn'?t|haven'?t|hasn'?t)\b(?:\W+\w+){0,2}\W+(?:a\W+single|any|even\W+(?:one|a\W+single))(?:\W+\w+)?\W+$"

# A negation of a fix doesn't negate the complaint: "devs never fixed bugs", "still haven't patched the crashes",
# "no fixes to bugs" (#10). A NEGATION match containing one of these words is ignored. Across the fixtures and
# 7,769 cached negative reviews it brings back 11 matches: 9 clear complaints, 2 borderline.
NEGATED_FIX = r"\b(?:fix(?:e[sd])?|fixing|patch(?:e[sd]|ing)?|address(?:e[sd]|ing)?|resolve[sd]?|resolving|solve[sd]?|squashed|ironed)\b"

# "they fixed a lot of the bugs": a fix reported as done is not a complaint (#9). Matched against the text just
# before a negatable category's match: a doer, "fixed" (not "fixing": "instead of fixing bugs"), then up to 4
# words that don't deny it ("they fixed none of the bugs"). FIX_UNLESS before the doer keeps conditions and
# denials as complaints: "if they fixed the bugs", "by the time devs fixed the bugs, you are fed up", "never",
# "the devs should have fixed". Across the fixtures and 7,769 cached negative reviews (Nov 2026) it drops 2
# matches, both right; no labeled review changes.
FIX_DONE = (r"\b(?:they|devs?|developers?|team|studio|update|updates|patch|patches|hotfix(?:es)?|version)(?:'ve)?\s+"
            r"(?:(?:have|has|finally|actually|already|seem(?:s|ed)? to(?: have)?)\s+){0,2}(?:fixed|squashed|ironed out)\b"
            r"(?:\W+(?!nothing\b|none\b|no\b|zero\b|any\b)\w+){0,4}\W+$")
FIX_UNLESS = r"\b(?:if|when|until|unless|once|before|by the time|hope|hopefully|wish|never|not|no)\b(?:\W+\w+){0,2}\W+$"

# Players praising the idea while panning the game: the "great idea, bad execution" signal.
IDEA_PRAISE = (
    r"(?:great|good|nice|cool|fun|interesting|amazing|awesome) (?:idea|concept|premise)",
    r"potential(?! (?:buyers?|customers?|players?))", r"(?:so much|a lot of|lots of|has|had|shows?) promise",
    r"want(?:ed)? to (?:like|love|enjoy)", r"want(?:ed)? to recommend", r"(?:love|like)d? the (?:\w+ ){0,2}(?:idea|concept)",
    r"(?:idea|concept|premise) (?:is|was) (?:\w+ )?(?:great|good|cool|nice|interesting|amazing|awesome|fun|there)",
    r"could (?:have|'?ve) (?:been|turned into|become) (?:something |a |an )?(?:really |very )?(?:great|good|nice|cool|fun|amazing|awesome)",
    r"could be (?:a |an )?(?:really |very )?(?:great|good|nice|amazing|fun)", r"what it(?:'s| is) trying to do",
    r"(?:great|good|solid) foundation", r"going for it", r"all the ingredients", r"good game (?:waiting|in there|somewhere)",
    # Praise of the game as a whole counts too (LABELING.md): "the game is fun, but...", "I loved this game"
    r"(?:game|it|gameplay) (?:is|was|'s|can be|seems?|looks?) (?:really |very |pretty |super |actually |so |quite |a lot of "
    r"|lots of |so much |genuinely |honestly )?(?:fun|great|good|solid|amazing|awesome|addictive|enjoyable|neat)",
    r"(?:i|we) (?:really |truly |absolutely |actually |do |genuinely )?(?:love|loved|like|liked|enjoy|enjoyed|adore|adored) "
    r"(?:this|the|playing (?:this|the)) game",
    r"(?:was|used to be) (?:so much |a lot of |lots of |really |very )?fun", r"(?:had|having) (?:a |so much |lots of |a lot of |some )?(?:blast|fun)",
    r"(?<!not a )(?<!not )(?:great|fun|solid|amazing|awesome) (?:game|gameplay)",
)
