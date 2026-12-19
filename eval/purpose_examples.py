"""Pair multiple descriptions for each catalog category, with the same contexts for every label."""

from .policy_examples import Sample, catalog

# English and Chinese descriptions are not literal product names. Keep
# both languages together when withholding a description during development.
DESCRIPTIONS = {
    "accessory_gift_set": (
        "several little matching extras in a presentation case",
        "成套小物装在一起拆礼物时好看",
        "ready wrapped dress accessories for a celebration",
        "适合送人的多件搭配小饰品",
    ),
    "backpacks": (
        "a school carryall with twin shoulder straps",
        "通勤背着走能放课本和水杯的袋子",
        "something to haul my books hands free on both shoulders",
        "左右肩各有一根带子能装很多东西",
    ),
    "bangle": (
        "stiff circlet to slide past my hand",
        "不用扣子直接套在腕部的硬圈首饰",
        "polished wrist ornament that stays round when off",
        "一只整体成型的玉质腕饰",
    ),
    "bath_robe": (
        "towelling cover with a sash for the pool changing room",
        "洗完澡系上腰带吸水的长外衣",
        "something absorbent I can tie around me after bathing",
        "出浴后套上就能擦干的睡袍",
    ),
    "belts": (
        "a narrow length of leather to keep my pants up",
        "腰间扣紧免得裤头往下掉",
        "adjustable waist strap with holes for a metal prong",
        "穿进牛仔服腰部几个环再扣住的东西",
    ),
    "boxers": (
        "loose short underwear with roomy legs for men",
        "男士宽松透气四角内衣",
        "men's woven underpants with a fly and free legs",
        "男款四角底裤裤管宽一些",
    ),
    "bra": (
        "support to wear beneath a blouse with adjustable straps",
        "能托住胸部的双肩带内衣",
        "a fitted undergarment with two cups",
        "有罩杯和背扣的贴身内衣",
    ),
    "bracelet": (
        "small linked charms to clasp around the wrist",
        "手腕上戴的软链装饰品",
        "a strand of decorative beads worn just above the hand",
        "平时出门配衣服的串珠腕饰",
    ),
    "briefs": (
        "high cut underpants with no legs",
        "贴身穿的内裤两边开口到大腿根",
        "close fitting underwear with a triangular front",
        "两侧没有裤腿的三角形底裤",
    ),
    "camisoles": (
        "thin strappy undershirt for summer",
        "只有细肩带的轻薄内搭",
        "a sleeveless little top with spaghetti straps",
        "细带无袖贴身小上衣",
    ),
    "capris": (
        "cropped pants ending at mid calf",
        "裤腿刚好到小腿中间",
        "bottoms covering knees but baring the lower calves",
        "露出脚踝和半截小腿的裤子",
    ),
    "caps": (
        "something with a peak to shade my forehead",
        "戴头上前面有硬檐能挡太阳",
        "adjustable headwear for a baseball game",
        "能调头围的遮阳头饰",
    ),
    "casual_shoes": (
        "comfortable footwear for strolling around town",
        "周末逛街穿在脚上轻松百搭",
        "everyday lace ups to go with denim",
        "适合日常走路的低帮便鞋",
    ),
    "churidar": (
        "slim Indian bottoms that gather in folds at the ankles",
        "脚踝处堆起褶子的修身印度式下装",
        "traditional pants with surplus length at a narrow ankle",
        "小腿特别窄裤脚堆叠的民族下装",
    ),
    "clutches": (
        "tiny handleless purse to take to dinner",
        "参加晚宴时直接握在手心的小袋",
        "a small evening case I can tuck under my arm",
        "没有肩带可以夹在腋下的晚宴小包",
    ),
    "cufflinks": (
        "paired fasteners for French shirt sleeves",
        "固定法式衬衣袖口的金属小饰物",
        "metal studs for joining folded sleeve ends",
        "代替纽扣把两边袖口扣起来的一对配件",
    ),
    "dresses": (
        "a single garment with a fitted bodice and flowing hem",
        "上下连在一起有飘逸裙摆的一件衣服",
        "one piece outfit with a skirt attached",
        "不用再配下装的收腰长裙",
    ),
    "duffel_bag": (
        "roomy cylindrical weekend luggage with short handles",
        "去健身房能塞毛巾衣物的大号筒形袋",
        "a soft holdall that fits gym gear and spare shoes",
        "短途出行能装几套衣服的软行李袋",
    ),
    "dupatta": (
        "length of fabric to drape with a Punjabi suit",
        "搭配旁遮普服装披在头上和肩上的长纱",
        "light covering worn with a kameez across the chest",
        "南亚传统女装配的两端垂在肩后的长条头纱",
    ),
    "earrings": (
        "two matching drops for pierced lobes",
        "一对垂在耳垂下面的首饰",
        "little hoops I can wear through each ear",
        "耳洞里戴的小钉状装饰",
    ),
    "flats": (
        "comfortable pumps that add no height",
        "鞋底前后一样高的芭蕾款单鞋",
        "slip on ballet footwear for walking at work",
        "不带跟的浅口女鞋",
    ),
    "flip_flops": (
        "flat beach footwear with a Y strap",
        "海边穿的大拇指和二趾之间夹根带",
        "easy rubber slip ons with a toe post",
        "沙滩上套脚的夹趾拖鞋",
    ),
    "formal_shoes": (
        "smart polished lace ups for an interview",
        "参加正式会议配西服的亮面皮鞋",
        "dressy footwear for black tie events",
        "搭商务西服穿的系带皮鞋",
    ),
    "gloves": (
        "a pair of insulated covers for my hands",
        "冬天骑车保护双手不挨冻",
        "keep each fingertip warm outdoors",
        "天冷了套在两只手上还能分开五指",
    ),
    "handbags": (
        "a daily purse to hang from my forearm",
        "日常出门拎着能放化妆品和钥匙的包",
        "something with two handles for my purse and make up",
        "能挎在手臂上的女包",
    ),
    "heels": (
        "pointed pumps with a tall lift in the back",
        "穿了能增高几厘米有细跟的鞋",
        "dressy footwear that makes me taller at parties",
        "晚宴穿的后跟明显抬高的女鞋",
    ),
    "innerwear_vests": (
        "sleeveless cotton base layer under a dress shirt",
        "穿在衬衣里面吸汗的无袖汗衫",
        "a wide strapped undershirt for hot days",
        "夏天贴身穿宽肩带的打底汗衫",
    ),
    "jackets": (
        "a short outer layer with sleeves and a zip",
        "防风能拉上拉链的短款外套",
        "light coat for breezy weather",
        "换季时套在外面挡风的短外衣",
    ),
    "jeans": (
        "classic indigo denim pants with rivets",
        "水洗丹宁面料的五袋长下装",
        "durable blue denim with a zip fly",
        "厚实耐穿带铆钉的丹宁下装",
    ),
    "jeggings": (
        "pull on denim look pants that cling like tights",
        "长得像牛仔布穿起来很有弹性的贴腿下装",
        "skinny faux denim with an elastic waist",
        "松紧腰紧贴腿部有仿丹宁纹路的裤子",
    ),
    "jewellery_set": (
        "coordinating ornaments for ears and neck",
        "佩戴在耳朵和颈部的一整套装饰品",
        "a matching chain and pair of studs in one box",
        "耳饰和颈饰配成一套的礼品",
    ),
    "kurta_sets": (
        "a long Indian shirt sold with matching pants",
        "印度传统长上装配套下装一起买",
        "two piece ethnic outfit with a knee length top",
        "成套的南亚长袍和配套裤子",
    ),
    "kurtas": (
        "long traditional South Asian shirt with side slits",
        "印度传统男装到膝盖有侧开衩的长上装",
        "knee length Indian pullover worn over loose pants",
        "搭在宽松裤子外面的民族风长衫",
    ),
    "kurtis": (
        "a short Indian style blouse over denim",
        "牛仔下装外面搭的短版印度式女衫",
        "hip length ethnic Indian top for women",
        "南亚风女式及臀短上装",
    ),
    "laptop_bag": (
        "padded carrier with a compartment for my work computer",
        "能放笔记本和电源线还有防震夹层的袋子",
        "a protective shoulder case for a portable computer",
        "通勤时保护笔记本电脑的手拎袋",
    ),
    "leggings": (
        "opaque footless tights that stretch for yoga",
        "健身时拉伸用的弹力贴身长下装",
        "tight elastic bottoms to wear under a long shirt",
        "长上装下面搭配的紧身弹力裤",
    ),
    "lounge_pants": (
        "roomy ankle length bottoms for the sofa",
        "在家休息穿的柔软宽松长下装",
        "soft full length pajama bottoms sold separately",
        "窝沙发时穿到脚踝的居家下装",
    ),
    "lounge_shorts": (
        "loose above knee bottoms for lazy days indoors",
        "在家穿的松紧腰短下装",
        "short pajama bottoms for hanging out at home",
        "休息时穿没到膝盖的宽松睡裤",
    ),
    "messenger_bag": (
        "a courier style satchel with a flap and long strap",
        "上班背一根斜跨胸前的带子装文件",
        "single strap carryall that rests on the opposite hip",
        "一边肩膀背着另一侧腰边放包的邮差款",
    ),
    "mobile_pouch": (
        "protective sleeve sized for just a phone",
        "只装一台手机的随身小袋",
        "a tiny case for carrying my handset",
        "挂起来放智能手机的保护套",
    ),
    "mufflers": (
        "a chunky woollen wrap to stop draughts at my collar",
        "围在脖子上挡寒风的厚织物",
        "insulation between my chin and my coat for winter",
        "天冷保护咽喉不进冷风的针织品",
    ),
    "necklace_and_chains": (
        "jewellery to clasp around the neck",
        "戴在颈部垂到胸口的细链饰物",
        "a string of pearls resting on my collarbone",
        "环绕脖子一圈的珍珠首饰",
    ),
    "night_suits": (
        "coordinated top and bottoms for bedtime",
        "睡觉穿的上下两件配套衣服",
        "two piece pajamas for sleeping",
        "夜里穿的成套睡衣和睡裤",
    ),
    "nightdress": (
        "one piece nightgown for bed",
        "睡觉时穿的宽松连身裙",
        "long loose sleepwear with no separate bottoms",
        "夜里穿的一件式长款睡衣",
    ),
    "patiala": (
        "Punjabi style bottoms with many folds at the hip",
        "旁遮普风格胯部有很多褶裥的宽松下装",
        "heavily pleated baggy bottoms from Punjab",
        "腰胯处大量打褶的北印度宽腿下装",
    ),
    "pendant": (
        "one ornament to hang from a chain I own",
        "串在已有颈链上的一颗装饰件",
        "a drop charm for my neck chain",
        "挂在链条中间垂下来的一枚小挂件",
    ),
    "ring": (
        "a small loop of jewellery for one finger",
        "套在无名指上的一圈首饰",
        "a promise band to slide on a finger",
        "订婚时戴在手指上的指环",
    ),
    "salwar": (
        "voluminous South Asian bottoms narrowing at the ankle",
        "南亚上宽下窄在脚口收紧的肥腿下装",
        "roomy traditional drawstring pants for a kameez",
        "搭配传统印式长衣的抽绳收脚裤",
    ),
    "sandals": (
        "open toe footwear with straps for summer",
        "夏天穿脚趾露在外面有带子的鞋",
        "airy strappy footwear with a heel strap",
        "露脚面后跟有带的夏季鞋",
    ),
    "sarees": (
        "a long piece of Indian fabric to pleat at the waist",
        "腰上打褶一端搭到肩上的印度女装",
        "traditional drape wound around the body over a blouse",
        "南亚女性用整幅面料裹身的民族服装",
    ),
    "scarves": (
        "a narrow piece of fabric to tie round the neck",
        "打个结绕在脖子上的轻柔长布",
        "a silk square for my throat with a light coat",
        "绕在领口可以系花结的薄丝织物",
    ),
    "shirts": (
        "button front workwear with a collar and cuffs",
        "通勤穿的有领子前面一排扣子的上装",
        "long sleeved button down for the office",
        "搭西服里面能系领结有袖口的衣服",
    ),
    "shoe_accessories": (
        "replacement laces for my footwear",
        "换掉旧的鞋带和鞋垫",
        "something to cushion the inside of a shoe",
        "放进鞋里改善脚感的小物件",
    ),
    "shorts": (
        "everyday bottoms with a hem above the knee",
        "夏天穿的裤腿到大腿的下装",
        "summer pants that show my knees",
        "膝盖以上的清凉裤装",
    ),
    "skirts": (
        "a separate flared garment from waist to knee",
        "腰以下单穿有摆没有裤腿的下装",
        "a pleated bottom I can pair with a blouse",
        "搭配衬衣的百褶裙下装",
    ),
    "socks": (
        "cotton covers to wear inside my sneakers",
        "套在脚上隔开皮肤和鞋子吸汗",
        "a pair of soft ankle length foot coverings",
        "只到脚踝的配鞋棉织品",
    ),
    "sports_sandals": (
        "rugged open footwear for hiking in water",
        "有防滑底绑带露脚趾的户外鞋",
        "strappy trail footwear with ventilation",
        "适合溯溪固定脚踝的开放式鞋",
    ),
    "sports_shoes": (
        "cushioned trainers for a morning jog",
        "慢跑时脚下减震透气的鞋",
        "athletic footwear for treadmill workouts",
        "健身房跑步机上穿的缓震款",
    ),
    "stockings": (
        "sheer hosiery to cover the legs",
        "穿裙子时套在腿上的薄丝袜",
        "thin legwear that comes up to the thigh",
        "包住脚一直到大腿的透明袜",
    ),
    "stoles": (
        "a broad decorative drape for bare shoulders",
        "宴会时盖住肩膀的宽幅装饰巾",
        "a light shawl to cover my upper arms",
        "搭配礼服从肩头披到上臂的一块布",
    ),
    "sunglasses": (
        "tinted eyewear to cut the glare on the road",
        "出门光太刺眼用来保护眼睛的深色镜片",
        "dark glasses for bright days",
        "阳光下戴着遮挡眩光的眼镜",
    ),
    "suspenders": (
        "two straps to clip to my waistband and go over my shoulders",
        "夹住裤腰两边搭过肩头防止下滑的带子",
        "braces to hold up trousers from the shoulders",
        "两根从肩上吊起裤子的弹力带",
    ),
    "sweaters": (
        "a warm cable knit jumper for cold evenings",
        "保暖的粗针套头针织衫",
        "soft knitted wool top with long sleeves",
        "冬天穿的羊毛编织长袖上装",
    ),
    "sweatshirts": (
        "a casual pullover made of fleece with ribbed cuffs",
        "休闲穿的加绒套头衫袖口收紧",
        "a hooded cotton top with a front pocket",
        "带帽兜和袋鼠口袋的宽松上衣",
    ),
    "ties": (
        "something long and narrow to knot under my collar",
        "西服里面在领口打结垂下的一条布",
        "a formal strip of fabric hanging down a shirt front",
        "商务场合挂在脖子上打结的条状配件",
    ),
    "tops": (
        "a women's blouse to pair with a skirt",
        "平时和裙子搭配的女式小衫",
        "a feminine separate for the upper body",
        "女生日常穿在上半身的小衫",
    ),
    "track_pants": (
        "light athletic bottoms reaching the ankles",
        "锻炼慢跑穿的长款下装",
        "long joggers for my training sessions",
        "做热身用的宽松长运动下装",
    ),
    "tracksuits": (
        "a matching zip up and joggers for warming up",
        "运动前热身穿的整套上下装",
        "training outfit with a top and matching pants",
        "锻炼穿的拉链外套和裤子一整身",
    ),
    "trousers": (
        "smart straight leg pants for the office",
        "商务场合穿的笔挺西装下装",
        "full length tailored slacks with a crease",
        "上班穿的中间有烫线的正装下装",
    ),
    "trunk": (
        "snug men's underwear with very short square legs",
        "男性贴身内裤方形短裤脚",
        "men's brief length underwear cut straight along the thigh",
        "紧身四角男内裤裤脚很短",
    ),
    "tshirts": (
        "a short sleeved cotton crew neck for weekends",
        "没有领子短袖圆领的棉上衣",
        "simple casual tee with no buttons",
        "夏天套头穿的圆领短袖衫",
    ),
    "tunics": (
        "an elongated loose blouse covering my hips",
        "衣摆盖过臀部宽松的上衣",
        "a longline top over slim bottoms",
        "下面配紧身下装的中长女衫",
    ),
    "wallets": (
        "a slim pocket organizer for cash and cards",
        "放银行卡和纸币随身揣兜的小夹子",
        "something folding to hold my banknotes and change",
        "能折起来收纳现金和卡片的小皮夹",
    ),
    "watches": (
        "something on my wrist to tell the time",
        "戴在腕上看几点的小物件",
        "a dial with hands strapped to my arm",
        "有表盘指针能戴着报时的配件",
    ),
}


FRAMES = (
    ("{}", "{}"),
    ("I'm shopping for a gift. Can you find {}?", "给家人买礼物，能帮我找一下{}吗？"),
    ("I could use {} on my days off.", "我想买{}，休息的时候可以用。"),
    ("A work colleague is trying to find {}.", "单位同事想找{}。"),
    ("Can I get {} in time for the holidays?", "想买{}，过节前就要用。"),
    ("Please show me {}. I'll pick it up after work.", "给我看看{}，可以下班去拿。"),
    ("A friend needs {} before winter.", "找一下{}，入冬前准备好。"),
    ("Someone at home mentioned needing {}.", "家里人说需要{}。"),
)

# Direct descriptions and requests identifying the recipient. The
# other contexts add a time or activity that may distract from the item.
RECIPIENT = {0, 1, 3, 7}


# Auxiliary wording used to select training contexts on development
# examples. Keep it out of the official evaluation, including paraphrases
# that only change the catalog noun or number.
DEVELOPMENT = (
    ("Do you stock something like this: {}?", "东西的名字不知道，功能是{}，你们卖吗？"),
    ("Where can I shop for {} for a friend at the office?", "帮我挑个{}吧，给办公室的同事。"),
    ("I just remembered I'm missing {} for my trip.", "想起来我出门还缺{}，有合适的吗？"),
    ("For the commute to work I could do with {}.", "是上班的时候用，我需要{}。"),
)


def reserved():
    for key, _, _, *known in catalog():
        terms = known + list(DESCRIPTIONS[key])
        for frame in DEVELOPMENT:
            for i, phrase in enumerate(terms):
                yield frame[i % 2].format(phrase)


def dataset():
    from backend.qwen_policy import prompt

    rows = []
    labels = {}
    for key, _, _, *known in catalog():
        pairs = zip(known[::2], known[1::2], strict=True)
        a, b, c, d = DESCRIPTIONS[key]
        for pair in (*pairs, (a, b), (c, d)):
            for i, frame in enumerate(FRAMES):
                for template, phrase in zip(frame, pair, strict=True):
                    text = template.format(phrase)
                    row = Sample("start", text, "new", "list", article=key, treatment="description")
                    rows.append(row)
                    labels[prompt(row.state, text)] = (key, i in RECIPIENT)
    if len(labels) != len(rows) or set(DESCRIPTIONS) != {r.article for r in rows}:
        raise ValueError("Expected unique descriptions and full catalog coverage")
    return rows, labels
