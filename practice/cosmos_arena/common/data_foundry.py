"""Unified Search-Rec-Ads domain catalog, multi-archetype personas, ad campaigns, and BM25 lexical index."""

from __future__ import annotations

from dataclasses import dataclass, field
import math
import re
from typing import Dict, List, Tuple
import numpy as np


@dataclass
class CatalogItem:
    item_id: int          # 1..N (0 reserved for Padding/OOV)
    cate_id: int          # 1..6
    category_name: str
    title: str
    price: float
    norm_price: float
    tags: str
    is_new_cold_item: bool = False
    is_ad: bool = False
    campaign_id: int = 0
    sub_topic: int = 0


@dataclass
class UserPersona:
    user_id: int
    name: str
    avatar_emoji: str
    archetype: str
    age_bucket: int
    city_tier: int
    device_os: int
    bio: str
    preferred_cates: List[int]
    seed_history: List[int] = field(default_factory=list)


@dataclass
class AdCampaign:
    campaign_id: int
    advertiser_name: str
    cate_id: int
    target_category: str
    daily_budget: float
    target_cpa: float
    promoted_item_ids: List[int]


CATEGORIES: Dict[int, str] = {
    1: "硬核数码外设",
    2: "科幻与AI图书",
    3: "山野露营装备",
    4: "精品咖啡茶器",
    5: "萌宠智能生活",
    6: "极客桌搭家居",
}

# Rich 60-item curated catalog (10 per category, including zero-history cold-start new items & promoted ad items)
RAW_CATALOG_SPECS: List[Tuple[int, str, float, str, bool, int]] = [
    # Category 1: 硬核数码外设 (sub_topic 0: 键鼠输入, 1: 影音显示)
    (1, "KeyChron Q1 Pro 客制化全铝无线机械键盘", 899.0, "机械键盘 客制化 铝坨坨 蓝牙无线 红轴", False, 0),
    (1, "ROG 夜魔 Extreme 碳纤维定位板电竞机械键盘", 1699.0, "电竞 机械键盘 OLED屏幕 热插拔 无线", False, 0),
    (1, "罗技 MX Master 3S 人体工学静音电磁滚轮鼠标", 599.0, "办公鼠标 无线蓝牙 电磁滚轮 程序员必备", False, 0),
    (1, "LG 27寸 4K 160Hz NanoIPS 硬件防蓝光显示器", 2499.0, "4K显示器 高刷 TypeC反向供电 护眼屏", False, 1),
    (1, "Sony WH-1000XM5 双芯自适应主动降噪头戴耳机", 1999.0, "降噪耳机 蓝牙LDAC 通勤写代码 索尼", False, 1),
    (1, "闪极 140W 氮化镓桌面赛博透明棱镜快充站", 399.0, "氮化镓 充电器 桌面快充 多口PD笔记本", False, 0),
    (1, "雷电4 NVMe 2TB CNC全铝合金高速移动固态硬盘", 1199.0, "移动SSD 固态硬盘 雷电4 剪辑扩容", False, 1),
    (1, "HHKB Hybrid Type-S 静电容无刻程序员神级键盘", 2199.0, "静电容键盘 程序员 极客编码 无刻静音", True, 0),   # Cold-start new!
    (1, "傲风旗舰雷电4十四合一桌面扩展坞工作站 [推广]", 799.0, "扩展坞 雷电4 双4K输出 桌面理线", False, 1),       # Ad campaign 1
    (1, "NuPhy Air75 V2 矮轴超薄便携双模机械键盘 [推广]", 569.0, "矮轴键盘 便携无线 Mac适配 机械键盘", True, 0),  # Ad + Cold!

    # Category 2: 科幻与AI图书 (sub_topic 2: 科幻经典, 3: 搜广推与大模型技术)
    (2, "《银河系漫游指南》五部曲精装烫金典藏合集", 168.0, "科幻小说 漫游指南 脑洞幽默 太空星际", False, 2),
    (2, "《三体》全三册刘慈欣纪念插画精装版", 188.0, "硬科幻 三体 曲率引擎 宇宙社会学", False, 2),
    (2, "《深度学习推荐系统》王喆工业级算法架构实战", 99.0, "推荐系统 深度学习 双塔 特征交叉 算法面试", False, 3),
    (2, "《计算广告（第3版）》刘鹏流量变现与竞价博弈圣经", 118.0, "计算广告 eCPM GSP竞价 DSP CTR预估", False, 3),
    (2, "《大语言模型：从预训练、对齐到智能体架构》", 129.0, "LLM 大模型 RLHF RAG Agent 架构实战", False, 3),
    (2, "《基地》阿西莫夫银河帝国史诗七部曲全集", 238.0, "科幻经典 心理史学 银河帝国 太空歌剧", False, 2),
    (2, "《因果推断与搜广推去偏实战：从IPS到Uplift》", 108.0, "因果推断 去偏 Uplift增益 推荐算法", False, 3),
    (2, "《生成式推荐与语义词元：TIGER与HSTU前沿精讲》", 136.0, "生成式推荐 SemanticID RQVAE HSTU 前沿新书", True, 3),  # Cold-start new!
    (2, "极客时间《搜广推大模型全栈架构实战课》年卡 [推广]", 299.0, "算法专栏 搜广推 大模型 实战课程", False, 3),       # Ad campaign 2
    (2, "《沙丘》六部曲电影同名原著丝绒函套珍藏版 [推广]", 268.0, "科幻巨著 沙丘 弗兰克赫伯特 收藏版", False, 2),

    # Category 3: 山野露营装备 (sub_topic 4: 帐篷睡眠, 5: 炊具照明)
    (3, "牧高笛冷山 UL 超轻抗风双人硅胶徒步露营帐篷", 799.0, "露营帐篷 徒步超轻 防暴雨 山野过夜", False, 4),
    (3, "挪客黑胶钛银防晒天幕六角大空间户外野餐棚", 459.0, "黑胶天幕 防晒隔热 公园露营 户外聚会", False, 4),
    (3, "黑冰 B700 拒水鹅绒木乃伊零下10度保暖睡袋", 980.0, "羽绒睡袋 高海拔徒步 冬季露营 超轻收纳", False, 4),
    (3, "SnowPeak 雪峰纯钛单层超轻450ml户外露营马克杯", 289.0, "纯钛水杯 轻量化露营 篝火直烧 户外美学", False, 5),
    (3, "SOTO ST-310 蜘蛛炉户外防风便携卡式气炉", 499.0, "露营炉具 卡式炉 户外煮咖啡 山野料理", False, 5),
    (3, "BlackDiamond 碳纤维外锁超轻减震登山杖一对", 699.0, "登山杖 碳纤维 越野重装徒步 护膝", False, 4),
    (3, "Barebones 复古铁艺LED无极调光氛围露营提灯", 368.0, "露营灯 复古氛围灯 帐篷照明 TypeC充电", False, 5),
    (3, "纯钛折叠柴火炉超轻口袋野营篝火取暖烤架", 359.0, "纯钛柴火炉 篝火野营 bushcraft 新品", True, 5),         # Cold-start new!
    (3, "探险者全自动液压速开黑胶防雨家庭露营帐篷 [推广]", 599.0, "自动帐篷 家庭露营 免搭建 防晒防雨", False, 4),    # Ad campaign 3
    (3, "户外移动电源 1000W 磷酸铁锂正弦波露营电站 [推广]", 1899.0, "户外电源 露营用电 自驾游 太阳能快充", False, 5),

    # Category 4: 精品咖啡茶器 (sub_topic 6: 咖啡萃取, 7: 精品豆与茶器)
    (4, "泰摩栗子 C3 ESP 全金属数控钢刀手摇咖啡磨豆机", 399.0, "手摇磨豆机 意式手冲 咖啡器具 均匀研磨", False, 6),
    (4, "Fellow Stagg EKG 精准PID温控鹅颈手冲咖啡细口壶", 1180.0, "温控手冲壶 鹅颈细口 精品咖啡 极简黑", False, 6),
    (4, "埃塞俄比亚花魁 8.0 日晒耶加雪菲浅烘精品咖啡豆", 108.0, "精品咖啡豆 耶加雪菲 莓果花香 现烘手冲", False, 7),
    (4, "Hario V60 陶瓷螺旋肋骨手冲咖啡滤杯分享壶套装", 218.0, "V60滤杯 手冲咖啡 玻璃分享壶 入门套装", False, 6),
    (4, "巴拿马翡翠庄园红标瑰夏水洗柑橘茉莉风味熟豆", 328.0, "瑰夏咖啡豆 翡翠庄园 柑橘茉莉 手冲竞标", False, 7),
    (4, "Wacaco Nanopresso 便携免插电18Bar手压意式咖啡机", 469.0, "便携意式机 油脂丰富 出差露营浓缩咖啡", False, 6),
    (4, "日式粗陶手作柴烧抹茶碗与百本立竹制茶筅茶道组", 258.0, "宇治抹茶 茶道茶碗 百本立 东方器物", False, 7),
    (4, "无压流速计智能电子手冲咖啡称带蓝牙萃取曲线", 349.0, "咖啡电子称 流速监测 手冲计时 新品", True, 6),         # Cold-start new!
    (4, "隅田川庄园级冷萃冻干黑咖啡礼盒36颗装 [推广]", 139.0, "冻干咖啡 冷萃美式 办公室提神 零蔗糖", False, 7),       # Ad campaign 4
    (4, "铂富 Barista Pro 家用半自动研磨一体意式咖啡机 [推广]", 4299.0, "半自动咖啡机 蒸汽奶泡 家庭咖啡馆", False, 6),

    # Category 5: 萌宠智能生活 (sub_topic 8: 智能养宠硬件, 9: 营养粮与猫爬架)
    (5, "小佩智能可视双子星冻干分仓定时自动喂食器", 599.0, "自动喂食器 远程看猫 防卡粮 智能养宠", False, 8),
    (5, "无线水电分离超静音四重过滤猫咪活水循环饮水机", 199.0, "宠物饮水机 无线感应 静音爱喝水 泌尿健康", False, 8),
    (5, "实木多层太空舱剑麻耐磨大型布偶猫爬架通天柱", 489.0, "实木猫爬架 透明太空舱 剑麻抓柱 稳固不晃", False, 9),
    (5, "渴望 Orijen 六种鱼美毛高蛋白无谷全期进口猫粮", 560.0, "进口猫粮 六种鱼 美毛护肤 高肉无谷", False, 9),
    (5, "CATLINK 全自动封闭防卡猫除臭净味智能猫砂盆", 1599.0, "自动猫砂盆 智能铲屎 多猫识别 远程监测", False, 8),
    (5, "宠物烘干箱负离子低分贝恒温家用猫咪洗澡吹干舱", 899.0, "宠物烘干箱 静音恒温 猫咪洗澡 不应激", False, 8),
    (5, "纯肉主食冻干生骨肉兔肉鹿肉猫咪营养增肥桶装", 168.0, "主食冻干 生骨肉 猫咪增肥 适口性极佳", False, 9),
    (5, "AI毫米波雷达猫咪心率呼吸睡眠健康监测智能项圈", 299.0, "智能项圈 AI健康监测 猫咪心率 新品", True, 8),        # Cold-start new!
    (5, "pidan 经典混合豆腐膨润土低尘除臭猫砂4袋装 [推广]", 119.0, "混合猫砂 极速结团 冲厕所除臭 养猫囤货", False, 9), # Ad campaign 5
    (5, "霍曼无线智能激光不规则轨迹自嗨解闷逗猫球 [推广]", 129.0, "自动逗猫器 消耗体力 猫咪玩具 智能避障", False, 8),

    # Category 6: 极客桌搭家居 (sub_topic 10: 桌面光影与支架, 11: 人体工学家具)
    (6, "明基 ScreenBar Halo 无线旋钮背光非对称屏幕挂灯", 1099.0, "屏幕挂灯 非对称光路 不反光 深夜写代码", False, 10),
    (6, "北美黑胡桃木实木双层桌面显示器增高架收纳底座", 329.0, "显示器增高架 黑胡桃木 键盘收纳 极客桌搭", False, 10),
    (6, "人体工学网布自适应腰托午休逍遥电脑办公椅", 1499.0, "人体工学椅 护腰久坐 程序员办公椅 透气网布", False, 11),
    (6, "双电机静音记忆高度电动升降黑胡桃实木办公桌", 2299.0, "电动升降桌 站立办公 实木桌板 稳固静音", False, 11),
    (6, "Matter协议 RGBIC 音乐律动拾音电竞桌面背光灯带", 249.0, "RGB氛围灯带 桌面背光 HomeKit智能联动", False, 10),
    (6, "全铝合金气压悬停机械臂单双屏显示器桌面支架", 399.0, "显示器支架 气压机械臂 释放桌面 竖屏看代码", False, 10),
    (6, "桌面磁吸模块化洞洞板耳机手柄工具收纳立架", 219.0, "桌面洞洞板 磁吸收纳 极客工位 整洁美学", False, 10),
    (6, "电子墨水屏桌面番茄钟温湿度GitHub贡献日历摆件", 279.0, "墨水屏摆件 番茄钟 GitHub日历 极客新品", True, 10),   # Cold-start new!
    (6, "飞利浦全域护眼智能落日氛围台灯支持米家联动 [推广]", 499.0, "护眼台灯 桌面氛围 智能调光 极客工位", False, 10), # Ad campaign 6
    (6, "德国进口毛毡防滑超大号极简深空灰桌面鼠标垫 [推广]", 99.0, "羊毛毡桌垫 极简桌搭 冬暖护腕 大号鼠标垫", False, 11),
]


class SimpleBM25Index:
    """Lightweight Chinese character + bigram + English token Okapi BM25 retriever."""

    def __init__(self, items: Dict[int, CatalogItem], k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.doc_tokens: Dict[int, List[str]] = {}
        self.df: Dict[str, int] = {}
        total_len = 0

        for iid, item in items.items():
            text = f"{item.title} {item.category_name} {item.tags}"
            toks = self.tokenize(text)
            self.doc_tokens[iid] = toks
            total_len += len(toks)
            for t in set(toks):
                self.df[t] = self.df.get(t, 0) + 1

        self.n_docs = max(len(items), 1)
        self.avgdl = total_len / self.n_docs

    @staticmethod
    def tokenize(text: str) -> List[str]:
        text = text.lower()
        en_words = re.findall(r"[a-z0-9]+", text)
        zh_chunks = re.findall(r"[\u4e00-\u9fff]+", text)
        zh_tokens: List[str] = []
        for chunk in zh_chunks:
            zh_tokens.extend(list(chunk))
            if len(chunk) >= 2:
                zh_tokens.extend(chunk[i : i + 2] for i in range(len(chunk) - 1))
        return en_words + zh_tokens

    def search(self, query: str, top_k: int = 25) -> List[Tuple[int, float]]:
        q_toks = self.tokenize(query)
        if not q_toks:
            return []
        scores: List[Tuple[int, float]] = []
        for iid, d_toks in self.doc_tokens.items():
            dl = len(d_toks)
            score = 0.0
            for qt in q_toks:
                df = self.df.get(qt, 0)
                if df == 0:
                    continue
                tf = d_toks.count(qt)
                if tf == 0:
                    continue
                idf = math.log(1.0 + (self.n_docs - df + 0.5) / (df + 0.5))
                denom = tf + self.k1 * (1.0 - self.b + self.b * dl / max(self.avgdl, 1.0))
                score += idf * (tf * (self.k1 + 1.0)) / denom
            if score > 0.05:
                scores.append((iid, score))
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]


class CosmosDataFoundry:
    """Builds the unified single-domain Search-Rec-Ads catalog, user personas, ad campaigns, and training logs."""

    def __init__(self, seed: int = 2026):
        self.rng = np.random.default_rng(seed)
        self.items: Dict[int, CatalogItem] = {}
        self.campaigns: Dict[int, AdCampaign] = {}
        self.personas: Dict[int, UserPersona] = {}
        self._build_catalog_and_ads()
        self._build_personas()
        self.item_semantic_vectors = self._build_item_semantic_vectors()
        self.bm25 = SimpleBM25Index(self.items)

    def _build_catalog_and_ads(self) -> None:
        ad_specs = {
            1: ("星际外设旗舰店", 1, 180.0, 42.0),
            2: ("图灵与极客书社", 2, 150.0, 35.0),
            3: ("山野自由露营馆", 3, 200.0, 48.0),
            4: ("北回归线咖啡工坊", 4, 160.0, 38.0),
            5: ("喵星智能生活舱", 5, 170.0, 36.0),
            6: ("摩根极客桌搭室", 6, 190.0, 44.0),
        }
        camp_items: Dict[int, List[int]] = {cid: [] for cid in ad_specs}
        prices = [p for _, _, p, _, _, _ in RAW_CATALOG_SPECS]
        max_log_p = math.log1p(max(prices))

        for idx, (cid, title, price, tags, is_cold, sub_topic) in enumerate(RAW_CATALOG_SPECS, start=1):
            is_ad = "[推广]" in title
            campaign_id = cid if is_ad else 0
            if is_ad:
                camp_items[cid].append(idx)
            self.items[idx] = CatalogItem(
                item_id=idx,
                cate_id=cid,
                category_name=CATEGORIES[cid],
                title=title,
                price=price,
                norm_price=round(math.log1p(price) / max_log_p, 4),
                tags=tags,
                is_new_cold_item=is_cold,
                is_ad=is_ad,
                campaign_id=campaign_id,
                sub_topic=sub_topic,
            )

        for camp_id, (adv_name, cate_id, budget, cpa) in ad_specs.items():
            self.campaigns[camp_id] = AdCampaign(
                campaign_id=camp_id,
                advertiser_name=adv_name,
                cate_id=cate_id,
                target_category=CATEGORIES[cate_id],
                daily_budget=budget,
                target_cpa=cpa,
                promoted_item_ids=camp_items[camp_id],
            )

    def _build_personas(self) -> None:
        self.personas = {
            101: UserPersona(
                user_id=101,
                name="数码极客 · 阿哲",
                avatar_emoji="🎧",
                archetype="重度键鼠与极客桌搭发烧友",
                age_bucket=2,
                city_tier=1,
                device_os=1,
                bio="全栈工程师，热衷客制化机械键盘、4K显示器与暗黑风极客工位改造。",
                preferred_cates=[1, 6],
                seed_history=[1, 51, 3, 56, 4, 6, 52],
            ),
            102: UserPersona(
                user_id=102,
                name="科幻算法书迷 · 林溪",
                avatar_emoji="📚",
                archetype="硬科幻读者 & 手冲咖啡爱好者",
                age_bucket=2,
                city_tier=1,
                device_os=2,
                bio="搜广推算法研究员，桌上永远摆着《银河系漫游指南》与一杯浅烘手冲耶加雪菲。",
                preferred_cates=[2, 4],
                seed_history=[11, 33, 13, 31, 12, 15, 34],
            ),
            103: UserPersona(
                user_id=103,
                name="山野露营控 · 大川",
                avatar_emoji="🏕️",
                archetype="周末徒步与轻量化野营玩家",
                age_bucket=3,
                city_tier=2,
                device_os=1,
                bio="每逢周末必进山，偏爱纯钛炊具、超轻徒步帐篷与户外便携咖啡装备。",
                preferred_cates=[3, 4],
                seed_history=[21, 24, 25, 36, 23, 26],
            ),
            104: UserPersona(
                user_id=104,
                name="萌宠居家达人 · 小满",
                avatar_emoji="🐱",
                archetype="两只布偶猫的智能养宠铲屎官",
                age_bucket=1,
                city_tier=1,
                device_os=2,
                bio="家里有两只布偶猫，对智能喂食器、低尘猫砂和温馨智能家居毫无抵抗力。",
                preferred_cates=[5, 6],
                seed_history=[41, 44, 42, 43, 55, 47],
            ),
            105: UserPersona(
                user_id=105,
                name="零历史纯新客 · 漫游者0号",
                avatar_emoji="🌱",
                archetype="刚注册 0 交互的冷启动白纸用户",
                age_bucket=2,
                city_tier=2,
                device_os=1,
                bio="刚刚踏入星海市集的新用户（历史序列为空）！最适合用来亲手点击几件某类商品，观察实时序列反馈与 60s 模型增量热更新如何重塑整页推荐！",
                preferred_cates=[],
                seed_history=[],
            ),
        }

    def _build_item_semantic_vectors(self) -> np.ndarray:
        """Construct structured 32-D content embeddings (row 0 = PAD zero vector) for RQVAEModel Semantic IDs."""
        n_items = len(self.items)
        mat = np.zeros((n_items + 1, 32), dtype=np.float32)
        cate_prototypes = self.rng.normal(0, 1.0, size=(7, 32)).astype(np.float32)
        sub_prototypes = self.rng.normal(0, 0.55, size=(14, 32)).astype(np.float32)

        for iid, item in self.items.items():
            vec = (
                1.35 * cate_prototypes[item.cate_id]
                + 0.85 * sub_prototypes[item.sub_topic]
                + 0.18 * self.rng.normal(0, 1.0, size=32).astype(np.float32)
            )
            vec[0] += item.norm_price * 0.5
            norm = np.linalg.norm(vec) + 1e-8
            mat[iid] = vec / norm
        return mat

    def generate_offline_logs(self, num_synthetic_users: int = 160) -> Tuple[List[dict], List[dict]]:
        """
        Generate time-ordered exposure logs with 1:4 negative downsampling for initial v1 training,
        plus an un-downsampled calibration holdout split to fit post-hoc Isotonic probability calibration.
        Cold-start items (is_new_cold_item=True) are intentionally excluded from collaborative training logs
        so only RQVAE Semantic-ID generative recall (or post-click online learning!) can surface them!
        """
        warm_items_by_cate: Dict[int, List[int]] = {c: [] for c in CATEGORIES}
        all_warm_items: List[int] = []
        for iid, item in self.items.items():
            if not item.is_new_cold_item:
                warm_items_by_cate[item.cate_id].append(iid)
                all_warm_items.append(iid)

        # Build user pool: our 5 interactive personas (101..105) + background users (1..100, 106..)
        user_profiles: List[Tuple[int, int, int, int, List[int]]] = []
        for uid, p in self.personas.items():
            user_profiles.append((uid, p.age_bucket, p.city_tier, p.device_os, p.preferred_cates))

        all_cates = list(CATEGORIES.keys())
        for uid in range(1, num_synthetic_users + 1):
            if uid in self.personas:
                continue
            pref = list(self.rng.choice(all_cates, size=2, replace=False))
            user_profiles.append((
                uid,
                int(self.rng.integers(1, 5)),
                int(self.rng.integers(1, 4)),
                int(self.rng.integers(1, 3)),
                pref,
            ))

        train_records: List[dict] = []
        calib_records: List[dict] = []

        for uid, age_b, city_t, dev_os, pref_cates in user_profiles:
            # Cold-start persona 105 has zero historical logs before online interaction!
            if uid == 105 or not pref_cates:
                continue

            hist: List[int] = []
            if uid in self.personas:
                hist = list(self.personas[uid].seed_history[:3])

            n_exposures = 34 if uid not in self.personas else 180
            for step in range(n_exposures):
                # Candidate item: 50% from preferred categories, 50% random exposure
                if self.rng.random() < 0.50:
                    c_pick = int(self.rng.choice(pref_cates))
                    cand_id = int(self.rng.choice(warm_items_by_cate[c_pick]))
                else:
                    cand_id = int(self.rng.choice(all_warm_items))

                cand_item = self.items[cand_id]
                # True underlying latent click & conversion probability with clear persona preference contrast
                in_pref = cand_item.cate_id in pref_cates
                recent_same_cate = sum(1 for h in hist[-5:] if self.items[h].cate_id == cand_item.cate_id)
                base_logit = -2.95 + (2.35 if in_pref else -1.65) + 0.45 * recent_same_cate - 0.20 * cand_item.norm_price
                true_pctr = 1.0 / (1.0 + math.exp(-base_logit))
                true_pcvr = 0.30 if in_pref else 0.03

                clicked = 1.0 if self.rng.random() < true_pctr else 0.0
                converted = 1.0 if (clicked > 0.5 and self.rng.random() < true_pcvr) else 0.0

                rec = {
                    "user_id": uid,
                    "age_bucket": age_b,
                    "city_tier": city_t,
                    "device_os": dev_os,
                    "target_item_id": cand_id,
                    "target_cate_id": cand_item.cate_id,
                    "norm_price": cand_item.norm_price,
                    "hist_item_ids": list(hist[-12:]),
                    "hist_cate_ids": [self.items[h].cate_id for h in hist[-12:]],
                    "click_label": clicked,
                    "cvr_label": converted,
                    "is_realtime": False,
                    "sample_weight": 1.0,
                }

                # Last 20% exposures go to un-downsampled calibration holdout; first 80% apply 1:3 negative downsampling
                if step >= int(n_exposures * 0.8):
                    calib_records.append(rec)
                else:
                    if clicked > 0.5 or self.rng.random() < 0.32:
                        train_records.append(rec)

                if clicked > 0.5:
                    hist.append(cand_id)

        return train_records, calib_records
