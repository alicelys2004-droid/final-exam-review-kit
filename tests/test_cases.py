"""用《通信原理》（樊昌信 第 7 版）课后习题和补充习题的已知结果做回归测试。
只记录题目参数和结果数字，不包含题目原文。运行：python -m pytest tests
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))

from gf2_code import (G_from_H, H_from_G, codewords, correct, cyclic_encode, cyclic_G,
                      d_min, g_from_codeword, mod2_divide, to_systematic)
from pcm_alaw import decode, encode, volts_to_delta


# ---------- PCM 编码 ----------
PCM_CASES = [  # (Is, 码组, 编码电平, 11 位码)
    (635, '11100011', 608, '01001100000'),     # 10-10
    (-95, '00110111', 92, '00001011100'),      # 10-12
    (112, '10111100', 112, '00001110000'),     # 10-18（相等按大于）
    (-1688, '01111010', 1664, '11010000000'),  # 补充 13
    (410, '11011001', 400, '00110010000'),     # 补充 14
    (737, '11100111', 736, '01011100000'),     # 补充 15
    (1270, '11110011', 1216, '10011000000'),   # 补充 16
]


def test_pcm_encode():
    for Is, code, level, lin in PCM_CASES:
        r = encode(Is)
        assert (r['code'], r['level'], r['linear11']) == (code, level, lin), Is


def test_pcm_voltage_and_decode():
    assert volts_to_delta(0.546875, 10) == 112
    assert volts_to_delta(-5.275, 6.4) == 1688
    assert volts_to_delta(0.62, 1) == 1270
    assert encode(635)['decode_level'] == 624
    assert decode('01010011') == (-312, '001001110000')   # 10-11


# ---------- 线性分组码 ----------
def test_11_6():
    H = ['1110100', '1101010', '1011001']
    G = G_from_H(H)
    assert G == ['1000111', '0100110', '0010101', '0001011']
    assert d_min(G) == 3
    S, pos, fixed = correct('1011011', H)
    assert (S, pos, fixed) == ('010', 6, '1011001')


def test_11_7():
    G = ['1001110', '0100111', '0011101']
    assert H_from_G(G) == ['1011000', '1110100', '1100010', '0110001']
    assert d_min(G) == 4


def test_11_12_nonsystematic_H():
    H = ['1001110', '0100111', '1100010', '0110001']
    Hs, _ = to_systematic(H, identity_on='right')
    assert Hs == ['1011000', '1110100', '1100010', '0110001']
    assert G_from_H(Hs) == ['1001110', '0100111', '0011101']


def test_supplement_23():
    Gs, _ = to_systematic(['1000111', '1101010', '1111000'])
    assert Gs == ['1000111', '0101101', '0010010']
    assert d_min(Gs) == 2


# ---------- 循环码 ----------
def test_11_8_and_supplement_24():
    G, _ = to_systematic(cyclic_G('1011', 7))
    assert G == ['1000101', '0100111', '0010110', '0001011']
    word, _ = g_from_codeword('0010110', 3)
    assert word == '0001011'
    code, rem, _ = cyclic_encode('0011', '1011')
    assert (code, rem) == ('0011101', '101')
    assert correct('1101101', H_from_G(G))[1:] == (5, '1101001')


def test_supplement_19_20_22():
    assert mod2_divide('1001010', '10111')[0] == '0001'
    assert mod2_divide('0111011', '11101')[0] == '0001'
    G, _ = to_systematic(cyclic_G('1101', 7))
    assert G == ['1000110', '0100011', '0010111', '0001101']
    assert cyclic_encode('0101', '1101')[0] == '0101110'
    assert [c for m, c in codewords(to_systematic(cyclic_G('11101', 7))[0]) if m in ('010', '101', '110', '111')] \
        == ['0100111', '1010011', '1101001', '1110100']
