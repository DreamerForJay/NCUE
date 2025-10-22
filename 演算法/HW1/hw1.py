# sort_assignment.py
# 作業：實作遞迴 quicksort 與 insertion sort
# 禁用任何內建排序 API（如 sorted()、list.sort()）
# 讀檔 test1.txt，輸出 result.txt

import time
import math

# -----------------------------
# 檔案讀取與解析
# -----------------------------
def read_numbers(path: str):
    """
    從檔案讀取以空白分隔的數字。
    若第一個 token 是整數且與後續數量相符，則只取該數量；否則全取。
    回傳: list[float]
    """
    tokens = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            # 允許行內混用空白
            parts = line.strip().split()
            for p in parts:
                # 允許像 1、-23、3.45 等數字；忽略非數字（若檔案中有雜訊）
                try:
                    # 先嘗試整數，再回退浮點，以允許 "8" 這種計數
                    if p.count(".") == 0 and p not in ("+","-"):
                        # 可嘗試整數
                        num = int(p)
                        tokens.append(float(num))
                    else:
                        num = float(p)
                        tokens.append(num)
                except ValueError:
                    # 忽略非數字 token
                    pass

    if not tokens:
        return []

    # 判斷第一個是否為"資料個數"
    first = tokens[0]
    as_int = int(first) if first == float(int(first)) else None
    if as_int is not None and as_int >= 0:
        need = as_int
        remain = tokens[1:]
        if len(remain) >= need:
            return remain[:need]

    # 否則就全取
    return tokens


# -----------------------------
# 手寫 max/min（避免偷用內建極值？題目未禁，但這裡也自行實作安全）
# -----------------------------
def arr_max(a):
    if not a:
        return None
    m = a[0]
    for x in a[1:]:
        if x > m:
            m = x
    return m

def arr_min(a):
    if not a:
        return None
    m = a[0]
    for x in a[1:]:
        if x < m:
            m = x
    return m


# -----------------------------
# 排序實作（不使用 sorted()/list.sort()）
# -----------------------------
def insertion_sort(a):
    """原地插入排序：穩定，O(n^2)"""
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        # 將比 key 大的元素往右移
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return a

def _partition(a, left, right):
    """Lomuto 分割法：以最右為樞紐"""
    pivot = a[right]
    i = left - 1
    for j in range(left, right):
        if a[j] <= pivot:
            i += 1
            a[i], a[j] = a[j], a[i]
    a[i+1], a[right] = a[right], a[i+1]
    return i + 1

def quicksort_recursive(a, left, right):
    """遞迴快速排序：平均 O(n log n)"""
    if left < right:
        p = _partition(a, left, right)
        quicksort_recursive(a, left, p - 1)
        quicksort_recursive(a, p + 1, right)

def quicksort(a):
    # 建一份拷貝或直接原地都可；為避免誤用，這裡回傳同一個 list 參考
    quicksort_recursive(a, 0, len(a) - 1)
    return a


# -----------------------------
# 輸出顯示
# -----------------------------
def print_numbers_block(a, per_line=10):
    """整齊輸出，每行固定個數"""
    if not a:
        print("(空序列)")
        return
    cnt = 0
    buf = []
    for x in a:
        # 與範例風格相近：整數不帶小數，其他保留原樣/或四捨五入 3 位
        if x == float(int(x)):
            s = f"{int(x)}"
        else:
            s = f"{x:.3f}".rstrip("0").rstrip(".")
        buf.append(s)
        cnt += 1
        if cnt % per_line == 0:
            print(" ".join(buf))
            buf = []
    if buf:
        print(" ".join(buf))

def write_result_file(path, a):
    """輸出 result.txt：個數、最大、最小"""
    n = len(a)
    mx = arr_max(a)
    mn = arr_min(a)
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"資料個數: {n}\n")
        # 輸出格式：整數不帶小數，浮點保留到原則上 3 位（可調）
        def fmt(v):
            if v is None: return "N/A"
            return str(int(v)) if v == float(int(v)) else f"{v:.6f}".rstrip("0").rstrip(".")
        f.write(f"最大值: {fmt(mx)}\n")
        f.write(f"最小值: {fmt(mn)}\n")


# -----------------------------
# 主流程
# -----------------------------
def main():
    print("=== 排序作業 ===")
    print("說明：讀取 test1.txt，禁用任何 API 排序。")
    try:
        data = read_numbers("test1.txt")
    except FileNotFoundError:
        print("找不到 test1.txt，請將檔案放在程式同一資料夾。")
        return

    if not data:
        print("檔案沒有可解析的數字。")
        return

    print(f"讀入 {len(data)} 個數字。")
    while True:
        print("\n請選擇排序法：")
        print("  1) Quick Sort（遞迴）")
        print("  2) Insertion Sort（插入排序）")
        print("  3) 結束")
        choice = input("輸入 1/2/3：").strip()
        if choice not in {"1","2","3"}:
            print("請輸入 1、2 或 3。")
            continue
        if choice == "3":
            print("結束程式。")
            return

        arr = data[:]  # 不改動原資料
        t0 = time.perf_counter()
        if choice == "1":
            algo = "Quick Sort"
            quicksort(arr)
        else:
            algo = "Insertion Sort"
            insertion_sort(arr)
        t1 = time.perf_counter()

        print(f"\n【{algo} 完成】耗時：{(t1 - t0)*1000:.3f} ms")
        print("排序結果（每行 10 個）：")
        print_numbers_block(arr, per_line=10)

        # 寫檔供檢核
        write_result_file("result.txt", arr)
        print('已輸出檢核檔案：result.txt（包含「資料個數、最大值、最小值」）\n')

if __name__ == "__main__":
    main()
