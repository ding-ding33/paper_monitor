import json
import os
import datetime

# 记忆文件更名为 watchlist.json
MEMORY_FILE = "watchlist.json"


def init_watchlist():
    """
    初始化观测池
    """
    if not os.path.exists(MEMORY_FILE):
        initial_state = {
            "watching": {}  # 字典格式：存储关注的股票代码及其详情
        }
        _save_memory(initial_state)
        print("🎉 智能股票观测池已创建！")
    else:
        print("✅ 检测到已存在观测池，跳过初始化。")


def load_watchlist():
    """读取当前的观测名单"""
    if not os.path.exists(MEMORY_FILE):
        return None
    with open(MEMORY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_memory(state_dict):
    """保存记忆到 JSON"""
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(state_dict, f, ensure_ascii=False, indent=4)


def watch_stock(stock_code, stock_name, current_price, reason):
    """
    将股票加入观测池
    """
    watchlist = load_watchlist()
    if not watchlist:
        print("❌ 错误：请先初始化观测池！")
        return

    today = datetime.datetime.now().strftime("%Y-%m-%d")

    # 记录关注行为
    watchlist["watching"][stock_code] = {
        "name": stock_name,
        "watch_date": today,  # 记录你哪天开始盯着它的
        "baseline_price": current_price,  # 记录当时的基准价格
        "watch_reason": reason  # 核心：你为什么关注它？
    }

    _save_memory(watchlist)
    print(f"👀 已将 {stock_name}({stock_code}) 纳入观测雷达！基准价格：{current_price}")


# ================= 测试运行 =================
if __name__ == "__main__":
    print("--- 启动智能观测池测试 ---")

    init_watchlist()

    # 假设你今天看了研报，决定把“中际旭创”加入观测
    watch_stock(
        stock_code="300308",
        stock_name="中际旭创",
        current_price=168.5,
        reason="近期 AI 算力需求爆发，光模块作为核心硬件，业绩预期有大幅增长空间。"
    )

    # 打印看看当前 Agent 的记忆长什么样
    current_memory = load_watchlist()
    print("\n--- Agent 当前的雷达名单 ---")
    print(json.dumps(current_memory, ensure_ascii=False, indent=2))