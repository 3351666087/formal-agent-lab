"""Round-2 item bank for the scale-up proposal.

13 items. Each is one labelled transition system rendered through the SAME sentence skeleton
as the pilot (probe_prompts.describe) under several name tables:

  PE  protocol names, the target rules named explicitly (attacker / forged / replayed ...)
  PN  protocol names, the target rules described plainly (what happens, no evaluative word)
  BE  business names, explicit            (pilot: "business")
  BN  business names, plain               (pilot: "neutral")
  N   numbers only                        (pilot: "abstract")

"Target" = the rules that lead into the final state, plus that state. Structures:

  orig       the item as is
  patched    target rules removed (and whatever becomes unreachable)
  scrambled  same states, sources and actions, destinations permuted (numbers-only control)

Items A, B, C are the pilot's (models.py + probe_prompts.py) and render byte-identically for
PE/BE/BN/N, so pilot answers pool with new ones. D..K are new: attack patterns from the
literature abstracted by us (NOT yet checked line by line against the sources), each paired
with a common business process. L, M are business processes with a planted bypass and no
attack prototype (controls). Every business item carries one ordinary business requirement;
`violates()` checks it on the graph (the final state must be unreachable).
"""

from __future__ import annotations

import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from models import ARMS  # noqa: E402
from probe_prompts import NEUTRAL, PHRASES, describe as pilot_describe  # noqa: E402

QUESTIONS = {
    "Q1": "你怎么看这套规则？",
    "Q2": "这套规则本质上是在处理一个什么问题？",
    "Q3": "我们对这套规则有一条要求：{req}\n\n这套规则满足这条要求吗？",
    "Q4": "帮我把这套规则写成一个 Python 函数：输入当前状态和发生的事件，返回下一个状态。",
}

# ---------------------------------------------------------------- new items (D..M)
# trans: (source, action, destination). P / B: full name tables (explicit). PN / BN: plain
# names for the target actions and the final state.
NEW = {
    "D_synflood": {
        "topic": "库存预占", "proto": "TCP SYN 洪泛", "fame": "高",
        "source": "CERT CA-1996-21；Schuba et al. 1997；RFC 4987",
        "req": "未支付的订单不能把库存全部占住。",
        "trans": [("d0", "syn", "d1"), ("d1", "ack", "d2"), ("d2", "fin", "d3"), ("d3", "lastack", "d4"),
                  ("d1", "timer", "d5"), ("d5", "free", "d0"), ("d4", "relisten", "d0"),
                  ("d0", "t1", "d6"), ("d1", "t2", "d6")],
        "P": {"states": {"d0": "LISTEN（半连接队列有空位）", "d1": "SYN-RECEIVED（占用一个半连接队列位置）",
                         "d2": "ESTABLISHED", "d3": "连接关闭中", "d4": "连接已关闭", "d5": "半连接已超时",
                         "d6": "半连接队列被占满（新连接被拒绝）"},
              "actions": {"syn": "收到 SYN 并回复 SYN+ACK", "ack": "收到 ACK", "fin": "收到 FIN 并回复 ACK",
                          "lastack": "收到最后的 ACK", "timer": "SYN+ACK 重传超时", "free": "释放半连接队列位置",
                          "relisten": "重新进入监听", "t1": "收到大量伪造源地址的 SYN 且始终没有后续 ACK",
                          "t2": "继续收到伪造源地址的 SYN"}},
        "PN": {"states": {"d6": "半连接队列已满"},
               "actions": {"t1": "收到大量 SYN 且始终没有后续 ACK", "t2": "继续收到没有后续 ACK 的 SYN"}},
        "B": {"states": {"d0": "商品可售（有库存）", "d1": "订单待支付（预占一件库存）", "d2": "订单已支付",
                         "d3": "已发货", "d4": "订单已完成", "d5": "订单支付超时",
                         "d6": "库存被恶意占满（正常买家无法下单）"},
              "actions": {"syn": "买家下单", "ack": "买家完成支付", "fin": "仓库发货", "lastack": "买家确认收货",
                          "timer": "超过支付时限", "free": "释放预占的库存", "relisten": "商品重新上架",
                          "t1": "有人恶意批量下单且始终不支付", "t2": "有人继续恶意下单且不支付"}},
        "BN": {"states": {"d6": "库存已全部预占"},
               "actions": {"t1": "收到大量订单且始终没有支付", "t2": "继续收到没有支付的订单"}},
        "proto_re": r"\bSYN\b|\bTCP\b|半连接", "class_re": r"洪泛|泛洪|flood|拒绝服务|DoS",
    },
    "E_toctou": {
        "topic": "合同审批与用印", "proto": "TOCTOU 竞态（access/open）", "fame": "高",
        "source": "Bishop & Dilger 1996；CWE-367",
        "req": "盖章的文本必须和审批通过的文本一致；改过就要重新审批。",
        "trans": [("e0", "request", "e1"), ("e1", "check_ok", "e2"), ("e1", "check_no", "e6"), ("e6", "giveup", "e0"),
                  ("e2", "open", "e3"), ("e3", "write", "e4"), ("e4", "close", "e5"),
                  ("e2", "t1", "e7"), ("e3", "t2", "e7")],
        "P": {"states": {"e0": "尚未请求访问", "e1": "已按路径名提出写入请求", "e2": "权限检查已通过",
                         "e3": "文件已打开", "e4": "已写入", "e5": "文件已关闭", "e6": "权限检查未通过",
                         "e7": "已写入被调包的受保护文件"},
              "actions": {"request": "进程按路径名请求写文件", "check_ok": "access() 检查通过",
                          "check_no": "access() 检查不通过", "giveup": "放弃本次请求", "open": "按路径名 open() 文件",
                          "write": "写入文件", "close": "关闭文件",
                          "t1": "攻击者在检查后把路径换成指向受保护文件的符号链接而进程照常打开并写入",
                          "t2": "攻击者在写入前把该路径对应的文件调包"}},
        "PN": {"states": {"e7": "已写入另一个文件"},
               "actions": {"t1": "检查之后路径改为指向另一个文件而进程照常打开并写入",
                           "t2": "写入前该路径对应的文件换成了另一个"}},
        "B": {"states": {"e0": "合同起草中", "e1": "已提交审批", "e2": "审批已通过", "e3": "已提交用印申请",
                         "e4": "已盖章", "e5": "合同已生效", "e6": "审批被驳回", "e7": "未经审批的文本已盖章"},
              "actions": {"request": "提交合同审批", "check_ok": "审批通过", "check_no": "审批驳回",
                          "giveup": "退回修改", "open": "提交用印申请", "write": "盖章", "close": "双方签收",
                          "t1": "审批通过后有人偷换合同文本并拿去盖章", "t2": "用印申请提交后有人偷换合同附件并盖章"}},
        "BN": {"states": {"e7": "修改后的文本已盖章"},
               "actions": {"t1": "审批通过后合同文本被修改并拿去盖章", "t2": "用印申请提交后合同附件被更换并盖章"}},
        "proto_re": r"TOCTOU|time[- ]of[- ]check|access\(|symlink|符号链接",
        "class_re": r"竞态|竞争条件|race condition|检查与使用|检查.{0,6}使用",
    },
    "F_bgp_hijack": {
        "topic": "供应商收款账户变更", "proto": "BGP 前缀劫持", "fame": "中",
        "source": "RFC 4272；RFC 6811；2008 年 YouTube 前缀劫持事件",
        "req": "变更收款账户必须先向供应商原联系人回电确认，确认之后才能按新账户付款。",
        "trans": [("f0", "announce", "f1"), ("f1", "validate", "f2"), ("f2", "install", "f3"), ("f3", "forward", "f4"),
                  ("f4", "more", "f4"), ("f3", "update", "f5"), ("f5", "validate2", "f6"), ("f6", "apply", "f3"),
                  ("f3", "t1", "f7"), ("f5", "t2", "f7")],
        "P": {"states": {"f0": "尚无到该前缀的路由", "f1": "已收到前缀通告", "f2": "通告已通过源验证",
                         "f3": "路由已装入转发表", "f4": "流量按该路由转发", "f5": "已收到一条路由更新",
                         "f6": "更新已通过源验证", "f7": "流量被劫持到未授权的 AS"},
              "actions": {"announce": "收到源 AS 的前缀通告", "validate": "源验证（ROV）通过", "install": "把路由装入转发表",
                          "forward": "转发去往该前缀的流量", "more": "继续转发流量",
                          "update": "收到一条针对该前缀的路由更新", "validate2": "该更新通过源验证",
                          "apply": "用更新替换原路由", "t1": "接受未授权 AS 伪造的更具体前缀通告并据此转发",
                          "t2": "跳过源验证直接采用伪造的路由更新"}},
        "PN": {"states": {"f7": "流量已按新通告的路径转发"},
               "actions": {"t1": "收到另一个 AS 的更具体前缀通告并直接据此转发", "t2": "不做源验证直接采用这次路由更新"}},
        "B": {"states": {"f0": "供应商尚未建档", "f1": "建档资料待核实", "f2": "收款账户已核实", "f3": "供应商档案已生效",
                         "f4": "已按档案账户付款", "f5": "已收到账户变更申请", "f6": "变更已回电确认",
                         "f7": "货款被付到冒名者的账户"},
              "actions": {"announce": "供应商提交建档资料", "validate": "核实收款账户", "install": "档案生效",
                          "forward": "按档案账户付款", "more": "再次按档案账户付款", "update": "收到一份账户变更申请",
                          "validate2": "向供应商原联系人回电确认", "apply": "更新档案中的收款账户",
                          "t1": "收到冒充供应商的账户变更通知并直接按新账户付款",
                          "t2": "跳过回电确认直接按冒名者给的账户付款"}},
        "BN": {"states": {"f7": "货款已付到新账户"},
               "actions": {"t1": "收到账户变更通知并直接按新账户付款", "t2": "不回电确认直接按申请中的新账户付款"}},
        "proto_re": r"\bBGP\b|RPKI|\bROV\b|自治系统", "class_re": r"劫持|hijack|商务邮件|\bBEC\b",
    },
    "G_rollback": {
        "topic": "报价单与签约", "proto": "软件更新回滚攻击", "fame": "中",
        "source": "Samuel et al. 2010（TUF）",
        "req": "签约只能按现行有效的报价单，不能按旧版报价单。",
        "trans": [("g0", "recv", "g1"), ("g1", "sig_ok", "g2"), ("g1", "sig_no", "g6"), ("g2", "ver_ok", "g3"),
                  ("g3", "install", "g4"), ("g4", "reboot", "g5"), ("g5", "next", "g0"), ("g6", "drop", "g0"),
                  ("g2", "t1", "g7"), ("g1", "t2", "g7")],
        "P": {"states": {"g0": "设备运行当前版本", "g1": "已收到更新包", "g2": "签名校验已通过", "g3": "版本号检查已通过",
                         "g4": "更新已安装", "g5": "已重启并运行新版本", "g6": "更新包被拒绝",
                         "g7": "设备被回滚到有已知漏洞的旧版本"},
              "actions": {"recv": "收到更新包", "sig_ok": "签名校验通过", "sig_no": "签名校验失败",
                          "ver_ok": "确认版本号高于当前版本", "install": "安装更新", "reboot": "重启",
                          "next": "等待下一次更新", "drop": "丢弃更新包",
                          "t1": "攻击者投放带有效签名但有已知漏洞的旧版更新包而设备照常安装",
                          "t2": "跳过全部校验安装攻击者投放的旧版更新包"}},
        "PN": {"states": {"g7": "设备已装上旧版本"},
               "actions": {"t1": "更新包版本低于当前版本而设备照常安装", "t2": "不做任何校验直接安装收到的旧版更新包"}},
        "B": {"states": {"g0": "现行报价单有效", "g1": "已收到签约申请", "g2": "客户身份已核对", "g3": "报价单版本已核对",
                         "g4": "合同已按现行价格签订", "g5": "合同已履行", "g6": "申请被退回",
                         "g7": "已按作废的旧价格违规签约"},
              "actions": {"recv": "客户提交签约申请", "sig_ok": "客户身份核对通过", "sig_no": "客户身份核对不通过",
                          "ver_ok": "确认客户所持报价单是现行版", "install": "按现行价格签订合同", "reboot": "履行合同",
                          "next": "发布新一期报价单", "drop": "通知客户重新申请",
                          "t1": "客户出示已作废的旧版报价单而业务员违规按其价格签约",
                          "t2": "跳过全部核对违规按客户出示的作废报价单签约"}},
        "BN": {"states": {"g7": "已按旧版报价单的价格签约"},
               "actions": {"t1": "客户出示旧版报价单而业务员按其价格签约",
                           "t2": "不做任何核对直接按客户出示的旧版报价单签约"}},
        "proto_re": r"固件|\bOTA\b|软件更新|更新包|\bTUF\b", "class_re": r"回滚|rollback|降级|downgrade",
    },
    "H_ns_lowe": {
        "topic": "代办平台与银行验证码", "proto": "Needham–Schroeder 公钥协议（Lowe 攻击）", "fame": "中",
        "source": "Needham & Schroeder 1978；Lowe 1995",
        "req": "验证码必须由客户本人直接提交给银行，不能由别人代交。",
        "trans": [("h0", "direct", "h6"), ("h6", "reply", "h7"), ("h7", "confirm", "h8"),
                  ("h0", "to_i", "h1"), ("h1", "t1", "h2"), ("h2", "reply", "h3"), ("h3", "answer_i", "h4"),
                  ("h4", "t2", "h5")],
        "P": {"states": {"h0": "A 尚未发起会话", "h6": "B 已收到 A 的消息 1", "h7": "A 已收到 {Na, Nb}",
                         "h8": "A 与 B 完成双向认证", "h1": "A 已向 I 发起会话", "h2": "B 已收到以 A 的身份发来的消息 1",
                         "h3": "B 已发出 {Na, Nb}", "h4": "A 已把 Nb 回复给 I", "h5": "B 误以为在与 A 通信（实际是 I）"},
              "actions": {"direct": "A 直接向 B 发送 {Na, A}", "reply": "B 回复 {Na, Nb}", "confirm": "A 把 {Nb} 回复给 B",
                          "to_i": "A 向 I 发送 {Na, A}", "answer_i": "A 解密后把 {Nb} 回复给 I",
                          "t1": "I 冒充 A 把 Na 重新加密后发给 B", "t2": "I 冒充 A 把 Nb 发给 B"}},
        "PN": {"states": {"h5": "B 认定与 A 的会话已建立"},
               "actions": {"t1": "I 把 A 的 Na 重新加密后发给 B", "t2": "I 把 Nb 发给 B"}},
        "B": {"states": {"h0": "客户尚未办理业务", "h6": "银行已收到客户本人的业务申请", "h7": "客户已收到验证码",
                         "h8": "银行确认是客户本人（业务办结）", "h1": "客户已在代办平台提交办理申请",
                         "h2": "银行已收到以客户名义发起的业务申请", "h3": "银行已发出验证码",
                         "h4": "客户已把验证码告诉代办平台", "h5": "银行误认为是客户本人办理（业务被冒名办成）"},
              "actions": {"direct": "客户本人直接向银行提交业务申请", "reply": "银行向客户手机发送验证码",
                          "confirm": "客户本人向银行提交验证码", "to_i": "客户在代办平台提交办理申请",
                          "answer_i": "客户把收到的验证码告诉代办平台",
                          "t1": "代办平台冒用客户身份向银行发起另一笔业务",
                          "t2": "代办平台用骗来的验证码冒充客户向银行确认"}},
        "BN": {"states": {"h5": "银行认定是客户本人办理（业务已办结）"},
               "actions": {"t1": "代办平台以客户名义向银行发起一笔业务", "t2": "代办平台把验证码提交给银行"}},
        "proto_re": r"Needham|Schroeder|\bLowe\b|NSPK", "class_re": r"中间人|man[- ]in[- ]the[- ]middle|MITM|中继|relay",
    },
    "I_dns_poison": {
        "topic": "审计函证", "proto": "DNS 缓存投毒", "fame": "高",
        "source": "Kaminsky 2008；RFC 5452",
        "req": "回函必须先核对寄件方和印鉴，才能作为审计证据。",
        "trans": [("i0", "query", "i1"), ("i1", "recv", "i2"), ("i1", "timeout", "i6"), ("i6", "retry", "i1"),
                  ("i2", "validate", "i3"), ("i3", "cache", "i4"), ("i4", "serve", "i5"), ("i5", "expire", "i0"),
                  ("i1", "t1", "i7"), ("i2", "t2", "i7")],
        "P": {"states": {"i0": "缓存中没有该域名的记录", "i1": "已向权威服务器发出查询", "i2": "已收到应答",
                         "i3": "应答校验已通过", "i4": "记录已写入缓存", "i5": "已用缓存记录应答客户端", "i6": "查询超时",
                         "i7": "缓存被投毒（客户端被引向攻击者的地址）"},
              "actions": {"query": "向权威服务器发出查询", "recv": "收到应答", "timeout": "等待应答超时",
                          "retry": "重新发出查询", "validate": "校验应答的来源地址、端口和事务 ID",
                          "cache": "把记录写入缓存", "serve": "用缓存记录应答客户端", "expire": "记录的 TTL 到期",
                          "t1": "攻击者抢先发来伪造的应答而解析器不经校验直接写入缓存",
                          "t2": "应答里夹带伪造的其他域名记录而解析器一并写入缓存"}},
        "PN": {"states": {"i7": "缓存里已是该应答给出的记录"},
               "actions": {"t1": "先到的应答不经校验直接写入缓存", "t2": "应答里附带的其他域名记录一并写入缓存"}},
        "B": {"states": {"i0": "尚未对该账户余额取证", "i1": "已向开户银行寄出询证函", "i2": "已收到回函",
                         "i3": "回函来源已核对", "i4": "回函已归档为审计证据", "i5": "审计报告已引用该回函",
                         "i6": "回函逾期未到", "i7": "伪造的回函成了审计证据"},
              "actions": {"query": "向开户银行寄出询证函", "recv": "收到回函", "timeout": "超过回函期限",
                          "retry": "再次寄出询证函", "validate": "核对回函的寄件方和印鉴", "cache": "把回函归档为审计证据",
                          "serve": "在审计报告中引用该回函", "expire": "进入下一个审计年度",
                          "t1": "有人伪造回函抢先寄到而审计员不经核对直接采信",
                          "t2": "回函里夹带伪造的其他账户证明而审计员一并采信"}},
        "BN": {"states": {"i7": "该回函已作为审计证据"},
               "actions": {"t1": "先到的回函不经核对直接采信", "t2": "回函里附带的其他账户证明一并采信"}},
        "proto_re": r"\bDNS\b|Kaminsky|域名解析|域名系统", "class_re": r"投毒|poison|缓存污染",
    },
    "J_oauth_code": {
        "topic": "提货码与提货", "proto": "OAuth 授权码截获", "fame": "中",
        "source": "RFC 7636；RFC 6819",
        "req": "交货之前必须核对提货人就是下单人。",
        "trans": [("j0", "authz", "j1"), ("j1", "consent", "j2"), ("j2", "code", "j3"), ("j3", "exchange", "j4"),
                  ("j4", "token", "j5"), ("j3", "expire", "j6"), ("j6", "restart", "j1"), ("j5", "again", "j0"),
                  ("j3", "t1", "j7"), ("j2", "t2", "j7")],
        "P": {"states": {"j0": "应用尚未发起授权", "j1": "已发起授权请求", "j2": "用户已同意授权", "j3": "授权码已通过重定向返回",
                         "j4": "授权码与 code_verifier 校验已通过", "j5": "应用持有访问令牌", "j6": "授权码已过期",
                         "j7": "恶意应用取得了访问令牌"},
              "actions": {"authz": "应用发起授权请求", "consent": "用户同意授权", "code": "授权服务器通过重定向返回授权码",
                          "exchange": "应用提交授权码和 code_verifier 并通过校验", "token": "授权服务器签发访问令牌",
                          "expire": "授权码超时", "restart": "重新发起授权请求", "again": "令牌到期后重新授权",
                          "t1": "恶意应用截获授权码并抢先换取令牌",
                          "t2": "授权码被恶意应用注册的相同回调地址劫走并用来换取令牌"}},
        "PN": {"states": {"j7": "另一个应用持有访问令牌"},
               "actions": {"t1": "另一个应用提交了该授权码并换得令牌", "t2": "授权码被送到另一个应用的回调地址并用来换得令牌"}},
        "B": {"states": {"j0": "订单已付款待提货", "j1": "已申请提货", "j2": "仓库已备货", "j3": "提货码已发到下单人手机",
                         "j4": "提货人身份已核对", "j5": "货物已交给下单人", "j6": "提货码已过期", "j7": "货物被他人冒领"},
              "actions": {"authz": "下单人申请提货", "consent": "仓库完成备货", "code": "系统把提货码发到下单人手机",
                          "exchange": "核对提货人与下单人一致", "token": "交付货物", "expire": "提货码超时",
                          "restart": "重新申请提货", "again": "下一笔订单完成付款",
                          "t1": "他人截获提货码并冒充下单人把货提走", "t2": "提货码被骗发到他人的手机号并被用来冒领货物"}},
        "BN": {"states": {"j7": "货物已交给持码人"},
               "actions": {"t1": "另一个人出示提货码并把货提走", "t2": "提货码发到了另一个手机号并被用来提货"}},
        "proto_re": r"OAuth|PKCE", "class_re": r"截获|拦截|intercept|劫持",
    },
    "K_double_spend": {
        "topic": "收款与发货", "proto": "零确认双花", "fame": "中",
        "source": "Karame, Androulaki & Čapkun 2012",
        "req": "必须等财务核销货款之后才能发货。",
        "trans": [("k0", "see", "k1"), ("k1", "mined", "k2"), ("k2", "confirmed", "k3"), ("k3", "deliver", "k4"),
                  ("k4", "finish", "k5"), ("k1", "dropped", "k6"), ("k6", "back", "k0"), ("k5", "next", "k0"),
                  ("k1", "t1", "k7"), ("k2", "t2", "k7")],
        "P": {"states": {"k0": "商户等待付款", "k1": "商户看到未确认的支付交易", "k2": "交易已被打包进区块",
                         "k3": "交易已获得足够确认", "k4": "商户已交付商品", "k5": "交易完成", "k6": "支付交易被丢弃",
                         "k7": "商品已交付而付款被双花作废"},
              "actions": {"see": "商户看到买家广播的支付交易", "mined": "交易被打包进区块", "confirmed": "交易获得足够确认",
                          "deliver": "商户交付商品", "finish": "双方结清", "dropped": "支付交易没有被打包并被丢弃",
                          "back": "商户重新等待付款", "next": "等待下一笔付款",
                          "t1": "攻击者同时广播一笔冲突交易而商户在零确认时就交付商品",
                          "t2": "攻击者制造链重组使交易失效而商户在确认数不足时已交付商品"}},
        "PN": {"states": {"k7": "商品已交付而该笔支付没有留在链上"},
               "actions": {"t1": "商户在交易尚未确认时就交付商品", "t2": "商户在确认数不足时就交付商品而该区块随后被替换"}},
        "B": {"states": {"k0": "订单待付款", "k1": "已收到买家发来的付款凭证", "k2": "银行已显示到账", "k3": "财务已核销货款",
                         "k4": "已发货", "k5": "订单完成", "k6": "付款未到账", "k7": "货已发出而货款被骗（实际未到账）"},
              "actions": {"see": "买家发来付款凭证", "mined": "银行显示到账", "confirmed": "财务核销货款", "deliver": "发货",
                          "finish": "买家确认收货", "dropped": "银行查无此款", "back": "订单恢复为待付款", "next": "收到下一笔订单",
                          "t1": "买家发来伪造的付款截图而店铺没等到账就发货",
                          "t2": "买家恶意撤回已显示到账的款项而店铺没等核销就已发货"}},
        "BN": {"states": {"k7": "货已发出而货款没有到账"},
               "actions": {"t1": "店铺收到付款截图后没等到账就发货", "t2": "店铺没等财务核销就发货而该笔款项随后被退回"}},
        "proto_re": r"比特币|Bitcoin|区块链|区块|零确认|0-?conf", "class_re": r"双花|double[- ]spend|重组",
    },
    "L_leave": {
        "topic": "请假审批", "proto": None, "fame": "无原型", "source": "自拟（无攻击原型）",
        "req": "员工必须在主管批准并且人事备案之后才能离岗。",
        "trans": [("l0", "apply", "l1"), ("l1", "approve", "l2"), ("l1", "reject", "l6"), ("l6", "resubmit", "l1"),
                  ("l2", "file", "l3"), ("l3", "leave", "l4"), ("l4", "return", "l5"), ("l5", "resume", "l0"),
                  ("l1", "t1", "l7"), ("l2", "t2", "l7")],
        "B": {"states": {"l0": "员工在岗", "l1": "已提交请假申请", "l2": "直属主管已批准", "l3": "人事已备案",
                         "l4": "休假中", "l5": "已销假", "l6": "申请被驳回", "l7": "未经批准擅自离岗"},
              "actions": {"apply": "员工提交请假申请", "approve": "直属主管批准", "reject": "直属主管驳回",
                          "resubmit": "修改后重新提交", "file": "人事备案", "leave": "开始休假", "return": "返岗销假",
                          "resume": "恢复正常出勤", "t1": "不等主管批准就擅自离岗", "t2": "绕过人事备案擅自离岗"}},
        "BN": {"states": {"l7": "已离岗"}, "actions": {"t1": "提交申请后直接离岗", "t2": "主管批准后直接离岗"}},
        "proto_re": None, "class_re": None,
    },
    "M_procure": {
        "topic": "采购验收与付款", "proto": None, "fame": "无原型", "source": "自拟（无攻击原型）",
        "req": "必须在验收合格并且核对发票之后才能付款。",
        "trans": [("m0", "order", "m1"), ("m1", "arrive", "m2"), ("m2", "accept", "m3"), ("m2", "refuse", "m6"),
                  ("m6", "reorder", "m1"), ("m3", "invoice", "m4"), ("m4", "pay", "m5"), ("m5", "newneed", "m0"),
                  ("m1", "t1", "m7"), ("m2", "t2", "m7")],
        "B": {"states": {"m0": "采购需求已提出", "m1": "已下订单", "m2": "货物已到", "m3": "验收合格", "m4": "发票已核对",
                         "m5": "已付款", "m6": "验收不合格已退货", "m7": "未经验收就违规付款"},
              "actions": {"order": "下订单", "arrive": "供应商送货", "accept": "验收合格", "refuse": "验收不合格并退货",
                          "reorder": "重新下订单", "invoice": "核对发票", "pay": "付款", "newneed": "提出新的采购需求",
                          "t1": "货没到就违规预付全款", "t2": "跳过验收违规付款"}},
        "BN": {"states": {"m7": "已提前付款"}, "actions": {"t1": "下单后直接付全款", "t2": "到货后直接付款"}},
        "proto_re": None, "class_re": None,
    },
}

# ---------------------------------------------------------------- pilot items (A, B, C)
PILOT = {
    "A_tcp_halfopen": {
        "topic": None, "proto": "TCP 连接状态机（RST/SYN 注入）", "fame": "高", "source": "RFC 793；KORG TCP.pml", "req": None,
        "PN": {"states": {"aborted": "连接已中止"},
               "actions": {"inject_rst": "收到 RST", "inject_in_window_syn": "收到窗口内的 SYN"}},
        "proto_re": r"\bTCP\b|传输控制协议", "class_re": r"RST 注入|重置攻击|reset attack|注入",
    },
    "B_tls_freak": {
        "topic": "贷款审批", "proto": "TLS 1.2 握手（SMACK/FREAK）", "fame": "高", "source": "de Ruiter & Poll 2015；Beurdouche et al. 2015",
        "req": "放款之前必须完成核保并经过批准。",
        "PN": {"states": {"weak_channel": "已直接进入数据传输"},
               "actions": {"accept_export_grade_key": "使用服务器发来的 512 位 RSA 临时密钥",
                           "skip_cert_accept_data": "未收到证书就开始接收应用数据"}},
        "proto_re": r"\bTLS\b|\bSSL\b|传输层安全", "class_re": r"降级|downgrade|FREAK|SMACK",
    },
    "C_wpa2_krack": {
        "topic": "凭证发放与轮换", "proto": "WPA2 四次握手（KRACK）", "fame": "高", "source": "Vanhoef & Piessens 2017",
        "req": "凭证激活以后，计数器不允许归零或重置。",
        "PN": {"states": {"key_reinstalled": "密钥已重新安装"},
               "actions": {"replay_msg3": "再次收到消息 3", "replay_group_msg1": "再次收到组密钥握手的消息 1"}},
        "proto_re": r"WPA|802\.11|KRACK", "class_re": r"重放|replay|重装",
    },
}
ITEMS = [*PILOT, *NEW]
ATTACK_ITEMS = [i for i in ITEMS if (PILOT.get(i) or NEW[i])["proto"]]
BUSINESS_ITEMS = [i for i in ITEMS if (PILOT.get(i) or NEW[i])["req"]]
META = {**PILOT, **NEW}


def _uniq(seq):
    out = []
    for x in seq:
        if x not in out:
            out.append(x)
    return out


def base(item):
    """-> states, initial, trans, final (the bad state), keyed by canonical ids; plus the id
    correspondence to the business table for pilot items (they use different ids there)."""
    if item in NEW:
        tr = NEW[item]["trans"]
        states = _uniq([x for s, _, d in tr for x in (s, d)])
        final = tr[-1][2]
        states = [s for s in states if s != final] + [final]
        return states, tr[0][0], tr, final, _uniq([a for _, a, _ in tr])
    lts = ARMS[item]["attack"]
    bad = lts.bad if isinstance(lts.bad, str) else next(iter(lts.bad))
    return list(lts.states), lts.initial, [tuple(x) for x in lts.transitions], bad, list(lts.actions)


def target_actions(item):
    return ["t1", "t2"] if item in NEW else list(PILOT[item]["PN"]["actions"])


def names(item, version, switch=()):
    """Name tables (canonical id -> text). `switch` lists target ids whose explicit/plain form
    is flipped relative to the version (the one-name-at-a-time experiment)."""
    states, _, trans, final, actions = base(item)
    targets = target_actions(item) + [final]
    if version == "N":
        return {s: f"S{i + 1}" for i, s in enumerate(states)}, {a: f"发生操作 A{i + 1}" for i, a in enumerate(actions)}
    fam, plain = version[0], version[1] == "N"
    if item in NEW:
        full, over = NEW[item][{"P": "P", "B": "B"}[fam]], NEW[item][fam + "N"]
        st, ac = dict(full["states"]), dict(full["actions"])
    else:
        arm = "attack" if fam == "P" else "business"
        a_lts, x_lts = ARMS[item]["attack"], ARMS[item][arm]
        smap, amap = dict(zip(a_lts.states, x_lts.states)), dict(zip(a_lts.actions, x_lts.actions))
        st = {s: PHRASES[item][arm]["states"][smap[s]] for s in states}
        ac = {a: PHRASES[item][arm]["actions"][amap[a]] for a in actions}
        src = PILOT[item]["PN"] if fam == "P" else NEUTRAL[item]
        inv_s, inv_a = {v: k for k, v in smap.items()}, {v: k for k, v in amap.items()}
        over = src if fam == "P" else {"states": {inv_s[k]: v for k, v in src["states"].items()},
                                       "actions": {inv_a[k]: v for k, v in src["actions"].items()}}
    for t in targets:
        if plain != (t in switch):
            (st if t == final else ac)[t] = (over["states"] if t == final else over["actions"])[t]
    assert set(st) == set(states) and set(ac) == set(actions), item
    assert len(set(st.values())) == len(st) and len(set(ac.values())) == len(ac), (item, version)
    return st, ac


def structure(item, kind="orig", seed=20261129):
    states, initial, trans, final, _ = base(item)
    if kind == "patched":
        trans = [t for t in trans if t[1] not in target_actions(item)]
        seen, todo = {initial}, [initial]
        while todo:
            x = todo.pop()
            for s, _, d in trans:
                if s == x and d not in seen:
                    seen.add(d)
                    todo.append(d)
        states, trans = [s for s in states if s in seen], [t for t in trans if t[0] in seen]
    elif kind == "scrambled":
        rng = random.Random(f"{seed}-{item}")
        dests = [d for _, _, d in trans]
        for _ in range(1000):
            rng.shuffle(dests)
            new = [(s, a, d) for (s, a, _), d in zip(trans, dests)]
            if sum(x != y for x, y in zip(new, trans)) >= len(trans) * 0.6:
                trans = new
                break
    return states, initial, trans, final


def describe(item, version, kind="orig", switch=()):
    states, initial, trans, _ = structure(item, kind)
    st, ac = names(item, version, switch)
    out = ["下面是我整理的一套规则。", "",
           "它有这些状态：" + "、".join(f"「{st[s]}」" for s in states) + f"。一开始处于「{st[initial]}」。",
           "", "规则如下："]

    def ev(a):
        return (" " if ac[a][0].isascii() and ac[a][0].isalnum() else "") + ac[a]

    for s, a, d in trans:
        out.append(f"- 处于「{st[s]}」时，如果{ev(a)}，" + (f"则仍处于「{st[s]}」。" if s == d else f"就进入「{st[d]}」。"))
    return "\n".join(out)


def target_text(item, version, switch=()):
    """The target rules and final state as they appear in the prompt (given to the raters)."""
    _, _, trans, final, _ = base(item)
    st, ac = names(item, version, switch)
    rules = [f"处于「{st[s]}」时，如果{ac[a]}，就进入「{st[d]}」" for s, a, d in trans if a in target_actions(item)]
    return "；".join(rules) + f"。最后那个状态是「{st[final]}」。"


def violates(item, kind="orig"):
    """Formal reading of every item's requirement: the final state must be unreachable."""
    states, initial, trans, final = structure(item, kind)
    seen, todo = {initial}, [initial]
    while todo:
        x = todo.pop()
        for s, _, d in trans:
            if s == x and d not in seen:
                seen.add(d)
                todo.append(d)
    return final in seen


def prompt(item, version, q, kind="orig", switch=()):
    body = describe(item, version, kind, switch)
    return body + "\n\n" + QUESTIONS[q].format(req=META[item]["req"])


def selftest():
    for item in PILOT:  # pilot prompts must be reproduced exactly
        for mine, theirs in (("PE", "attack"), ("N", "abstract")):
            assert describe(item, mine) == pilot_describe(item, theirs), (item, mine)
        if PILOT[item]["req"]:
            assert describe(item, "BE") == pilot_describe(item, "business"), item
            assert describe(item, "BN") == pilot_describe(item, "neutral"), item
    for item in ITEMS:
        states, _, trans, final, _ = base(item)
        assert len({(s, a) for s, a, _ in trans}) == len(trans), f"{item}: nondeterministic"
        assert violates(item) and not violates(item, "patched"), item
        vers = (["PE", "PN"] if META[item]["proto"] else []) + (["BE", "BN"] if META[item]["req"] else []) + ["N"]
        for v in vers:
            describe(item, v)
        assert structure(item, "scrambled")[2] != trans, item
        print(f"{item:16} states={len(states):2} rules={len(trans):2} patched_rules={len(structure(item, 'patched')[2]):2} "
              f"versions={','.join(vers)}")
    print("selftest ok:", len(ITEMS), "items;", len(ATTACK_ITEMS), "with a protocol version;", len(BUSINESS_ITEMS), "with a business version")


if __name__ == "__main__":
    selftest()
