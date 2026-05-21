"""
番茄钟（Pomodoro Timer）— 基于 tkinter 的桌面计时器。

工作流程（一个完整周期）：
  工作 25 分钟 → 短休息 5 分钟 → 工作 25 分钟 → 短休息 5 分钟
  → 工作 25 分钟 → 短休息 5 分钟 → 工作 25 分钟 → 长休息 15 分钟
  此后周期重置，周而复始。

状态机：idle（空闲） ↔ running（运行中） ↔ paused（已暂停）
"""

import tkinter as tk
from tkinter import messagebox
from enum import Enum, auto

# ── 时间常量（单位：秒）─────────────────────────────────────
WORK_SEC = 25 * 60
SHORT_BREAK_SEC = 5 * 60
LONG_BREAK_SEC = 15 * 60
POMODOROS_PER_CYCLE = 4

# ── UI 常量 ─────────────────────────────────────────────────
BG_COLOR = "#B2CBE1"
ACCENT_COLOR = "#1E9EFF"

BTN_START = "开 始"
BTN_PAUSE = "暂 停"
BTN_RESUME = "继 续"


class Phase(Enum):
    WORK = auto()
    SHORT_BREAK = auto()
    LONG_BREAK = auto()


class TimerState(Enum):
    IDLE = auto()
    RUNNING = auto()
    PAUSED = auto()


PHASE_LABEL = {
    Phase.WORK: "🍅 工作中",
    Phase.SHORT_BREAK: "☕ 短休息",
    Phase.LONG_BREAK: "☕ 长休息",
}

PHASE_DURATION = {
    Phase.WORK: WORK_SEC,
    Phase.SHORT_BREAK: SHORT_BREAK_SEC,
    Phase.LONG_BREAK: LONG_BREAK_SEC,
}


class PomodoroApp(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("番茄钟")
        self.resizable(False, False)
        self.configure(bg=BG_COLOR)

        self.remaining = WORK_SEC
        self.pomodoro_count = 0
        self.phase = Phase.WORK
        self.state = TimerState.IDLE
        self.timer_id = None

        self._build_ui()
        self._update_display()
        self._center_window()

    # ═══════════════════════════════════════════════════════════
    #   UI 构建
    # ═══════════════════════════════════════════════════════════

    def _build_ui(self):
        self.phase_label = tk.Label(
            self, text="", font=("Microsoft YaHei", 18, "bold"),
            bg=BG_COLOR, fg="white"
        )
        self.phase_label.pack(pady=(40, 10))

        self.timer_label = tk.Label(
            self, text="", font=("Consolas", 56, "bold"),
            bg=BG_COLOR, fg="white"
        )
        self.timer_label.pack(pady=10)

        self.progress_label = tk.Label(
            self, text="", font=("", 20),
            bg=BG_COLOR, fg="white"
        )
        self.progress_label.pack(pady=10)

        btn_frame = tk.Frame(self, bg=BG_COLOR)
        btn_frame.pack(pady=20)

        self.action_btn = tk.Button(
            btn_frame, text=BTN_START, font=("Microsoft YaHei", 12, "bold"),
            width=10, height=1, bg="white", fg=ACCENT_COLOR,
            activebackground="#eee", relief="flat", cursor="hand2",
            command=self._start_pause
        )
        self.action_btn.pack(side=tk.LEFT, padx=8)

        self.reset_btn = tk.Button(
            btn_frame, text="重 置", font=("Microsoft YaHei", 12, "bold"),
            width=10, height=1, bg="white", fg=ACCENT_COLOR,
            activebackground="#eee", relief="flat", cursor="hand2",
            command=self._reset
        )
        self.reset_btn.pack(side=tk.LEFT, padx=8)

    def _center_window(self):
        w, h = 400, 380
        ws = self.winfo_screenwidth()
        hs = self.winfo_screenheight()
        x = (ws - w) // 2
        y = (hs - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

    # ═══════════════════════════════════════════════════════════
    #   显示更新
    # ═══════════════════════════════════════════════════════════

    def _update_display(self):
        """完整刷新界面（初始化及重置时调用）。"""
        self._update_timer()
        self._update_phase()

    def _update_timer(self):
        """每秒刷新计时器文字（_tick 热路径，仅更新必要控件）。"""
        m, s = divmod(self.remaining, 60)
        self.timer_label.config(text=f"{m:02d}:{s:02d}")

    def _update_phase(self):
        """阶段切换时刷新：阶段标签、进度圆点、窗口标题。"""
        self.phase_label.config(text=PHASE_LABEL[self.phase])
        dots = " ".join(
            "●" if i < self.pomodoro_count else "○"
            for i in range(POMODOROS_PER_CYCLE)
        )
        self.progress_label.config(text=dots)
        self.title(f"{PHASE_LABEL[self.phase]} - 番茄钟")

    # ═══════════════════════════════════════════════════════════
    #   计时核心
    # ═══════════════════════════════════════════════════════════

    def _start_timer(self):
        self.timer_id = self.after(1000, self._tick)

    def _cancel_timer(self):
        if self.timer_id:
            self.after_cancel(self.timer_id)
            self.timer_id = None

    def _tick(self):
        """每秒回调。使用 after() 链式注册实现非阻塞倒计时。"""
        if self.state != TimerState.RUNNING:
            return
        self.remaining -= 1
        self._update_timer()
        if self.remaining <= 0:
            self._on_timer_end()
        else:
            self._start_timer()

    def _on_timer_end(self):
        self.state = TimerState.IDLE
        self._cancel_timer()

        if self.phase == Phase.WORK:
            self.pomodoro_count += 1
            if self.pomodoro_count >= POMODOROS_PER_CYCLE:
                self.pomodoro_count = 0
                self.phase = Phase.LONG_BREAK
                self._notify("番茄完成", "已完成 4 个番茄！来段长休息吧。")
            else:
                self.phase = Phase.SHORT_BREAK
                self._notify("番茄完成", "一个番茄完成，休息一下吧！")
        else:
            self.phase = Phase.WORK
            self._notify("休息结束", "休息时间到，开始新的番茄钟吧！")

        self.remaining = PHASE_DURATION[self.phase]
        self._update_phase()
        self.action_btn.config(text=BTN_START)

    # ═══════════════════════════════════════════════════════════
    #   用户操作
    # ═══════════════════════════════════════════════════════════

    def _start_pause(self):
        """idle → running → paused 三态切换。"""
        if self.state == TimerState.IDLE:
            self.state = TimerState.RUNNING
            self.action_btn.config(text=BTN_PAUSE)
            self._start_timer()
        elif self.state == TimerState.RUNNING:
            self.state = TimerState.PAUSED
            self.action_btn.config(text=BTN_RESUME)
            self._cancel_timer()
        elif self.state == TimerState.PAUSED:
            self.state = TimerState.RUNNING
            self.action_btn.config(text=BTN_PAUSE)
            self._start_timer()

    def _reset(self):
        self._cancel_timer()
        self.state = TimerState.IDLE
        self.pomodoro_count = 0
        self.phase = Phase.WORK
        self.remaining = WORK_SEC
        self.action_btn.config(text=BTN_START)
        self._update_display()

    def _notify(self, title, msg):
        self.lift()
        self.focus_force()
        messagebox.showinfo(title, msg)
        self.lift()


if __name__ == "__main__":
    app = PomodoroApp()
    app.mainloop()
