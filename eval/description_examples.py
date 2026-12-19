"""Learn when a shopper is describing another product, including descriptions of an existing list."""

from random import Random
from typing import NamedTuple

from backend.qwen_policy import prompt

from .policy_examples import catalog, samples
from .purpose_examples import dataset as purposes

# One independent pair of functional descriptions per category.
DESCRIPTIONS = {
    "accessory_gift_set": (
        "a matching assortment of wearable extras packed as one present",
        "送朋友的一盒小配件，想要搭配好几样",
    ),
    "backpacks": (
        "a compartment for school supplies with a strap for each arm so the weight rests behind me",
        "上学用来装文具和课本的，两个肩膀一起背",
    ),
    "bangle": (
        "an unbroken solid hoop worn just above the hand, with no links or clasp",
        "一整圈硬质的玉石腕饰，能从手上直接套进去",
    ),
    "bath_robe": (
        "a garment of towel material I can wrap and tie after a swim",
        "游完泳可以围在身上系好吸水的长袍",
    ),
    "belts": (
        "a strip with a metal fastener and several holes for adjusting the waist of loose trousers",
        "腰围大了，穿过裤袢再插到合适的孔里固定",
    ),
    "boxers": (
        "woven men's underpants cut like roomy shorts with relaxed leg openings",
        "男生穿在里面的四角底裤，裤脚要宽松透气",
    ),
    "bra": (
        "a supportive undergarment with two shaped cups and hooks at the back",
        "女性贴身穿在胸前，有两个罩杯和后排扣",
    ),
    "bracelet": (
        "a wrist ornament made from small links that drapes and bends easily",
        "腕上松垂的饰品，一环接一环还能加小串饰",
    ),
    "briefs": (
        "men's underwear cut high on the thighs and without legs",
        "男式内裤，裤腿那块是高开叉的三角形",
    ),
    "camisoles": (
        "a light sleeveless layer supported by two very narrow shoulder straps",
        "女式贴身内搭，肩部就两条很细的带子",
    ),
    "capris": ("fitted pants with hems halfway between knee and ankle", "贴身裤装，裤边在膝盖和脚踝正中间"),
    "caps": (
        "a sporty head covering with a stiff brim sticking out over my eyes",
        "戴在头上的运动款，硬帽檐朝前伸出来",
    ),
    "casual_shoes": (
        "low lace-up footwear to walk to the shops and wear on weekends",
        "平常逛街走路能穿的系带便鞋，搭牛仔装",
    ),
    "churidar": (
        "long tight Indian bottoms with rows of folds around the ankle",
        "南亚服饰中裤管特别细，到脚踝有好多小褶的那种",
    ),
    "clutches": (
        "an evening purse small enough to hold in one hand, without straps",
        "出席宴会的小扁包，没有带子，手里一握就行",
    ),
    "cufflinks": (
        "two decorative studs that join the holes on French cuffs",
        "长袖袖口两边有扣眼，找一对可以把它们扣起来的饰件",
    ),
    "dresses": (
        "a single garment combining a fitted bodice and a flowing skirt",
        "上身和裙摆连成一件，可以单独穿出门",
    ),
    "duffel_bag": (
        "a barrel-shaped weekender with a top zip and room for bulky sports gear",
        "周末出门带衣物用的长圆筒行李袋，两头有提手",
    ),
    "dupatta": (
        "the long light cloth draped over a South Asian salwar outfit",
        "穿南亚传统女装时搭在头上或胸前的长薄纱",
    ),
    "earrings": (
        "a small ornament to wear through the piercing on each lobe",
        "一对穿过耳洞的小装饰，两边各戴一只",
    ),
    "flats": (
        "closed slip-on footwear with almost no heel, like ballet slippers",
        "女式包头单鞋，像芭蕾舞鞋一样没有坡度",
    ),
    "flip_flops": (
        "open beach footwear held on by a strap threaded between my big toe and the next",
        "下海边穿的夹趾便鞋，大拇指和二趾间有条带",
    ),
    "formal_shoes": (
        "polished leather footwear to complete a business suit for the office",
        "正经开会配西服穿的光面皮鞋",
    ),
    "gloves": (
        "a pair of winter hand coverings with five separate finger sections",
        "天冷的时候套住双手的保暖用品，每根指头都分开",
    ),
    "handbags": (
        "a purse for everyday essentials with short handles I can carry in the crook of my elbow",
        "通勤装随身东西的女包，有短把手能挎在小臂上",
    ),
    "heels": (
        "dressy footwear with the back raised on a slim stiletto",
        "宴会上穿的女鞋，后脚掌垫高，靠一根细跟支撑",
    ),
    "innerwear_vests": (
        "a sleeveless cotton undershirt to absorb sweat beneath a collared shirt",
        "男士打底穿的无袖棉汗衫，肩带宽一点",
    ),
    "jackets": (
        "a short outer layer with a zipper to keep the wind off",
        "挡风用的短外套，有拉链，两侧有兜",
    ),
    "jeans": ("rugged blue denim pants with rivets and five pockets", "厚实的蓝色丹宁布裤装，口袋处有铆钉"),
    "jeggings": (
        "stretchy pull-on bottoms printed to resemble denim with no real fly",
        "外观看上去是丹宁布，其实是有弹性一套就穿上的紧身裤",
    ),
    "jewellery_set": (
        "a coordinated matching necklace and earrings in a single purchase",
        "成套购买的颈饰和耳饰，造型和宝石要相配",
    ),
    "kurta_sets": (
        "a traditional long Indian top with matching bottoms supplied as an outfit",
        "印度传统及膝袍衫和配好的下装，两件成套",
    ),
    "kurtas": (
        "one straight South Asian top with side slits reaching the knees",
        "印度传统直筒袍衫，左右开衩到膝盖附近，单件上装",
    ),
    "kurtis": (
        "a women's Indian-style blouse reaching only to the hip",
        "南亚女士短款民族风小衫，衣角到臀部就好",
    ),
    "laptop_bag": (
        "a padded carrier made to protect my notebook computer on the commute",
        "出门带笔记本用的加厚保护提袋，里面分层装充电器",
    ),
    "leggings": (
        "stretchy opaque bottoms worn under a long top that fit skin tight",
        "富有弹性贴腿的薄裤子，穿在长外套里面",
    ),
    "lounge_pants": (
        "soft full-length bottoms for relaxing on the couch at home",
        "在家窝沙发穿的宽松下装，一直长到脚腕",
    ),
    "lounge_shorts": (
        "loose soft bottoms to relax in indoors ending well above the knees",
        "在屋里休息时穿的松软下装，裤脚到大腿",
    ),
    "messenger_bag": (
        "a satchel with one long strap crossing my chest to the opposite hip",
        "一根长带子从肩头斜过胸前，包身垂在另一侧腰边",
    ),
    "mobile_pouch": (
        "a tiny sleeve that holds only my smartphone while I walk",
        "出门只够装一部智能机的随身小保护袋",
    ),
    "mufflers": (
        "a thick knitted strip to keep the winter wind off my neck",
        "冬天绕在脖子上防风的厚针织长条",
    ),
    "necklace_and_chains": (
        "a continuous strand of links or pearls to fasten around my neck",
        "围一圈扣在颈后的珠串，整条戴在脖子上",
    ),
    "night_suits": (
        "a matching top and bottoms to wear to bed together",
        "睡觉时穿的一身，包括配套的上装和裤子",
    ),
    "nightdress": ("a loose one-piece gown I can wear to bed", "晚上睡觉穿的宽松长袍，下面是裙摆"),
    "patiala": (
        "very full Punjabi bottoms with deep pleats gathered low around the legs",
        "旁遮普传统服装里的下装，布很多，垂下来有好几层大褶",
    ),
    "pendant": (
        "a single charm with a bail to hang on the chain I already own",
        "单买一个上面有小孔的挂件，穿到自己已有的链子上",
    ),
    "ring": (
        "a narrow circular band made to fit around a finger",
        "套在一根手指上的金属小圈，按指围选尺寸",
    ),
    "salwar": (
        "billowy South Asian pants with a drawstring and narrow ankle cuffs",
        "南亚宽松传统裤装，腰上系绳子，下方束脚",
    ),
    "sandals": (
        "open summer footwear with straps around the toes and heel",
        "夏天穿的露趾鞋，脚背后跟都有带子",
    ),
    "sarees": (
        "one long Indian fabric to pleat at the waist and drape across one shoulder",
        "印度传统的一整块大布料，绕腰打褶再披到一侧肩上",
    ),
    "scarves": ("a thin decorative fabric to knot around the neck", "脖子上打结的薄方巾，春天用来搭衣服"),
    "shirts": (
        "a long-sleeved collared top with a row of buttons down the front",
        "有翻领的长袖衣服，前面一整排扣子",
    ),
    "shoe_accessories": (
        "replacement laces and inserts to improve the fit of my footwear",
        "想配点鞋带、鞋垫之类的东西",
    ),
    "shorts": (
        "summer bottoms for going outside with hems above the kneecap",
        "夏天出门穿的裤装，裤管只到大腿露出膝盖",
    ),
    "skirts": (
        "a separate garment hanging down from the waist with no divided legs",
        "从腰部往下散开的裙摆，可以单独搭配上衣",
    ),
    "socks": ("cotton foot coverings to put on inside my sneakers", "套在脚上再穿进鞋里的棉织物"),
    "sports_sandals": (
        "rugged open footwear with adjustable straps and a hiking sole for streams",
        "户外溯溪用的露趾鞋，防滑厚底，绑带能调紧",
    ),
    "sports_shoes": (
        "cushioned trainers for jogging on pavement and workouts in the gym",
        "健身慢跑专用的缓震跑鞋",
    ),
    "stockings": (
        "thin transparent hosiery that stretches up the thighs",
        "薄得透肤的尼龙丝织物，从脚一直穿到大腿",
    ),
    "stoles": (
        "a long broad wrap to rest over both shoulders at an evening event",
        "宴会时盖住两边肩膀的宽长薄搭巾",
    ),
    "sunglasses": (
        "dark lenses in a frame to shield my eyes in bright sunshine",
        "白天出门戴的深色镜片，防阳光刺眼",
    ),
    "suspenders": (
        "elastic straps over the shoulders that clip to the trouser waist",
        "从肩膀绕过来夹住裤腰的两根松紧带",
    ),
    "sweaters": (
        "a warm woollen pullover with a knitted pattern and ribbed cuffs",
        "羊毛针织的保暖套头衫，罗纹袖口",
    ),
    "sweatshirts": (
        "a long-sleeve cotton fleece pullover for warming up at practice",
        "训练前热身穿的长袖棉质套头衫，里面带绒",
    ),
    "ties": (
        "a long formal strip of fabric knotted under a shirt collar",
        "西服里面从领口打结垂在胸前的长条饰物",
    ),
    "tops": (
        "a stylish women's blouse to wear above the waist with a skirt",
        "女士搭配裙装穿的时尚小衫，长度到腰",
    ),
    "track_pants": (
        "long athletic bottoms with a drawstring for running warmups",
        "慢跑热身的下装，长到脚面，腰部有抽绳",
    ),
    "tracksuits": (
        "a matching zip-up warm-up top and training pants sold as a set",
        "运动热身穿的成套长袖拉链上装和配套运动下装",
    ),
    "trousers": (
        "tailored full-length pants with pressed creases for the office",
        "上班穿的西式下装，裤线笔直，从腰到脚踝",
    ),
    "trunk": (
        "men's snug square-cut underpants with short fitted legs",
        "男生穿的方角内裤，有一小截紧紧包腿的裤管",
    ),
    "tshirts": (
        "a simple cotton crewneck with short sleeves for warm weather",
        "夏天穿的普通圆领短袖棉衫，没有扣子",
    ),
    "tunics": (
        "an everyday loose top that extends past the hips to wear over leggings",
        "过臀的宽松日常款上装，下面常搭紧身裤",
    ),
    "wallets": (
        "something that folds up to keep my banknotes and cards in a pocket",
        "能把纸币和银行卡分格收好再对折塞进口袋",
    ),
    "watches": (
        "a timepiece with a dial and a band that goes around my wrist",
        "有表盘和腕带，戴在手上就能知道现在几点",
    ),
}
MODES = ("start", "list", "pair", "focus")
NEW = (
    ("{}", "{}"),
    ("Could you suggest {} for my next trip?", "下次出门想买{}。"),
    ("I'd also like to look for {}.", "我还要找{}。"),
    ("We need {}. What do you have?", "需要{}，帮我找找。"),
)
CONTINUE = (
    ("Which of these matches my idea of {}?", "刚才那批里，哪个符合{}？"),
    ("Is the first choice suitable if I need {}?", "我需要{}，刚挑的第一件适合吗？"),
    ("Keep the same list. I still want {}.", "别换列表，我还是要{}。"),
    ("Compare these for me. I'm looking for {}.", "帮我对比眼前这几款，我想要{}。"),
)
# Requests with no new item, including open-ended questions with a use but no new target.
QUALIFIERS = (
    ("to wear in the rain", "下雨天穿"),
    ("for somebody who travels", "给经常出差的人用"),
    ("as a birthday present", "送人当生日礼物"),
    ("during a camping trip", "露营用"),
    ("for the commute", "通勤用"),
    ("for a teenager", "给学生用"),
    ("for all day comfort", "从早到晚都舒服"),
    ("for next spring", "明年春天用"),
    ("for my partner", "给对象挑"),
    ("for a special occasion", "正式场合用"),
)
FOLLOWUP = (
    ("Anything else from this range {}?", "刚才那些还有别的款式可以{}吗？"),
    ("I need it {}. Please recommend one from this list.", "想{}，从刚才这些里面推荐一个。"),
    ("I meant {}.", "我说的是{}。"),
    ("It has to work {}. No change to the price.", "要能{}。价格条件不动。"),
    ("I want a cheaper version {}.", "想{}，来个便宜点的。"),
    ("Do you have anything similar {}?", "需要{}，有没有相似的？"),
    ("I'm shopping {}. Stick to these.", "我打算{}，就这些里面挑。"),
    ("Could you show another page {}?", "用来{}，给我下一页。"),
)


class Input(NamedTuple):
    state: str
    message: str


def contrasts():
    """Generate matched descriptions in multiple browsing modes, with no state-only class shortcut."""
    rng = Random(2317)
    if set(DESCRIPTIONS) != {k for k, *_ in catalog()}:
        raise ValueError("The descriptions must cover the catalog")
    for r in purposes()[0]:
        yield Input(rng.choice(MODES), r.message), r.article
    for key, pair in DESCRIPTIONS.items():
        for frames, label in ((NEW, key), (CONTINUE, "")):
            for frame in frames:
                for template, phrase in zip(frame, pair, strict=True):
                    mode = rng.choice(MODES if label else MODES[1:])
                    yield Input(mode, template.format(phrase)), label
    for frame in FOLLOWUP:
        for pair in QUALIFIERS:
            for template, phrase in zip(frame, pair, strict=True):
                yield Input(rng.choice(MODES[1:]), template.format(phrase)), ""
    for r in samples():
        if r.route != "new" and r.state in MODES:
            yield Input(r.state, r.message), ""


# Neither a price nor the presence of a stock condition determines
# whether this is a new product. Pair each request with a continuation
# containing the same use, price, availability and browsing context.
BOUNDS = (
    ("under ${n}", "低于{n}美元"),
    ("${n} or less", "{n}美元以内"),
    ("with a budget of ${n}", "预算{n}美元"),
    ("up to ${n}", "上限{n}美元"),
    ("below ${n}", "不到{n}美元"),
    ("no more than ${n}", "最多{n}美元"),
    ("at least ${n}", "不低于{n}美元"),
    ("priced above ${n}", "高于{n}美元"),
)
PRODUCT_OR_EDIT = (
    (
        ("Any suggestions for {item} {limit}?", "想要{item}，{limit}也有吗？"),
        ("Are any of these a fit for {item} {limit}?", "就这些有符合{item}、{limit}的吗？"),
    ),
    (
        ("I want {item}. Please find something {limit}.", "我想买{item}。给我推荐{limit}的。"),
        ("I want {item}. Which of those is {limit}?", "我想买{item}。你刚才给我的哪一件{limit}？"),
    ),
    (
        ("I'm shopping {limit} for {item}.", "打算花{limit}买{item}。"),
        ("Keep these results {limit}. I need {item}.", "只在刚才那些里面挑{limit}的，我需要{item}。"),
    ),
    (
        ("Do you have {item}? Looking for something {limit}.", "有没有{item}，要{limit}的。"),
        (
            "Do these work as {item}? Stick with these, {limit}.",
            "这些适合拿来{item}吗？只看这里面{limit}的。",
        ),
    ),
    (
        ("{item}. {limit}.", "{item}。{limit}。"),
        ("Out of your suggestions I still need {item}. {limit}.", "在推荐的里面继续看{item}。{limit}。"),
    ),
    (
        ("Can you find {item} {limit} for me?", "要{limit}的，帮忙找下{item}。"),
        ("Could I see similar ones {limit}? I need {item}.", "{limit}的同款能再来点吗？得是{item}。"),
    ),
    (
        ("My next purchase is {item}. Keep it {limit}.", "我接下来想找{item}，{limit}。"),
        ("Use that same list for {item}, {limit}.", "还是那一批，挑{item}，{limit}。"),
    ),
)
FILTERS = (
    ("Just reduce the results to those {limit}.", "就把之前那些改到{limit}。"),
    ("I'm thinking {limit}, {use}.", "是{use}的，{limit}就好。"),
    ("Could I see some more {limit} {use}?", "再找找{limit}的吧，{use}就好。"),
    ("{limit}. Nothing else needs to change.", "{limit}，别的要求先不动。"),
    ("Keep them {limit} for me this time.", "这次只要收窄到{limit}的那些。"),
)


def priced_contrasts():
    from .purpose_examples import DESCRIPTIONS as earlier

    rng = Random(429037)
    for key, pair in DESCRIPTIONS.items():
        for language in range(2):
            phrases = (*earlier[key][language::2], pair[language])
            for phrase in phrases:
                for frames in rng.sample(PRODUCT_OR_EDIT, 5):
                    state = rng.choice(MODES[1:])
                    limit = rng.choice(BOUNDS)[language].format(n=rng.randint(45, 198))
                    extra = (" Only in stock.", "只要有货的。")[language] if rng.random() < 0.25 else ""
                    for frame, label in zip(frames, (key, ""), strict=True):
                        text = frame[language].format(item=phrase, limit=limit) + extra
                        yield Input(state, text), label
    for frame in FILTERS:
        for use in QUALIFIERS:
            for state in MODES[1:]:
                for language in range(2):
                    limit = rng.choice(BOUNDS)[language].format(n=rng.randint(45, 198))
                    yield Input(state, frame[language].format(use=use[language], limit=limit)), ""


# Extra situations for nearby categories. The model must cope with
# descriptions that mention a related item or describe individual parts.
SITUATIONS = {
    "accessory_gift_set": (
        "several small coordinated things to finish off a man's outfit, packaged in a box I can give him",
        "装在礼品盒里的男士配件组合，几样穿戴的小东西风格一致",
    ),
    "backpacks": (
        "a hands-free way to carry my gear against my back on a day hike",
        "徒步背在身后的装备包，重量左右肩均分",
    ),
    "bangle": (
        "one rigid ring of polished metal big enough to slip around my wrist",
        "从手掌最宽处套进去的硬圆环，戴到手腕就不会掉",
    ),
    "bath_robe": (
        "an absorbent wrap with sleeves and a tie belt for stepping out of the shower",
        "淋浴出来披着的毛巾料长衣，有袖子能系起来",
    ),
    "belts": (
        "a leather band I can thread through the loops at my waist to hold my clothes up",
        "穿一圈裤耳勒在腰间的长皮条，前面有搭扣",
    ),
    "boxers": (
        "an airy pair of men's short underpants with wide legs that don't cling",
        "男生外裤里面穿的短款四角，面料宽松裤管够宽",
    ),
    "bra": (
        "something with shaped cups and adjustable straps to support my bust",
        "塑形托胸的贴身衣物，有肩带搭扣，按罩杯选",
    ),
    "bracelet": (
        "a flexible beaded strand with a clasp that closes around my wrist",
        "带小扣的一串珠子，柔软灵活，戴在手腕上",
    ),
    "briefs": (
        "men's close-fitting underpants cut to a V at the front with no fabric down the thighs",
        "男士贴身穿的三角款，下摆窄，腿根以上就结束",
    ),
    "camisoles": (
        "a strappy little underlayer with no sleeves and an open neckline",
        "女生打底用的薄小上衣，肩上只有细吊带",
    ),
    "capris": (
        "light trousers that extend a hand span below my knees but leave the ankles exposed",
        "盖过膝头一截的下装，离脚踝还差一大段",
    ),
    "caps": (
        "something with a curved visor to wear on my head at baseball practice",
        "打棒球时戴的，前面有片弯弧形的鸭舌用来挡太阳",
    ),
    "casual_shoes": (
        "a comfortable pair of low tops to lace up and wear with everyday clothes around town",
        "在城里散步出门穿的低帮便鞋，平时搭配简单",
    ),
    "churidar": (
        "fitted Indian bottoms intentionally extra long to bunch into folds above the heel",
        "印度风格的窄脚下装，特意做长了在脚腕上堆叠出小圈",
    ),
    "clutches": (
        "a little evening envelope that can hold my keys and lipstick in the palm of one hand",
        "晚会带着的一只信封形小包，放个口红钥匙，用手握着",
    ),
    "cufflinks": (
        "matching fasteners for the doubled-over ends of my best dress sleeves",
        "正式场合把翻折衬衣袖口扣起来的两个金属钉饰",
    ),
    "dresses": (
        "a one-piece outfit that has a fitted waist and a flared skirt below it",
        "上身和下摆一体的女装，收腰，下半截是散开的裙摆",
    ),
    "duffel_bag": (
        "a soft kit carrier for the changing room with a long zip, rounded ends and two grab handles",
        "去健身房用的圆筒状软行李，拉链贯穿顶部，两只提把",
    ),
    "dupatta": (
        "a pretty drape to complete my traditional Punjabi suit, worn loosely across the chest",
        "搭旁遮普传统裤装的飘逸长巾，松松绕过胸前和肩头",
    ),
    "earrings": (
        "a pair of dangling ornaments that attach through the lobes",
        "给左右耳垂各穿一只的小坠饰",
    ),
    "flats": (
        "ballet-style slip-ons with a rounded toe and no raised heel at all",
        "脚掌前后一样高的圆头女式便鞋，像跳芭蕾穿的",
    ),
    "flip_flops": (
        "beach footwear with a Y-shaped strap between my toes and nothing at the heel",
        "去沙滩穿的，脚底一片底子，脚趾间有个人字形的带",
    ),
    "formal_shoes": (
        "polished lace-ups in dark leather suitable for a suit and a board meeting",
        "配西装出席会议穿的系带皮鞋，要端正有光泽",
    ),
    "gloves": (
        "something to protect my palms while keeping each finger covered separately",
        "双手套进去能防磨的，拇指和其他四指都独立包住",
    ),
    "handbags": (
        "a day purse with short handles to hang from the bend of my arm",
        "女士日常装随身小物的提包，用手提着或者搭在胳膊弯",
    ),
    "heels": (
        "a fancy pair to wear on my feet to make me taller, with a narrow point supporting each heel",
        "为了显得高挑穿的，前掌低后脚高，脚跟底下细细一根",
    ),
    "innerwear_vests": (
        "a sleeveless men's layer that soaks up sweat under a button-down",
        "男士衬衣里面吸汗的棉质无袖贴身内搭",
    ),
    "jackets": (
        "zip-front outerwear that stops around the waist, with sleeves for cooler evenings",
        "天气转凉套在外面的短外套，前面能拉上拉链，衣长齐腰",
    ),
    "jeans": (
        "a sturdy pair of indigo denim trousers that looks better with wear",
        "结实的靛蓝色斜纹布长裤，穿旧会有自然洗水做旧的感觉",
    ),
    "jeggings": (
        "pull-on stretch pants with imitation pockets and denim styling",
        "有仿牛仔布花纹和假口袋的弹性紧贴裤装，腰部松紧",
    ),
    "jewellery_set": (
        "a necklace sold in one box with matching studs for pierced ears",
        "项上戴的和耳朵戴的要同一套设计，装在同一个首饰盒子里卖",
    ),
    "kurta_sets": (
        "a coordinated Indian ensemble of a knee-length slit top and traditional pants",
        "配有传统下装的印度式长上衣，整身配套出售",
    ),
    "kurtas": (
        "a knee-length straight Indian pullover with side openings to wear over trousers I own",
        "单独一件印度传统长衫，开衩及膝，有自己的裤子配",
    ),
    "kurtis": (
        "a modern short ethnic blouse for women ending at the upper hip in Indian style",
        "印度风的女士短上装，衣摆到胯部，平时也能穿",
    ),
    "laptop_bag": (
        "a padded case with handles big enough for my work computer and power brick",
        "随身带办公电脑和电源适配器的包，有防撞内胆和手提带",
    ),
    "leggings": (
        "stretch bottoms like opaque tights that end at my ankles, without feet",
        "贴身有弹性的打底长裤，不能透，露出脚掌",
    ),
    "lounge_pants": (
        "the sort of full-length soft trousers I'd wear around the house on a lazy Sunday",
        "周日不出门在家穿的长款舒适宽松下装",
    ),
    "lounge_shorts": (
        "an above-the-knee soft pair with an easy waist just for wearing around the house",
        "专门在家窝着穿的很短的宽松下装，松紧腰，膝盖露出来",
    ),
    "messenger_bag": (
        "a courier-style satchel, with a flap and a long strap for wearing diagonally across my torso",
        "有翻盖的大挎包，一条长带子能斜着跨过胸口",
    ),
    "mobile_pouch": (
        "a small protective carry case for a single phone with a flap or zip",
        "只装一部手机的小保护袋，拉链或翻盖都行",
    ),
    "mufflers": (
        "a warm knitted length of wool to wind round my throat in cold weather",
        "天冷时往脖子绕两圈抵挡寒风的厚实针织长巾",
    ),
    "necklace_and_chains": (
        "a continuous fine chain or a strand of pearls to fasten behind my neck",
        "后颈处合上的整条细金链或珍珠串，围着脖子一圈",
    ),
    "night_suits": (
        "a coordinated pair of soft sleepwear bottoms and a matching bedtime top",
        "晚上睡觉穿的上下两件一身，衣服和裤子配套",
    ),
    "nightdress": (
        "a single loose sleeping gown reaching past the knee",
        "宽宽松松过膝的一件式睡衣，裙子那种",
    ),
    "patiala": (
        "a traditional Punjabi lower garment with lots of gathered pleats and a deep loose seat",
        "旁遮普式大裆下装，腿上有丰富的斜向垂褶",
    ),
    "pendant": (
        "just the hanging charm, something I can slide onto a cord to wear at my throat",
        "只缺一颗能从上头小孔穿绳挂到胸前的饰件，绳子有了",
    ),
    "ring": (
        "a slim piece of jewellery that goes round the base of my finger",
        "戴在手指根部的一小圈饰品，能按手指粗细选",
    ),
    "salwar": (
        "traditional loose Indian bottoms held with a drawstring and gathered at the ankles",
        "传统印度女装的宽大裤子，腰部系带，裤脚在脚踝收口",
    ),
    "sandals": (
        "something airy with an open toe and a buckle strap at the back of the foot for summer",
        "夏天穿的露趾鞋，后跟有搭扣能固定脚",
    ),
    "sarees": (
        "a long unstitched garment from India that I can wrap and pleat myself",
        "印度女士传统服装，一大片布自己打褶裹身，布头搭在肩上",
    ),
    "scarves": (
        "a lightweight patterned square I can fold and tie at my throat for decoration",
        "薄薄的印花方巾，折起来系个结装饰脖子",
    ),
    "shirts": (
        "a smart top with buttoned cuffs and a button front I could wear a tie with",
        "能在领口打领带的长袖上衣，门襟和袖口都有扣子",
    ),
    "shoe_accessories": (
        "new laces and padded insoles for the footwear I already own",
        "给原来鞋子配的替换绳带和缓震鞋垫",
    ),
    "shorts": (
        "everyday bottoms that leave my knees and most of my thighs bare on a hot day",
        "热天在外面穿的短下装，裤脚在大腿上，膝盖完全露着",
    ),
    "skirts": (
        "a separate flared lower garment, worn from my waist down with both legs inside it",
        "另外配上衣的独立下装，从腰到下摆是一整圈没有分裤管",
    ),
    "socks": ("a pair of soft knitted foot covers for inside my boots", "靴子里面穿的一对短筒针织脚套"),
    "sports_sandals": (
        "open trail footwear with a grippy tread and straps I can cinch down on river walks",
        "涉水徒步时脚趾能露出来的，鞋底抓地，织带牢牢绑住脚",
    ),
    "sports_shoes": (
        "an athletic pair with impact protection for road running and gym training",
        "跑步锻炼时上脚的，有弹力缓冲的厚底训练鞋",
    ),
    "stockings": (
        "silky thin legwear that goes all the way from my toes up to my thighs",
        "脚趾到大腿都能包住的透明轻薄丝袜",
    ),
    "stoles": (
        "a broad wrap big enough to drape across both arms and shoulders over a party gown",
        "礼服外面搭在双肩的一大片宽长织物，两边能垂到手肘",
    ),
    "sunglasses": (
        "a pair of dark tinted lenses to protect my eyes outdoors in full sunlight",
        "户外强光下给眼睛遮阳的深色镜片，镜腿架在耳后",
    ),
    "suspenders": (
        "a pair of elastic shoulder braces clipped to my waistband to hold my pants up",
        "左右肩各搭一根弹力带，前后夹在裤腰上防止掉裤子",
    ),
    "sweaters": ("a thick wool knit that goes over my head for a cold day", "冬天保暖用的羊毛套头针织上装"),
    "sweatshirts": (
        "a relaxed long-sleeved fleece crew for after training",
        "训练之后套上保暖的圆领长袖运动上衣，里面有绒",
    ),
    "ties": (
        "a long tapered silk strip I can knot at the collar of my office shirt",
        "上班绕在衬衣领子下方、打好结垂在前面的长条丝质物件",
    ),
    "tops": (
        "a fashionable women's separate to wear with high-waist skirts, ending near my waist",
        "女式时装上身单品，衣长在腰附近，能配高腰下装",
    ),
    "track_pants": (
        "a full-length pair of athletic warm-up bottoms with an elastic waist",
        "跑步热身穿的运动下装，长款松紧腰",
    ),
    "tracksuits": (
        "a zipped athletic jacket and matching track bottoms sold together",
        "运动时的拉链外套和同款长裤，成套买齐",
    ),
    "trousers": (
        "a tailored pair of smart office pants with a pressed line down each leg",
        "有笔挺中线的西装长裤，办公室正式场合穿",
    ),
    "trunk": (
        "square-cut men's underwear with a very short snug leg on each side",
        "男士裆下带一点贴腿短裤管的紧身平角内衣",
    ),
    "tshirts": (
        "a lightweight short-sleeved cotton crew for summer, with no placket or buttons",
        "夏天单穿的薄款短袖圆领棉上衣，没有领扣或门襟",
    ),
    "tunics": (
        "a single roomy long top past my hips to layer over stretch bottoms",
        "盖过臀部的宽松长款上衣，日常穿在打底裤外面",
    ),
    "wallets": (
        "a compact folding holder for cash, payment cards and receipts",
        "放钞票、卡片、收据用的小皮夹，能折叠",
    ),
    "watches": (
        "something with a face and hands on my wrist so I can check the time",
        "戴在腕上带刻度和指针、能读出时间的东西",
    ),
}
ATTRIBUTES = (
    ("the thinner version", "轻薄一些的"),
    ("a warmer style", "稍微暖和点的"),
    ("something less flashy", "低调点的款式"),
    ("something that's lighter", "重量轻一点的"),
    ("something comfortable", "更舒适些的"),
    ("a longer style", "长一点的款"),
    ("a more practical option", "更实用的款"),
    ("a similar item with a better finish", "做工好点的同款"),
    ("a different pattern", "另一种图案"),
    ("the most durable one", "耐磨结实的"),
    ("a more breathable one", "透气点的"),
    ("the smaller version", "略小一号的"),
    ("another colour", "别的颜色"),
    ("a more formal style", "正式一些的"),
)
PURCHASE = (
    ("Any ideas? I'm after {item}.", "有合适的吗？要{item}。"),
    ("I have been shopping around for {item}.", "最近在挑{item}。"),
    ("The item I want is {item}.", "我要的东西是{item}。"),
    ("Do you sell {item}?", "你这里能买到{item}吗？"),
    ("Where can I find {item}?", "哪里有{item}？"),
    ("One thing I could really use is {item}.", "有一样急着买的东西，{item}。"),
)
BOTH = (
    (
        "I want both {item} and {other} within a combined budget of ${n}.",
        "两件一起不能超过{n}美元，给我配{item}，还要{other}。",
    ),
    (
        "Build a bundle with {item} and {other}. Keep the total under ${n}.",
        "给我做个组合，包含{item}和{other}。总价低于{n}美元。",
    ),
    (
        "I need two products, {item} plus {other}. How much in total?",
        "有两件想一起买，分别是{item}、{other}。合起来要多少钱？",
    ),
)
PREFERENCE = (
    ("I would prefer {attr} {use}.", "我倾向{attr}，主要{use}。"),
    ("Do you have {attr}? It's {use}.", "要{use}，还有{attr}吗？"),
    ("I'd go with {attr}. I need it {use}.", "想换个{attr}，方便{use}。"),
    ("Find {attr}, {use}.", "找找{attr}，适合{use}。"),
    ("What else is there {use}? I'd prefer {attr}.", "还有哪些{use}比较好？喜欢{attr}。"),
)


def situations():
    rng = Random(430142)
    names = list(SITUATIONS)
    if set(names) != set(DESCRIPTIONS):
        raise ValueError("Every product needs a situation")
    for key, pair in SITUATIONS.items():
        for lang, phrase in enumerate(pair):
            for templates in rng.sample(PURCHASE, 4):
                mode = rng.choice(MODES)
                text = templates[lang].format(item=phrase)
                limit = rng.choice(BOUNDS)[lang].format(n=rng.randint(38, 193))
                yield Input(mode, text), key
                yield Input(mode, text + (" ", "")[lang] + limit + (".", "。")[lang]), key
            for template in rng.sample(CONTINUE, 2):
                yield Input(rng.choice(MODES[1:]), template[lang].format(phrase)), ""
            for template in rng.sample(BOTH, 2):
                other = rng.choice([k for k in names if k != key])
                text = template[lang].format(
                    item=phrase, other=SITUATIONS[other][lang], n=rng.randint(100, 285)
                )
                yield Input(rng.choice(MODES), text), ""
    for attr in ATTRIBUTES:
        for use in QUALIFIERS:
            for template in rng.sample(PREFERENCE, 2):
                for lang in range(2):
                    text = template[lang].format(attr=attr[lang], use=use[lang])
                    yield Input(rng.choice(MODES[1:]), text), ""


def groups():
    """Preserve the batch ordering of each revision for cached and cold builds."""
    batches, labels = {}, {}
    for name, rows in (
        ("descriptions", contrasts()),
        ("priced-descriptions", priced_contrasts()),
        ("situations", situations()),
    ):
        batch = []
        for r, label in rows:
            key = prompt(r.state, r.message)
            if key not in labels:
                labels[key] = label
                batch.append(r)
            elif labels[key] != label:
                raise ValueError("Conflicting product descriptions")
        batches[name] = batch
    return batches, labels


def dataset():
    batches, labels = groups()
    return [row for batch in batches.values() for row in batch], labels
