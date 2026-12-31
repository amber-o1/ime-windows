# -*- coding: utf-8 -*-
"""Build the M2 evaluation set v2 (baseline 32 + curated additions).

Output: ime-m2/data/eval-v2.csv
Columns: id,category,context_before,pinyin_input,expected,assertion,split,source
  split: baseline | dev | test
New cases are split deterministically (hash of id) into dev/test.
Long sentences get pinyin from pypinyin (phrase-aware).
"""
import csv, hashlib, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WS = os.path.dirname(ROOT)
BASELINE = os.path.join(WS, 'ime-m0', 'eval', 'baseline-cases.csv')
OUT = os.path.join(ROOT, 'data', 'eval-v2.csv')

from pypinyin import lazy_pinyin

LONG = [
    '明天早上八点在公司门口集合',
    '这份报告需要在周五之前提交',
    '他昨天下午去图书馆借了三本书',
    '我们周末打算去爬山或者看电影',
    '请你把会议纪要发到工作群里',
    '这个问题我已经反馈给技术部门了',
    '新版本的安装包已经上传到网盘',
    '孩子明天要参加学校的期中考试',
    '这家餐厅的川菜做得非常地道',
    '记得出门前把空调和灯都关掉',
    '我的手机快没电了需要借个充电器',
    '火车晚点了所以我们可能赶不上飞机',
    '麻烦你帮我修改一下这份合同的条款',
    '最近天气变冷了很多人都感冒了',
    '这次出差大概需要一周时间',
    '下个月我们准备搬到一个更大的办公室',
    '他每天早上六点起床跑步半小时',
    '请在收到邮件后尽快回复确认',
    '这个功能的设计还需要再讨论一下',
    '系统升级期间服务可能会短暂中断',
    '你上次推荐的那本书我已经看完了',
    '周末的机票比平时贵了不少',
    '我们正在评估几家供应商的报价',
    '这个项目的进度比原计划慢了两天',
    '他利用业余时间学习了人工智能相关课程',
    '妈妈让我过年回家的时候带点特产',
    '这家店的咖啡味道不错就是人太多了',
    '明天上午十点有一个重要的客户会议',
    '请把这份文件打印三份带到会议室',
    '我们公司的年会定在下周五晚上',
    '输入法的候选排序对打字体验影响很大',
    '离线模型推理速度决定了输入是否流畅',
    '这个测试用例覆盖了同音字和英文混输的场景',
    '用户反馈说长句输入的准确率还有提升空间',
    '我们在服务器上部署了新的配置和词典',
    '请检查一下日志里有没有报错信息',
    '这个接口返回的数据格式需要调整',
    '文档写得很清楚但是步骤有点多',
    '他花了两个小时才把这个问题定位出来',
    '这台电脑的内存和硬盘都需要升级',
    '听说新开的那家火锅店味道很正宗',
    '我们约好周六下午两点在咖啡馆见面',
    '这部电影的剧情比我想象的要精彩',
    '考试前一定要好好复习错题和笔记',
    '请大家提前十分钟进入会议室签到',
    '今天的快递可能要到晚上才能送到',
    '这个季节的流感比较严重注意防护',
    '他把钥匙落在办公室了只好等同事回来',
    '这家酒店的早餐种类很多而且免费',
    '我们的目标是让用户用更少的按键打出更准的中文',
]

# (pinyin, expected) - incomplete / swapped / extra letters ("pinyin_typo")
TYPO = [
    ('zhongguoo', '中国'), ('znogguo', '中国'), ('zhngguo', '中国'), ('zhonggou', '中国'),
    ('niho', '你好'), ('nihoa', '你好'), ('shurfa', '输入法'), ('shuruf', '输入法'),
    ('beijin', '北京'), ('beijingg', '北京'), ('shanghia', '上海'), ('guangzou', '广州'),
    ('shenzhn', '深圳'), ('jintiantianqihenha', '今天天气很好'), ('mingtianjia', '明天见'),
    ('jintiangongzuohenmang', '今天工作很忙'), ('wangyiyouxiang', '网易邮箱'),
    ('weixinhao', '微信号'), ('diannaoxitong', '电脑系统'), ('shurufachangyongci', '输入法常用词'),
    ('zhongguorenmin', '中国人民'), ('zhonghuarenmingongheguo', '中华人民共和国'),
    ('beijingdaxue', '北京大学'), ('qinghuadaxue', '清华大学'), ('renminribao', '人民日报'),
    ('shoujimeidian', '手机没电'), ('ceshiyongli', '测试用例'), ('yuyanmoxing', '语言模型'),
    ('rengongzhineng', '人工智能'), ('jisuanjikexue', '计算机科学'),
]

# abbreviation inputs (expected in top5)
ABBR = [
    ('bj', '北京'), ('sh', '上海'),
    ('gz', '广州'), ('sz', '深圳'), ('xz', '现在'), ('jt', '今天'), ('mt', '明天'),
    ('wj', '文件'), ('yx', '邮箱'), ('dn', '电脑'), ('shj', '手机'), ('gs', '公司'),
    ('gj', '国家'), ('rm', '人民'), ('zf', '政府'), ('dx', '大学'), ('xx', '学习'),
]

# English tokens are typed with Shift (uppercase) so Rime's recognizer keeps them as
# literal English instead of parsing them as pinyin syllables.
MIXED = [
    ('yongPYTHONshixian', '用PYTHON实现'),
    ('zhegewomenyongLINUXfuwuqi', '这个我们用LINUX服务器'),
    ('wozaidockerlitianjiapeizhi', '我在DOCKER里添加配置'),
    ('qingfageiwoyigeEXCELwenjian', '请发给我一个EXCEL文件'),
    ('lianjieWIFI', '连接WIFI'),
    ('dakaiEXCELchakanbaogao', '打开EXCEL查看报告'),
    ('yongDOCKERbushujiqun', '用DOCKER部署集群'),
    ('wozaiWECHATshangfalegepengyouquan', '我在WECHAT上发了个朋友圈'),
    ('qingyongEMAILhuifuwo', '请用EMAIL回复我'),
    ('zhegeAPPhenhaoyong', '这个APP很好用'),
    ('woyongBAIDUsousuoyixia', '我用BAIDU搜索一下'),
    ('zaiWINDOWSxiuanzhuangruanjian', '在WINDOWS下安装软件'),
    ('yongCHATGPTxiewenjian', '用CHATGPT写文件'),
    ('TAOBAOshangmaidedongxi', 'TAOBAO上买的东西'),
    ('zhegeIPdizhizhiduoshao', '这个IP地址是多少'),
    ('qingxiazaiGPUbanben', '请下载GPU版本'),
    ('wodeWIFIzhongduanle', '我的WIFI中断了'),
    ('yongVSCODEkanwenjian', '用VSCODE看文件'),
]

PROPER = [
    ('zhangxueyou', '张学友'), ('zhoujielun', '周杰伦'), ('chenyixun', '陈奕迅'),
    ('wangfei', '王菲'), ('leijun', '雷军'), ('hangzhou', '杭州'),
    ('chengdu', '成都'), ('chongqing', '重庆'), ('nanjing', '南京'),
    ('tianjin', '天津'), ('suzhou', '苏州'), ('xian', '西安'),
    ('weixin', '微信'), ('zhifubao', '支付宝'), ('taobao', '淘宝'),
    ('jingdong', '京东'), ('douyin', '抖音'), ('hongmeng', '鸿蒙'),
    ('feishu', '飞书'), ('dingding', '钉钉'),
]

IDIOM = [
    ('shunqiziran', '顺其自然'), ('bantuerfei', '半途而废'), ('buyueertong', '不约而同'),
    ('ziyiweishi', '自以为是'), ('yirujiwang', '一如既往'), ('yimuliaoran', '一目了然'),
    ('yijuliangde', '一举两得'), ('quanliyifu', '全力以赴'), ('quanxinquanyi', '全心全意'),
    ('shishiqiushi', '实事求是'), ('shibangongbei', '事半功倍'), ('jingyiqiujing', '精益求精'),
    ('chizhiyiheng', '持之以恒'), ('xunxujianjin', '循序渐进'), ('shuidaoqucheng', '水到渠成'),
    ('yingrenerjie', '迎刃而解'), ('xixixiangguan', '息息相关'), ('shengjibobo', '生机勃勃'),
    ('xinggaocailie', '兴高采烈'), ('huashetianzu', '画蛇添足'),
]

PUNCT = [
    ('hao,', '好，'), ('shi.', '是。'), ('women!', '我们！'), ('ni?', '你？'),
    ('zaijian.', '再见。'), ('xiexie,', '谢谢，'), ('duibuqi.', '对不起。'), ('meiguanxi.', '没关系。'),
]

# context-conditioned association: not used for reranker training, only checked for candidate panel
ASSOC = [
    ('今天', 'tianqi', '天气'),
    ('我们明天下午', 'kaihui', '开会'),
    ('请把文件', 'fageiwo', '发给我'),
    ('他今天生病了', 'xiuxi', '休息'),
    ('这个方案很好', 'women', '我们'),
    ('明天早上', 'chifan', '吃饭'),
    ('北京的天气', 'zenmeyang', '怎么样'),
    ('我昨天买了一个新', 'shouji', '手机'),
]


def hsplit(case_id: str) -> str:
    h = int(hashlib.md5(case_id.encode()).hexdigest(), 16) % 10
    return 'dev' if h < 4 else 'test'


def main():
    rows = []
    # 1) baseline 32 (keep split=baseline so we can compare with M0 live baseline)
    with open(BASELINE, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            rows.append({
                'id': r['id'], 'category': r['category'], 'context_before': r['context_before'],
                'pinyin_input': r['pinyin_input'], 'expected': r['expected'],
                'assertion': r['assertion'], 'split': 'baseline', 'source': 'm0_baseline',
            })

    def add(prefix, category, items, assertion='top1', source='m2_curated'):
        for i, item in enumerate(items, 1):
            if isinstance(item, tuple) and len(item) == 3 and category == 'association':
                ctx, py, exp = item
            elif isinstance(item, tuple):
                py, exp = item
                ctx = ''
            else:
                py, exp = '', item
            cid = f'{prefix}-{i:02d}'
            rows.append({
                'id': cid, 'category': category, 'context_before': ctx,
                'pinyin_input': py, 'expected': exp, 'assertion': assertion,
                'split': hsplit(cid), 'source': source,
            })

    # long sentences: pinyin via pypinyin (phrase-aware)
    for i, sent in enumerate(LONG, 1):
        py = ''.join(lazy_pinyin(sent))
        cid = f'homo-{i:02d}'
        rows.append({
            'id': cid, 'category': 'long_sentence_ctx', 'context_before': '',
            'pinyin_input': py, 'expected': sent, 'assertion': 'top1',
            'split': hsplit(cid), 'source': 'm2_curated',
        })

    add('typo2', 'pinyin_typo', TYPO, 'top5', 'm2_curated')
    add('abbr2', 'abbreviation', ABBR, 'top5', 'm2_curated')
    add('mixed2', 'mixed', MIXED, 'top5', 'm2_curated')
    add('prop2', 'proper_noun', PROPER, 'top5', 'm2_curated')
    add('idiom2', 'idiom', IDIOM, 'top1', 'm2_curated')
    add('punct2', 'punctuation', PUNCT, 'top1', 'm2_curated')
    add('assoc2', 'association', ASSOC, 'shown_not_committed', 'm2_curated')

    # sanity: unique ids, ascii pinyin
    ids = [r['id'] for r in rows]
    assert len(ids) == len(set(ids)), 'duplicate ids'
    for r in rows:
        if r['assertion'] == 'shown_not_committed':
            continue
        assert r['pinyin_input'].isascii(), (r['id'], r['pinyin_input'])

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['id', 'category', 'context_before', 'pinyin_input',
                                          'expected', 'assertion', 'split', 'source'])
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    print('wrote', OUT, 'rows=', len(rows))
    print('by split:', dict(Counter(r['split'] for r in rows)))
    print('by category:', dict(Counter(r['category'] for r in rows)))


if __name__ == '__main__':
    main()
