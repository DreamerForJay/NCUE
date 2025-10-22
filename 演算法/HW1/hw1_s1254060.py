# main.py
# 禁用任何現成排序 API（sorted(), list.sort()），自行實作 Quicksort(遞迴) 與 Insertion Sort
# 讀檔：支援兩種格式
#   A. 第一個數字為 n，後面接 n 個數字
#   B. 沒有 n，檔案內就是一串數字直到 EOF
# 輸出：數量、最大值、最小值，與排序結果（升冪），每列 10 個對齊顯示

from typing import List, Tuple

MAX_N = 2000

def read_numbers(path: str = "test1.txt") -> List[float]:
    """讀入檔案中的浮點數；相容 '第一個是n' 或 '純資料到EOF' 兩種情況。"""
    with open(path, "r", encoding="utf-8") as f:
        tokens = f.read().split()

    nums: List[float] = []
    for t in tokens:
        try:
            nums.append(float(t))
        except ValueError:
            # 忽略非數字符號（若測資乾淨其實不會發生）
            pass

    if not nums:
        return []

    # 嘗試判斷「第一個是 n」的格式
    first_is_int_n = False
    n_val = None
    # 只有在第一個值為整數且 >= 0 且後面數量足夠時，才視為格式A
    if nums:
        # 判斷整數的方法：與四捨五入後相等且不帶小數
        if nums[0].is_integer() and nums[0] >= 0:
            n_val = int(nums[0])
            if 0 <= n_val <= MAX_N and len(nums) - 1 >= n_val > 0:
                first_is_int_n = True

    if first_is_int_n:
        data = nums[1:1 + n_val]
    else:
        data = nums

    # 最多只取 2000 筆
    return data[:MAX_N]

# ------------------ Insertion Sort（就地排序） ------------------
def insertion_sort(a: List[float]) -> None:
    """原地插入排序（升冪）。"""
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        # 將比 key 大的元素往右移
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key

# ------------------ Recursive Quicksort（回傳新陣列） ------------------
def quicksort(a: List[float]) -> List[float]:
    """遞迴快速排序（升冪），使用三向分割避免全相等退化。"""
    n = len(a)
    if n <= 1:
        return a[:]
    # 取中位索引作 pivot（也可用首/尾/隨機）
    pivot = a[n // 2]
    less, equal, greater = [], [], []
    for x in a:
        if x < pivot:
            less.append(x)
        elif x > pivot:
            greater.append(x)
        else:
            equal.append(x)
    return quicksort(less) + equal + quicksort(greater)

def print_stats_and_data(a: List[float]) -> None:
    """輸出個數、最大、最小，並整齊列印資料（每列 10 個）。"""
    if not a:
        print("檔案沒有可以讀取的數字。")
        return
    count = len(a)
    mx = a[0]
    mn = a[0]
    # 自行求最大/最小（允許用內建 max/min 亦可，這裡展示手動版）
    for v in a[1:]:
        if v > mx: mx = v
        if v < mn: mn = v
    print(f"(1) 個數: {count}")
    print(f"(2) 最大值: {mx}")
    print(f"(3) 最小值: {mn}")
    print("\n--- 排序結果(升冪) ---")
    # 格式化顯示：每列 10 個，寬度固定，最多顯示 6 位小數
    per_line = 10
    for i, v in enumerate(a, 1):
        # 統一欄位寬度，整齊一些；小數顯示最多 6 位（去除多餘 0）
        txt = f"{v:.6f}".rstrip("0").rstrip(".")
        print(f"{txt:>10}", end="")
        if i % per_line == 0:
            print()
    if len(a) % per_line != 0:
        print()
    print()

def main():
    # 檔名可改，Enter 直接用預設 test1.txt
    path = input("請輸入要讀取的檔名（預設: test1.txt）：").strip()
    if not path:
        path = "test1.txt"

    data = read_numbers(path)
    if not data:
        print("讀檔失敗或無資料，請檢查檔案內容。")
        return

    while True:
        print("\n===== 選單 =====")
        print("1. 執行『遞迴快速排序 Quicksort』")
        print("2. 執行『插入排序 Insertion Sort』")
        print("3. 程式結束")
        choice = input("請輸入選項 (1/2/3): ").strip()

        if choice == "1":
            sorted_data = quicksort(data)
            print_stats_and_data(sorted_data)
        elif choice == "2":
            # 以原地方式排序，避免改動原始資料先複製一份
            work = data[:]
            insertion_sort(work)
            print_stats_and_data(work)
        elif choice == "3":
            print("結束程式。")
            break
        else:
            print("無效選項，請重新輸入。")

if __name__ == "__main__":
    main()
