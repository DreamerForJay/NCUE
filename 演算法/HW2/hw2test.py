# main.py
# 2-D ranking finding problem (recursive + heapsort for median split)
# 定義：對點 p=(x,y)，rank(p) = |{ q : q.x <= x 且 q.y <= y 且 (q.x < x 或 q.y < y) }|

from typing import List, Tuple
import math

Point = Tuple[float, float]
IndexedPoint = Tuple[int, float, float]  # (index, x, y)

# -----------------------------
# Heapsort（自己實作）用來找中位數
# -----------------------------
def heapify(a: List[float], n: int, i: int):
    while True:
        largest = i
        l = 2 * i + 1
        r = 2 * i + 2
        if l < n and a[l] > a[largest]:
            largest = l
        if r < n and a[r] > a[largest]:
            largest = r
        if largest == i:
            break
        a[i], a[largest] = a[largest], a[i]
        i = largest

def heapsort(arr: List[float]) -> List[float]:
    a = arr[:]  # 不破壞原陣列
    n = len(a)
    # 建最大堆
    for i in range(n // 2 - 1, -1, -1):
        heapify(a, n, i)
    # 反向抽出
    for end in range(n - 1, 0, -1):
        a[0], a[end] = a[end], a[0]
        heapify(a, end, 0)
    return a

def median_by_heapsort(values: List[float]) -> float:
    if not values:
        return 0.0
    sorted_vals = heapsort(values)
    n = len(sorted_vals)
    mid = n // 2
    if n % 2 == 1:
        return sorted_vals[mid]
    else:
        return 0.5 * (sorted_vals[mid - 1] + sorted_vals[mid])

# -----------------------------
# Rank 計算：遞迴分治 + 橫跨左右集合的支配計數
# 為了可讀性與正確性，n<=2000 採 O(n^2) 跨集合計數也可接受
# -----------------------------
def dominance_count(p: IndexedPoint, q: IndexedPoint) -> int:
    """若 q 支配 p (q.x <= p.x 且 q.y <= p.y 且 至少一項嚴格小於) 回傳 1，否則 0"""
    _, px, py = p
    _, qx, qy = q
    return int((qx <= px and qy <= py) and (qx < px or qy < py))

def recursive_ranking(points: List[IndexedPoint], ranks: List[int]):
    n = len(points)
    if n <= 1:
        return

    # 以 x 的中位數做切分（中位數以 heapsort 找出）
    xs = [p[1] for p in points]
    mx = median_by_heapsort(xs)

    left = [p for p in points if p[1] < mx]
    mid  = [p for p in points if p[1] == mx]
    right = [p for p in points if p[1] > mx]

    # 遞迴各子集合（集合內互相支配的貢獻）
    if left:
        recursive_ranking(left, ranks)
    if right:
        recursive_ranking(right, ranks)
    # 中位數等於 mx 的群組也要遞迴地與彼此比較（以 y 做遞迴切分或直接 O(k^2)）
    if len(mid) > 1:
        # 小集合直接兩兩比較
        for i in range(len(mid)):
            for j in range(len(mid)):
                if i == j:
                    continue
                ranks[mid[i][0]] += dominance_count(mid[i], mid[j])

    # 跨集合支配：left 與 mid 對 right；left 對 mid
    # left(含 mid) 的點可能支配 right 的點；left 的點可能支配 mid 的點
    lm = left + mid
    for r in right:
        add = 0
        for l in lm:
            add += dominance_count(r, l)  # l 支配 r ?
        ranks[r[0]] += add

    for m in mid:
        add = 0
        for l in left:
            add += dominance_count(m, l)  # l 支配 m ?
        ranks[m[0]] += add

    # 另外：right 的點不會支配 left 或 mid（因為 x 更大），所以不需加回去

def compute_ranks(points: List[Point]) -> List[int]:
    indexed = [(i, p[0], p[1]) for i, p in enumerate(points)]
    ranks = [0] * len(points)

    # 除了分治計數外，還需要把「同集合內未被涵蓋」的支配關係補齊
    # 為穩妥起見，先用遞迴分治做主要貢獻，再用一次 O(n^2) 校正（不會超時在 2000 筆）
    recursive_ranking(indexed, ranks)

    n = len(indexed)
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            ranks[i] += dominance_count(indexed[i], indexed[j])

    return ranks

# -----------------------------
# I/O 與主程式
# -----------------------------
def read_points_from_file(path: str, limit: int = 2000) -> List[Point]:
    pts: List[Point] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) < 2:
                continue
            try:
                x = float(parts[0])
                y = float(parts[1])
                pts.append((x, y))
                if len(pts) >= limit:
                    break
            except ValueError:
                # 跳過非數字行
                continue
    return pts

def main():
    try:
        filename = input("請輸入要讀取的檔名（預設: test2.txt）：").strip()
    except EOFError:
        filename = ""
    if filename == "":
        filename = "test2.txt"

    points = read_points_from_file(filename, 2000)
    if not points:
        print("檔案中沒有有效資料。")
        return

    ranks = compute_ranks(points)

    # 依 rank 由小到大輸出
    bundled = list(zip(points, ranks))
    bundled.sort(key=lambda t: (t[1], t[0][0], t[0][1]))

    print("\n=== 點的排名（由小到大） ===")
    print(f"{'x':>12} {'y':>12} {'rank':>8}")
    print("-" * 36)
    for (x, y), r in bundled:
        print(f"{x:12.6g} {y:12.6g} {r:8d}")

    # 彙總
    count = len(points)
    max_rank = max(ranks)
    min_rank = min(ranks)
    avg_rank = sum(ranks) / count

    print("\n=== 統計資訊 ===")
    print(f"點的個數：{count}")
    print(f"最大 rank：{max_rank}")
    print(f"最小 rank：{min_rank}")
    print(f"平均 rank：{avg_rank:.2f}")

if __name__ == "__main__":
    main()
