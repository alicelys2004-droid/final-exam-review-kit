"""生成 README 用的演示图：调用 tools/ 里的工具，把逐步解题过程排成网页，再用 Chrome 截图。
运行：python examples/make_demo.py
"""
import html
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from gf2_code import G_from_H, correct, cyclic_encode, syndrome  # noqa: E402
from pcm_alaw import encode  # noqa: E402

CSS = '''
body{font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif;margin:0;padding:22px;background:#fff;width:860px}
h2{background:#1f5fa8;color:#fff;padding:6px 14px;border-radius:6px;font-size:19px;margin:0 0 10px}
table{border-collapse:collapse;width:100%;font-size:14.5px}
th{background:#dce8f5;padding:6px;border:1px solid #9bb5d6}
td{border:1px solid #9bb5d6;padding:5px 8px;vertical-align:top}
td.k{background:#eef4fb;font-weight:bold;width:110px;text-align:center}
.ans{margin-top:10px;background:#eaf7ee;border:1.5px solid #2e9e5b;border-radius:5px;padding:6px 12px;font-size:15px}
pre{font-family:"DejaVu Sans Mono",monospace;background:#f7f7f7;border:1px solid #ddd;border-radius:4px;padding:6px 10px;margin:4px 0;font-size:14px}
b.r{color:#c0392b}
'''


def page(title, body):
    return '<!DOCTYPE html><html><head><meta charset="utf-8"><style>%s</style></head><body><h2>%s</h2>%s</body></html>' % (
        CSS, title, body)


def shot(html_text, name, height):
    hp = os.path.join(ROOT, 'docs', name + '.html')
    png = os.path.join(ROOT, 'docs', name + '.png')
    with open(hp, 'w', encoding='utf-8') as f:
        f.write(html_text)
    subprocess.run(['google-chrome', '--headless', '--no-sandbox', '--disable-gpu', '--hide-scrollbars',
                    '--window-size=904,%d' % height, '--screenshot=' + png, 'file://' + hp],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove(hp)


def demo_pcm():
    r = encode(635)
    labels = ['极性码', '段落码', '段落码', '段落码', '定段', '段内码', '段内码', '段内码', '段内码']
    rows = ''.join('<tr><td class="k">%s</td><td>%s</td></tr>' % (l, html.escape(s)) for l, s in zip(labels, r['steps']))
    body = ('<table><tr><th>步骤</th><th>卷面上这样写（由 tools/pcm_alaw.py 自动生成）</th></tr>%s</table>'
            '<div class="ans">码组 <b class="r">%s</b>；编码电平 %dΔ；量化误差 %dΔ；11 位线性码 %s；译码电平 %gΔ</div>'
            % (rows, r['code'], r['level'], r['quant_error'], r['linear11'], r['decode_level']))
    shot(page('A 律 13 折线 PCM 编码：+635Δ 逐次比较', body), 'demo_pcm', 462)


def demo_code():
    H = ['1110100', '1101010', '1011001']
    G = G_from_H(H)
    S, lines = syndrome('1011011', H)
    _, pos, fixed = correct('1011011', H)
    code, rem, div = cyclic_encode('0011', '1011')
    body = ('<table><tr><th>步骤</th><th>卷面上这样写（由 tools/gf2_code.py 自动生成）</th></tr>'
            '<tr><td class="k">H → G</td><td>G = [%s]</td></tr>'
            '<tr><td class="k">算校正子</td><td>%s<br>→ S = <b class="r">%s</b></td></tr>'
            '<tr><td class="k">纠错</td><td>S 与 H 第 %d 列相同 → 第 %d 位错，纠正为 <b class="r">%s</b></td></tr>'
            '<tr><td class="k">循环码编码</td><td>m = 0011，g = 1011，补 3 个 0 后模 2 除：<pre>%s</pre>'
            '余式 %s，码组 <b class="r">%s</b></td></tr></table>'
            % ('；'.join(G), '<br>'.join(html.escape(x) for x in lines), S, pos, pos, fixed,
               html.escape('\n'.join(div)), rem, code))
    shot(page('线性分组码／循环码：校正子纠错与循环码编码', body), 'demo_code', 442)


if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'docs'), exist_ok=True)
    demo_pcm()
    demo_code()
    print('docs/demo_pcm.png, docs/demo_code.png')
