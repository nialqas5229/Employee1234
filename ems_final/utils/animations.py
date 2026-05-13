"""
utils/animations.py
───────────────────
Lightweight fade / flash helpers using .after() scheduling.
"""


def flash_status(label, message: str, color: str, duration_ms: int = 4000):
    """Show a status message that fades after `duration_ms`."""
    label.configure(text=message, text_color=color)
    label.after(duration_ms, lambda: label.configure(text=""))


def pulse_button(btn, normal_color: str, pulse_color: str, times: int = 2):
    """Flash a button colour to draw attention."""
    def _toggle(n):
        if n <= 0:
            btn.configure(fg_color=normal_color)
            return
        btn.configure(fg_color=pulse_color if n % 2 == 0 else normal_color)
        btn.after(180, lambda: _toggle(n - 1))
    _toggle(times * 2)
