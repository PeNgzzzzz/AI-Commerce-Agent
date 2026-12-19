"""Two descriptions of characteristic details per product, expressed in each language.

Pair a purchase request with a reference to an existing page.
Recognizing an object does not mean the shopper wants to switch to it.
"""

from random import Random

from backend.qwen_policy import prompt

from .description_examples import BOUNDS, MODES, Input
from .policy_examples import catalog

FEATURES = {
    "accessory_gift_set": (
        ("a boxed assortment of matching items for him", "送男生的礼盒，内有几件能搭着穿的小物件"),
        (
            "a coordinated present with leather and metal accessories",
            "含皮具和金属小配件的套装，包装适合送人",
        ),
    ),
    "backpacks": (
        (
            "a carrier that rests against my spine and leaves both hands free",
            "能把东西背到背后，空出两只手的收纳袋",
        ),
        ("a book bag with a pair of padded shoulder loops", "装书和笔记本，两条加厚背带的那种"),
    ),
    "bangle": (
        ("a rigid wrist ring wide enough for the hand to pass through", "够手掌穿过的圆形硬腕饰"),
        ("a solid circular band of silver for the wrist", "不带扣子，整根银料弯成一圈套在手上的饰物"),
    ),
    "bath_robe": (
        ("a plush wraparound layer for drying off at the spa", "泡温泉之后裹住身体、能吸水的衣物"),
        ("a heavy terry gown with a tie round the waist", "有腰带的长款毛巾布外衣"),
    ),
    "belts": (
        ("a leather strap with a buckle to keep the waistband up", "用皮革做的窄带子，腰部用金属扣固定"),
        ("an adjustable band to thread through denim loops", "能穿过裤腰一圈小耳朵并调节松紧的长条配件"),
    ),
    "boxers": (
        ("men's roomy woven shorts worn under clothes", "穿在外裤里面的男士宽松短裤"),
        ("loose men's underwear with legs and a front opening", "有裤管的男式内裤，前面开口，大腿部分宽大"),
    ),
    "bra": (
        ("a fitted bust support that fastens behind the back", "罩住胸部提供支撑，后背有好几排钩扣的内衣"),
        ("an underwear top with straps and separate padded cups", "上身贴着皮肤穿，两边有衬垫和可调节肩带"),
    ),
    "bracelet": (
        (
            "a fine chain fastened around the wrist with a little catch",
            "戴在腕上的一条细链子，要用小钩子扣上",
        ),
        ("flexible beaded jewellery dangling just above the hand", "用线把珠子串起来围住手腕的软饰品"),
    ),
    "briefs": (
        ("men's Y-front underwear in a triangular cut", "穿在里面的男式三角裤，两侧开得比较高"),
        (
            "high-cut undershorts that leave all of the thigh uncovered",
            "贴身内裤，腰以下只包住臀部，完全没有裤腿",
        ),
    ),
    "camisoles": (
        ("a strappy undershirt to layer beneath a sheer blouse", "薄透衬衣里穿的细带打底内衣"),
        ("a silky sleeveless top hanging from spaghetti straps", "两根面条一样细的带子托住的丝质无袖上装"),
    ),
    "capris": (
        ("a below-knee length pair of cropped summer pants", "夏天穿的短款长裤，下摆过膝盖"),
        ("trousers with a hem at mid calf", "露出小腿下半截的裤装"),
    ),
    "caps": (
        ("a baseball style head cover with a peak", "打棒球戴在头上，前面有块遮阳板的东西"),
        (
            "something I can wear on my head to shade my face at a ball game",
            "看比赛遮太阳用的头饰，后面可调松紧",
        ),
    ),
    "casual_shoes": (
        ("everyday footwear for walking to class in jeans", "上学路上走路穿，跟牛仔裤搭的日常鞋子"),
        ("informal lace-ups with a soft sole for weekend errands", "周末逛街穿的系带低帮鞋，鞋底舒服"),
    ),
    "churidar": (
        (
            "fitted Indian bottoms that wrinkle in folds around the ankles",
            "印度传统款贴身下装，脚踝上一圈圈堆叠的褶子",
        ),
        (
            "extra-long tapered pants that gather below the calf under a kurta",
            "印度长衣下面穿的窄腿长裤，裤管比腿还长会堆起来",
        ),
    ),
    "clutches": (
        ("a slim evening purse held in one hand at a party", "晚宴上拿在一只手里的扁平精致小袋"),
        (
            "a small rectangular case with no shoulder strap for lipstick and keys",
            "装口红钥匙的长方形小包，没有肩带",
        ),
    ),
    "cufflinks": (
        (
            "a pair of decorative fasteners to join a shirt sleeve at the wrist",
            "替代袖口纽扣的一对小装饰，用来把两层衬衣袖口固定住",
        ),
        ("small studs for a double French cuff", "穿过法式双叠袖口成对小孔的金属件"),
    ),
    "dresses": (
        (
            "a single garment combining a fitted bodice with a flared skirt",
            "收身上衣和下方裙摆直接缝在一起的女装",
        ),
        (
            "a one-piece outfit with a hem just below the knees for a date",
            "约会穿的一件式女装，裙边盖住膝盖",
        ),
    ),
    "duffel_bag": (
        (
            "a long soft holdall with two short handles for gym clothes",
            "带两只短提手，装健身换洗衣物的横向大旅行袋",
        ),
        (
            "a cylindrical weekender roomy enough to pack a change of clothes",
            "能放一身换洗衣服的圆筒形旅行包",
        ),
    ),
    "dupatta": (
        ("a long sheer veil worn with a salwar kameez", "配印度传统裤装和长衣的轻薄长纱巾"),
        (
            "the light drape that goes over both shoulders in a Punjabi outfit",
            "旁遮普传统女装里绕过脖子垂在两肩的那块长布",
        ),
    ),
    "earrings": (
        ("a pair of small studs for pierced lobes", "插在耳洞里的一对小饰品"),
        ("jewellery hanging down from both ears", "两边耳朵各挂一个会晃动的装饰"),
    ),
    "flats": (
        ("ballet style everyday slip-ons with no raised heel", "类似芭蕾舞鞋的日常单鞋，后跟不高"),
        ("low women's shoes with a closed toe and almost level soles", "女式包头单鞋，鞋底前后几乎一样高"),
    ),
    "flip_flops": (
        ("beach footwear with a Y-shaped thong between my toes", "去海边穿的拖鞋，脚趾之间有个叉形带"),
        (
            "backless rubber sandals with a strap between the big and second toe",
            "没有后帮的橡胶鞋，大脚趾和二脚趾之间夹着带子",
        ),
    ),
    "formal_shoes": (
        ("polished leather oxfords to wear with a dark suit", "穿正装时配的亮面皮质系带鞋"),
        ("dressy closed footwear for a corporate interview", "去公司面试搭配西服的包头皮鞋"),
    ),
    "gloves": (
        ("warm coverings with a separate pocket for each finger", "暖手用的，每个指头有独立的空间"),
        ("a pair of insulated hand covers for cycling outdoors", "户外骑车时护住手掌和手指的保暖用品"),
    ),
    "handbags": (
        (
            "a roomy women's purse I can carry by the handles on my forearm",
            "能挎在小臂上，有两根短提带的女用包",
        ),
        (
            "an everyday carryall for makeup, a phone and keys with short handles",
            "日常装化妆品、手机、钥匙，有提手的女包",
        ),
    ),
    "heels": (
        ("a pair of pumps to give me extra height on a night out", "晚宴上穿着能明显增高的女士单鞋"),
        (
            "women's evening shoes with the heel raised well above the toes",
            "女士礼服鞋，脚后跟比前脚掌高出一截",
        ),
    ),
    "innerwear_vests": (
        ("a cotton undershirt for men to soak up perspiration", "男士贴身穿在衬衣下吸汗的棉质内衣"),
        ("a plain sleeveless base layer for men with wide shoulders", "男式无袖内搭，肩带比较宽"),
    ),
    "jackets": (
        ("a short outer layer with a full length zip to keep out wind", "外出防风的短外套，前面有整条拉链"),
        (
            "a structured coat ending at the waist for cool evenings",
            "天气凉在外面加穿的有型短衣，到腰的位置",
        ),
    ),
    "jeans": (
        ("hardwearing blue denim with a fly and five pockets", "蓝色厚牛仔布下装，前开襟五个口袋"),
        ("indigo cotton pants with rivets along the pockets", "靛蓝色斜纹棉裤，口袋拐角有小铆钉"),
    ),
    "jeggings": (
        ("skin tight stretch bottoms made to look like denim", "看着像牛仔，穿着像贴身弹力裤"),
        ("a pull-on legging with fake jean pockets", "仿牛仔的紧身打底裤，有假口袋和松紧腰"),
    ),
    "jewellery_set": (
        ("a matching necklace and earrings to wear together", "项链和耳部首饰放在一起成套搭配"),
        ("coordinated ornaments for the neck and ears for a wedding", "婚宴上配套戴在颈部和耳朵的饰品"),
    ),
    "kurta_sets": (
        (
            "a traditional Indian long shirt with matching pants as a complete outfit",
            "印度长上衣和配色相同的下裤一起买",
        ),
        ("a South Asian tunic and bottoms sold together", "一整套南亚风格的衣服，有长衫也有下装"),
    ),
    "kurtas": (
        (
            "a long loose South Asian shirt for men with slits at the sides",
            "男式南亚长上衣，宽松，左右两边开衩",
        ),
        (
            "a man's traditional Indian pullover shirt with a knee length hem",
            "男款传统印度套头上装，下摆长及膝盖",
        ),
    ),
    "kurtis": (
        ("a shorter Indian tunic for women to pair with jeans", "印度女性日常穿的短款传统长衫，配牛仔裤"),
        (
            "a woman's ethnic top with a patterned yoke worn over leggings",
            "配打底裤穿的印式女上装，前襟有民族花纹",
        ),
    ),
    "laptop_bag": (
        (
            "a padded case sized to protect a notebook computer on the train",
            "坐车通勤装笔记本电脑，有防震隔层的包",
        ),
        (
            "something with a separate cushioned sleeve for my work computer and charger",
            "装办公电脑和电源线，里面要有一层厚海绵缓冲",
        ),
    ),
    "leggings": (
        (
            "stretchy opaque bottoms that fit close from waist to ankle",
            "有弹性不透肉的紧身下装，从腰贴到脚踝",
        ),
        (
            "pull-on cotton tights without feet to wear under a long top",
            "长上衣下面穿的棉质打底裤，脚掌露在外面",
        ),
    ),
    "lounge_pants": (
        (
            "loose cotton bottoms long enough to cover my ankles for relaxing indoors",
            "在屋里休息穿的宽松棉长裤，盖到脚脖子",
        ),
        (
            "soft full-length drawstring trousers for a lazy Sunday at home",
            "周日宅家穿的柔软长裤，腰间用绳子收紧",
        ),
    ),
    "lounge_shorts": (
        ("soft short bottoms to relax in around the house", "在家放松穿的短裤，面料柔软"),
        ("roomy cotton shorts for wearing indoors before bed", "睡前在房间里穿的宽松纯棉短下装"),
    ),
    "messenger_bag": (
        (
            "a rectangular carrier with a big flap and one strap across the chest",
            "长方形大翻盖，有一根带子从胸前斜过的包",
        ),
        ("a courier style satchel to carry documents crossbody", "像邮差那样把文件放进去斜着背在身侧"),
    ),
    "mobile_pouch": (
        ("a narrow sleeve just big enough to slip my smartphone into", "小布套，尺寸刚好放一部智能手机"),
        ("a protective pocket for my handset with a little cord", "带一截小挂绳，能护住整个手机的袋子"),
    ),
    "mufflers": (
        ("a thick knitted strip to keep icy wind off my neck", "冬天把脖子严实裹住的厚针织长条"),
        ("a wool neck warmer to tuck inside a winter coat", "脖子上绕几圈塞进大衣，保暖用的羊毛长巾"),
    ),
    "necklace_and_chains": (
        ("a complete strand of beads to clasp around the neck", "绕着脖子扣起来的一整串珠饰"),
        ("a long gold chain ready to wear around my neck", "整条金属链挂在颈部，直接就能戴"),
    ),
    "night_suits": (
        ("a matching top and bottoms for sleeping", "上下两件配套的衣裤，晚上睡觉穿"),
        ("two-piece cotton sleepwear with a buttoned top", "纯棉睡衣套装，带扣子的上装和裤子"),
    ),
    "nightdress": (
        ("a loose one-piece gown for sleeping in", "一件宽大的长裙睡觉穿"),
        ("a long soft slip to wear to bed without bottoms", "夜里穿的软绵绵长款睡衣，不用另外穿裤子"),
    ),
    "patiala": (
        (
            "very full pleated pants draped from hip to ankle in Punjabi dress",
            "旁遮普风的下装，从胯到脚踝有很多层垂坠褶裥",
        ),
        (
            "baggy Indian bottoms with several folds of fabric at the back",
            "印度女式宽裤，后部和大腿处面料折起很多褶",
        ),
    ),
    "pendant": (
        ("a small detachable charm that slides onto a necklace", "单独一个小饰件，穿在已有的项链上"),
        ("a single hanging ornament for the chain I own", "有条链子了，缺中间垂下来的那颗装饰物"),
    ),
    "ring": (
        ("a metal band to wear on my finger", "戴在手指根部的一个金属圆圈"),
        (
            "something for a proposal with a stone that fits her finger",
            "求婚用的，镶宝石，要合她手指的尺寸",
        ),
    ),
    "salwar": (
        (
            "loose traditional South Asian trousers narrowing to a cuff at the ankle",
            "传统南亚宽腿裤，裤管靠近脚踝的地方收口",
        ),
        (
            "a pair of roomy bottoms for a kameez with a drawstring waist",
            "配印度长衣穿的宽松下装，用系绳收腰，裤脚收窄",
        ),
    ),
    "sandals": (
        ("everyday open-toed footwear held on with straps", "夏天穿的露趾鞋，几条带子固定脚面"),
        (
            "a pair of summer shoes with cutouts and buckles at the ankles",
            "带镂空的透气夏季鞋，脚腕上有扣带",
        ),
    ),
    "sarees": (
        (
            "an unstitched length of Indian fabric to pleat at the waist and drape over a shoulder",
            "印度女装，一整幅布在腰上折好再搭到一侧肩膀",
        ),
        (
            "a long silk wrap for a traditional Indian wedding with a decorative border",
            "参加印度婚礼穿的长幅丝绸，要缠到身上，边缘有装饰",
        ),
    ),
    "scarves": (
        ("a fine silk square to knot loosely at the neck", "领口打小结用的方形薄丝巾"),
        ("a lightweight patterned neck accessory for spring", "春天系在颈部做点缀的印花薄方巾"),
    ),
    "shirts": (
        (
            "a collared cotton button-down with long sleeves for the office",
            "上班穿的长袖上装，有翻领和一排扣子",
        ),
        (
            "a woven top with a collar and front buttons to tuck into my suit pants",
            "能扎进西裤里，领子挺括，正面扣子从上到下的衣服",
        ),
    ),
    "shoe_accessories": (
        ("replacement laces or inserts for footwear I already have", "鞋子已经有了，想换双鞋垫或者鞋带"),
        ("something to care for and polish my leather footwear", "护理皮鞋用的清洁上光用品"),
    ),
    "shorts": (
        ("casual summer bottoms that end above the knee for a day out", "夏天外出穿的下装，裤脚在膝盖上面"),
        ("short cotton pants for men with pockets for outdoor walks", "男士出门散步穿的短裤，有口袋"),
    ),
    "skirts": (
        (
            "a separate flared lower garment to pair with different blouses",
            "单穿在下半身，能跟不同上衣搭配的裙装",
        ),
        (
            "a pleated garment hanging from the waist in one open piece",
            "腰部往下自然垂着，有褶子，底边连成一圈",
        ),
    ),
    "socks": (
        ("cotton foot coverings for inside my walking shoes", "穿鞋前先套在脚上的吸汗棉织物"),
        (
            "a pair of knitted liners covering the toes and heels up to the ankle",
            "一双针织小物，从脚指头包到脚后跟，刚到脚踝",
        ),
    ),
    "sports_sandals": (
        (
            "open hiking footwear with adjustable straps and grippy soles",
            "户外徒步穿的露趾鞋，可调节织带，鞋底防滑",
        ),
        (
            "rugged water shoes with hook and loop fastenings and exposed toes",
            "趟水穿的结实运动鞋，脚趾露在外面，有魔术贴",
        ),
    ),
    "sports_shoes": (
        ("cushioned trainers to absorb impact on distance runs", "长跑时减少落地冲击，有缓震的训练鞋"),
        ("lace-up athletic footwear for exercising at the gym", "健身房训练穿的系带运动鞋"),
    ),
    "stockings": (
        ("sheer hosiery long enough to reach the thigh", "薄薄一层丝袜，能拉到大腿"),
        ("fine nylon legwear worn with a skirt and dress shoes", "搭配裙装和单鞋的透明尼龙长筒袜"),
    ),
    "stoles": (
        (
            "a broad rectangular dress wrap to lay over both shoulders at a reception",
            "参加酒会搭在两边肩膀上的长方形宽披巾",
        ),
        (
            "a long elegant shawl to cover bare arms over an evening gown",
            "晚礼服外面盖住肩膀和手臂的长披肩",
        ),
    ),
    "sunglasses": (
        ("tinted lenses to cut glare when driving", "开车戴的深色镜片，挡住反光"),
        ("eyewear for protecting my eyes against bright sunlight", "强烈日光下保护眼睛的有色眼镜"),
    ),
    "suspenders": (
        (
            "two elastic straps that clip to my trousers and pass over the shoulders",
            "两根弹力带从肩膀绕过去，夹住裤腰",
        ),
        ("braces for holding up pants with an X at the back", "防裤子掉下来用的，背后交叉成叉形的吊带"),
    ),
    "sweaters": (
        ("a warm woollen knit pullover to wear over a collared shirt", "有领衬衣外面套的羊毛针织保暖上衣"),
        ("a long sleeved yarn top with a ribbed hem for winter", "冬天穿的长袖毛线上装，罗纹收边"),
    ),
    "sweatshirts": (
        (
            "a thick cotton pullover with a brushed inside and ribbed cuffs",
            "抓绒内里、厚棉布面料和弹力袖口的套头上衣",
        ),
        ("a hooded fleece top with a big front pocket", "有帽子的休闲运动上衣，肚子前面有个大口袋"),
    ),
    "ties": (
        (
            "a long narrow strip of silk knotted under a shirt collar",
            "在衬衣领子底下打结垂到胸前的窄长丝料",
        ),
        ("a formal neck accessory with a pointed end for a suit", "配西装围在领口，末端是尖角的饰物"),
    ),
    "tops": (
        ("a fashionable blouse for women to go with high waist jeans", "搭高腰牛仔裤穿的女款时装上衣"),
        (
            "a light feminine upper garment with a pretty neckline and short sleeves",
            "领口有装饰的薄款女式短袖上装",
        ),
    ),
    "track_pants": (
        (
            "full length joggers with an elasticated waist for workouts",
            "跑步锻炼时穿的运动长裤，腰部是松紧的",
        ),
        ("athletic bottoms with side stripes for the running track", "操场训练穿的长下装，两侧有运动条纹"),
    ),
    "tracksuits": (
        ("a zip jacket and matching warm-up pants for training", "训练热身穿的整套运动服，拉链上衣配长裤"),
        ("a coordinated two-piece sports outfit for jogging", "慢跑时上下身配套的两件运动装"),
    ),
    "trousers": (
        ("straight-cut pressed pants with a crease for work", "上班穿的笔挺长裤，裤腿正面有熨出来的中线"),
        ("tailored office bottoms to wear with a blazer", "跟西装外套配的合身长裤，通勤用"),
    ),
    "trunk": (
        ("close-fitting men's underwear with short squared legs", "男士紧身四角内裤，裤管很短"),
        (
            "snug stretch underpants for men ending at the top of the thigh",
            "贴着身体的男款弹性内裤，裤腿只到大腿根下面一点",
        ),
    ),
    "tshirts": (
        ("a basic cotton short-sleeved crew neck pullover", "圆领纯棉短袖，直接套头穿"),
        ("a simple jersey top with a printed graphic on the chest", "胸前有印花图案的无领短袖上装"),
    ),
    "tunics": (
        ("a long loose top that comes halfway down the thigh", "比普通上衣长，宽松下摆盖到大腿中间"),
        (
            "a straight longline blouse covering the hips to wear over tights",
            "穿在紧身裤外面，直筒长款下摆能盖过臀部",
        ),
    ),
    "wallets": (
        ("a folding case with slots for cash and bank cards", "能对折收好现金和银行卡的小皮夹"),
        ("a small leather billfold for the back pocket", "能放进后裤袋，把纸钞叠起来收好的皮具"),
    ),
    "watches": (
        ("a little clock on a strap around the wrist", "有条腕带系在手上看时间的小钟"),
        ("a wrist accessory with a dial showing hours and minutes", "手腕装饰物，有表盘能显示小时和分钟"),
    ),
}

# Match the mode and the shopping context across all 74 categories.
# The negative examples contain the same physical characteristics.
REQUESTS = (
    ("Can we look at options for {}?", "可以看看{}吗？"),
    ("I'd like to pick out {}.", "我准备挑{}。"),
    ("Do you carry {}? I might buy one.", "想买{}，能找得到吗？"),
    ("A different purchase for someone else at home. I need {}.", "给家里另一个人买点别的，需要{}。"),
    ("They asked me to find {} for them.", "托我代买的是{}。"),
    ("Next on the shopping list is {}.", "下面想看的东西是{}。"),
    ("{}", "{}"),
)
HISTORY = (
    ("Would the one you just showed me work as {}?", "刚才那件合适吗？我在找{}。"),
    ("Still thinking about the one I saw. Is it {}?", "还是眼前这件，它属于{}吗？"),
    ("Within this selection find me the best match for {}.", "在这页中选最符合{}的一件。"),
    ("Does the last suggestion fit my description of {}?", "最后那个和我说的{}对得上吗？"),
)
LIMITS = (
    ("I'd like to spend {limit} on this purchase.", "这次需要{limit}。"),
    ("My budget on what I see is {limit}.", "这里的东西要{limit}。"),
    ("Same idea, but get me a list {limit}.", "还是原来的，只是要找{limit}的。"),
    ("These should be {limit}.", "前面那批都要{limit}。"),
    ("I want something {limit}.", "我想要{limit}的。"),
)


def contrasts():
    if set(FEATURES) != {key for key, *_ in catalog()}:
        raise ValueError("The attributes must cover the catalog")
    rng = Random(80413)
    for key, phrases in FEATURES.items():
        for pair in phrases:
            for j, phrase in enumerate(pair):
                for i, templates in enumerate(REQUESTS):
                    scene = MODES[i % len(MODES)]
                    line = templates[j].format(phrase)
                    limit = rng.choice(BOUNDS)[j].format(n=rng.randint(38, 195))
                    rest = (" Please keep it " + limit + ".", "价格" + limit + "。")[j]
                    yield Input(scene, line), key
                    if i % 2:
                        yield Input(scene, line + rest), key
                        follow = rng.choice(HISTORY)[j].format(phrase)
                        yield Input(scene, follow + rest if i == 1 else follow), ""
                        yield Input(scene, rng.choice(LIMITS)[j].format(limit=limit)), ""


def dataset():
    rows = []
    labels = {}
    for r, label in contrasts():
        text = prompt(r.state, r.message)
        if text in labels:
            if labels[text] != label:
                raise ValueError("Conflicting attribute labels")
            continue
        rows.append(r)
        labels[text] = label
    return rows, labels
