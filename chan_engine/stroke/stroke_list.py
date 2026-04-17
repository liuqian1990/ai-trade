"""笔列表管理 — 分型交替验证 + 同类型替换 + 笔生成"""

from __future__ import annotations

from chan_engine.enums import Direction, FractalType
from chan_engine.fractal.fractal import CFractal
from chan_engine.stroke.stroke import CStroke
from chan_engine.stroke.stroke_config import CStrokeConfig


class CStrokeList:
    """笔列表 — 管理分型到笔的转换

    核心逻辑:
    1. 顶底分型必须交替出现
    2. 同类型分型替换: 保留更高的顶/更低的底
    3. 向上笔: 顶价格 > 底价格
    4. 严格笔: 顶底分型间至少有1根独立合并K线
    """

    def __init__(self, config: CStrokeConfig | None = None) -> None:
        self._config = config or CStrokeConfig()
        self._fractals: list[CFractal] = []
        self._strokes: list[CStroke] = []

    @property
    def strokes(self) -> list[CStroke]:
        return self._strokes

    @property
    def fractals(self) -> list[CFractal]:
        return self._fractals

    def add_fractal(self, fractal: CFractal, raw_distance: int = 0) -> bool:
        """添加分型并尝试生成笔

        Args:
            fractal: 新检测到的分型
            raw_distance: 当前分型与上一个分型之间的原始K线距离

        Returns:
            True 如果产生了新的笔
        """
        if not self._fractals:
            self._fractals.append(fractal)
            return False

        last = self._fractals[-1]

        # 同类型分型 → 替换逻辑
        if fractal.fractal_type == last.fractal_type:
            self._replace_same_type(fractal)
            return False

        # 交替类型 → 检查约束后生成笔
        # 新笔模式: 顶底间隔至少 min_klines 根原始K线
        if self._config.min_klines > 0 and raw_distance < self._config.min_klines:
            return False

        # 向上笔约束: 顶价格 > 底价格
        if self._config.strict:
            if not self._check_strict_constraint(last, fractal):
                return False

        # 生成笔
        if fractal.fractal_type == FractalType.TOP:
            # 底 → 顶: 向上笔
            stroke = CStroke(
                direction=Direction.UP,
                start=last,
                end=fractal,
                index=len(self._strokes),
            )
            if stroke.end_price <= stroke.start_price:
                return False
        else:
            # 顶 → 底: 向下笔
            stroke = CStroke(
                direction=Direction.DOWN,
                start=last,
                end=fractal,
                index=len(self._strokes),
            )
            if stroke.end_price >= stroke.start_price:
                return False

        self._strokes.append(stroke)
        self._fractals.append(fractal)
        return True

    def _replace_same_type(self, fractal: CFractal) -> None:
        """同类型分型替换

        顶分型: 保留更高的
        底分型: 保留更低的
        """
        last = self._fractals[-1]
        if fractal.fractal_type == FractalType.TOP:
            if fractal.price > last.price:
                self._fractals[-1] = fractal
        else:
            if fractal.price < last.price:
                self._fractals[-1] = fractal

    def _check_strict_constraint(self, start: CFractal, end: CFractal) -> bool:
        """严格笔约束: 顶底分型间至少有1根独立合并K线

        即 kline_idx 差 >= 2 (中间至少隔1根)
        """
        return abs(end.kline_idx - start.kline_idx) >= 2
