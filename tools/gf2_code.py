"""线性分组码 / 循环码工具（GF(2)，模 2 运算）

所有码组、矩阵行都用 '0'/'1' 字符串表示，最左边是最高位（a_{n-1} 或 x^{n-1}）。
每个函数都返回结果和“卷面上可以照抄的步骤”，用来生成逐步讲解，也用来验算作业答案。

用法示例见文件末尾 `if __name__ == "__main__":`。
"""
from itertools import product


# ---------- 基本运算 ----------
def xor(a, b):
    """两行逐位模 2 加：一样写 0，不一样写 1。"""
    return ''.join('1' if x != y else '0' for x, y in zip(a, b))


def weight(c):
    """码重：码组里 1 的个数。"""
    return c.count('1')


def transpose(M):
    """转置：第 j 列竖着读，写成第 j 行。"""
    return [''.join(row[j] for row in M) for j in range(len(M[0]))]


def poly_str(bits):
    """'1011' -> 'x^3+x+1'"""
    n = len(bits) - 1
    terms = []
    for i, b in enumerate(bits):
        if b == '1':
            e = n - i
            terms.append('1' if e == 0 else 'x' if e == 1 else 'x^%d' % e)
    return '+'.join(terms) if terms else '0'


# ---------- 化典型 ----------
def to_systematic(M, identity_on='left'):
    """用行变换（换行、行相加）把矩阵化成典型形式。

    identity_on='left'  ：生成矩阵 G -> [I_k | Q]
    identity_on='right' ：监督矩阵 H -> [P | I_r]
    返回 (典型矩阵, 步骤列表)。只做行变换，不动列。
    """
    M = list(M)
    rows, n = len(M), len(M[0])
    cols = list(range(rows)) if identity_on == 'left' else list(range(n - rows, n))
    steps = []
    for i, c in enumerate(cols):
        piv = next((r for r in range(i, rows) if M[r][c] == '1'), None)
        if piv is None:
            raise ValueError('第 %d 列找不到 1，无法化成典型形式' % (c + 1))
        if piv != i:
            M[i], M[piv] = M[piv], M[i]
            steps.append('交换 r%d 与 r%d' % (i + 1, piv + 1))
        for r in range(rows):
            if r != i and M[r][c] == '1':
                new = xor(M[r], M[i])
                steps.append('r%d + r%d -> r%d：%s ⊕ %s = %s' % (r + 1, i + 1, r + 1, M[r], M[i], new))
                M[r] = new
    return M, steps


# ---------- G <-> H ----------
def H_from_G(G):
    """典型 G=[I_k|Q] -> 典型 H=[P|I_r]，P = Q^T。"""
    k, n = len(G), len(G[0])
    r = n - k
    Q = [row[k:] for row in G]
    P = transpose(Q)
    return [P[j] + ''.join('1' if t == j else '0' for t in range(r)) for j in range(r)]


def G_from_H(H):
    """典型 H=[P|I_r] -> 典型 G=[I_k|Q]，Q = P^T。"""
    r, n = len(H), len(H[0])
    k = n - r
    P = [row[:k] for row in H]
    Q = transpose(P)
    return [''.join('1' if t == i else '0' for t in range(k)) + Q[i] for i in range(k)]


# ---------- 码组、码距、能力 ----------
def codewords(G):
    """A = M·G：信息位哪几位是 1，就把 G 的哪几行加起来。返回 [(信息, 码组)]。"""
    k, n = len(G), len(G[0])
    out = []
    for m in product('01', repeat=k):
        m = ''.join(m)
        c = '0' * n
        for i, b in enumerate(m):
            if b == '1':
                c = xor(c, G[i])
        out.append((m, c))
    return out


def d_min(G):
    """线性码最小码距 = 非零码组的最小码重。"""
    return min(weight(c) for _, c in codewords(G) if '1' in c)


def capability(d0):
    """由 d0 给出检错、纠错能力（d0 >= e+1, d0 >= 2t+1, d0 >= t+e+1 且 e>t）。"""
    e = d0 - 1
    t = (d0 - 1) // 2
    both = [(tt, d0 - tt - 1) for tt in range(1, t + 1) if d0 - tt - 1 > tt]
    return {'检错': e, '纠错': t, '纠t同时检e': both}


# ---------- 校正子 ----------
def syndrome(B, H):
    """S = B·H^T。返回 (S, 每一行的计算说明)。"""
    pos = [i for i, b in enumerate(B) if b == '1']
    S, lines = '', []
    for i, h in enumerate(H):
        vals = [h[p] for p in pos]
        s = str(vals.count('1') % 2)
        S += s
        lines.append('H 第%d行 %s：B 为 1 的位置上是 %s，共 %d 个 1 -> S%d = %s'
                     % (i + 1, h, ''.join(vals), vals.count('1'), i + 1, s))
    return S, lines


def correct(B, H):
    """S≠0 时找与 S 相同的 H 列，取反该位。返回 (S, 错位(从左数,1起)或 None, 纠正后码组)。"""
    S, _ = syndrome(B, H)
    if set(S) == {'0'}:
        return S, None, B
    cols = transpose(H)
    if S in cols:
        j = cols.index(S)
        fixed = B[:j] + ('0' if B[j] == '1' else '1') + B[j + 1:]
        return S, j + 1, fixed
    return S, None, None  # 错误多于一位，无法纠正


# ---------- 循环码 ----------
def cyclic_G(g, n):
    """G(x) = [x^{k-1}g; ...; xg; g]：g 放最下面一行，往上每行左移一位。"""
    r = len(g) - 1
    k = n - r
    return ['0' * i + g + '0' * (k - 1 - i) for i in range(k)]


def mod2_divide(a, g):
    """模 2 长除法。返回 (余式, 每一步的竖式行)。余式位数 = len(g)-1，不够前面补 0。"""
    cur, n, lg = a, len(a), len(g)
    lines = ['  ' + cur]
    for pos in range(n - lg + 1):
        if cur[pos] == '1':
            sub = '0' * pos + g + '0' * (n - pos - lg)
            cur = xor(cur, sub)
            lines.append('⊕ ' + '·' * pos + g + '·' * (n - pos - lg))
            lines.append('  ' + cur)
    return cur[-(lg - 1):], lines


def cyclic_encode(m, g):
    """T(x) = x^{n-k} m(x) + r(x)：信息后补 n-k 个 0，除以 g，码组 = 信息 + 余式。"""
    rem, lines = mod2_divide(m + '0' * (len(g) - 1), g)
    return m + rem, rem, lines


def g_from_codeword(c, n_minus_k):
    """给一个码组，循环移位找“前 k-1 个 0、末位为 1、共 n-k 次”的样子。找不到返回 None（需因式分解）。"""
    n = len(c)
    k = n - n_minus_k
    for s in range(n):
        right = c[-s:] + c[:-s] if s else c  # 右移 s 位
        if right.startswith('0' * (k - 1)) and right[k - 1] == '1' and right[-1] == '1':
            return right, '右移 %d 位' % s
    return None, '移位凑不出，需要因式分解或码组相加'


if __name__ == '__main__':
    # 习题 11-6：给典型 H
    H = ['1110100', '1101010', '1011001']
    G = G_from_H(H)
    print('G =', G)
    print('d0 =', d_min(G), capability(d_min(G)))
    S, lines = syndrome('1011011', H)
    print('\n'.join(lines))
    print('纠错：', correct('1011011', H))

    # 补充 24：给一个码组求 g(x) 并编码
    g, how = g_from_codeword('0010110', 3)
    print('g =', g[3:], poly_str(g[3:]), how)
    code, rem, lines = cyclic_encode('0011', '1011')
    print('\n'.join(lines))
    print('码组 =', code)
