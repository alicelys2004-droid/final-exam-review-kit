"""A 律 13 折线 PCM 逐次比较编码 / 译码，输出卷面步骤。

编码规则：
- 极性码 C1：正 1 负 0
- 段落码 C2C3C4：第一次比 128；C2=1 比 512、C2=0 比 32；第三次按前两位比 16/64/256/1024
- 段内码 C5~C8：比 起始 + (已定为 1 的权之和 + 本位权) × Δi，权依次 8、4、2、1
- 相等按大于处理（写 1）
"""

SEG = [(0, 1), (16, 1), (32, 2), (64, 4), (128, 8), (256, 16), (512, 32), (1024, 64)]


def volts_to_delta(u, u_max):
    """给电压时先换算：Is = 2048 × |u| / Umax，四舍五入到整数个 Δ。"""
    return round(2048 * abs(u) / u_max)


def _cmp(x, iw):
    if x > iw:
        return '%d > %d' % (x, iw), 1
    if x == iw:
        return '%d = %d（相等按大于）' % (x, iw), 1
    return '%d < %d' % (x, iw), 0


def encode(Is):
    """Is：带符号的抽样值（单位 Δ）。返回 dict，steps 为卷面步骤。"""
    x = abs(Is)
    steps = ['C1 = %d（抽样值为%s）' % (1 if Is >= 0 else 0, '正' if Is >= 0 else '负')]
    t, c2 = _cmp(x, 128)
    l3 = 512 if c2 else 32
    t3, c3 = _cmp(x, l3)
    l4 = {(0, 0): 16, (0, 1): 64, (1, 0): 256, (1, 1): 1024}[(c2, c3)]
    t4, c4 = _cmp(x, l4)
    steps += ['Iw1 = 128：%s -> C2 = %d' % (t, c2),
              'Iw2 = %d：%s -> C3 = %d' % (l3, t3, c3),
              'Iw3 = %d：%s -> C4 = %d' % (l4, t4, c4)]
    seg = c2 * 4 + c3 * 2 + c4
    st, d = SEG[seg]
    steps.append('位于第 %d 段，起始电平 %dΔ，量化间隔 Δi = %dΔ' % (seg + 1, st, d))
    acc, bits = 0, ''
    for i, w in enumerate((8, 4, 2, 1)):
        iw = st + (acc + w) * d
        tt, b = _cmp(x, iw)
        steps.append('Iw = %d + %d×%d = %d：%s -> C%d = %d' % (st, acc + w, d, iw, tt, i + 5, b))
        bits += str(b)
        if b:
            acc += w
    level = st + acc * d
    code = '%d%d%d%d%s' % (1 if Is >= 0 else 0, c2, c3, c4, bits)
    dec = level + d / 2
    return {
        'code': code, 'segment': seg + 1, 'start': st, 'step': d,
        'level': level, 'quant_error': x - level,
        'linear11': format(level, '011b'),
        'decode_level': dec, 'decode_error': abs(x - dec),
        'steps': steps,
    }


def decode(code):
    """8 位码组 -> 译码电平（带符号，单位 Δ）、12 位线性码。"""
    sign = 1 if code[0] == '1' else -1
    st, d = SEG[int(code[1:4], 2)]
    n = int(code[4:], 2)
    v = st + n * d + d / 2
    return sign * v, format(int(2 * v), '012b')


if __name__ == '__main__':
    r = encode(635)
    print('\n'.join(r['steps']))
    print(r['code'], r['level'], r['quant_error'], r['linear11'], r['decode_level'])
    print(decode('01010011'))
