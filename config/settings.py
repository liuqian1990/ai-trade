"""缠论交易系统配置管理

从环境变量和YAML文件读取配置，使用pydantic进行验证。
支持数据库、交易所、LLM、Lark等配置项。
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# 项目根目录
_PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """应用配置类

    从环境变量和.env文件读取配置，支持YAML策略配置文件。
    """

    model_config = SettingsConfigDict(
        env_file=str(_PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # ========== 数据库配置 ==========
    db_host: str = Field(default="localhost", description="数据库主机")
    db_port: int = Field(default=5432, description="数据库端口")
    db_name: str = Field(default="chanlun_trader", description="数据库名称")
    db_user: str = Field(default="postgres", description="数据库用户")
    db_password: str = Field(default="", description="数据库密码")

    # ========== 交易所配置 ==========
    exchange_id: str = Field(default="binance", description="交易所ID (binance/okx)")

    # Binance API
    binance_api_key: str = Field(default="", description="Binance API Key")
    binance_api_secret: str = Field(default="", description="Binance API Secret")

    # OKX API
    okx_api_key: str = Field(default="", description="OKX API Key")
    okx_api_secret: str = Field(default="", description="OKX API Secret")
    okx_passphrase: str = Field(default="", description="OKX API Passphrase")

    # ========== 交易品种 ==========
    symbols: str = Field(default="BTC/USDT,ETH/USDT", description="交易品种列表，逗号分隔")

    # ========== LLM配置 ==========
    llm_model: str = Field(default="glm-4-flash", description="LLM模型名称")
    llm_api_key: str = Field(default="", description="LLM API密钥")
    llm_base_url: str = Field(
        default="https://open.bigmodel.cn/api/paas/v4",
        description="LLM API基础URL"
    )
    llm_temperature: float = Field(default=0.3, ge=0.0, le=2.0, description="LLM温度参数")
    llm_score_threshold: float = Field(
        default=0.3,
        ge=0.0,
        le=1.0,
        description="LLM评分阈值，低于此值将被否决"
    )

    # ========== Lark配置 ==========
    lark_webhook_url: str = Field(default="", description="Lark机器人Webhook URL")
    lark_app_id: str = Field(default="", description="Lark应用ID")
    lark_app_secret: str = Field(default="", description="Lark应用密钥")

    # ========== 日志配置 ==========
    log_level: str = Field(default="INFO", description="日志级别")

    # ========== 策略配置路径 ==========
    strategy_config_path: str = Field(
        default=str(_PROJECT_ROOT / "config" / "strategies" / "default_chan.yaml"),
        description="策略配置文件路径"
    )

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """验证日志级别"""
        valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if v.upper() not in valid_levels:
            raise ValueError(f"LOG_LEVEL必须是以下之一: {valid_levels}")
        return v.upper()

    @field_validator("exchange_id")
    @classmethod
    def validate_exchange_id(cls, v: str) -> str:
        """验证交易所ID"""
        valid_exchanges = {"binance", "okx"}
        if v.lower() not in valid_exchanges:
            raise ValueError(f"EXCHANGE_ID必须是以下之一: {valid_exchanges}")
        return v.lower()

    def get_strategy_config(self) -> dict[str, Any]:
        """从YAML文件读取策略配置

        Returns:
            包含所有策略参数的字典，包括:
            - chan_engine: 缠论引擎参数 (stroke/pivot/divergence)
            - trend: 趋势判断参数
            - trading: 交易执行参数
            - signal: 信号过滤参数
            - frequency: 交易频率控制
            - ai: AI否决参数
            - risk: 风控参数
            - liquidity: 流动性过滤参数
            - backtest: 回测验证参数

        Raises:
            FileNotFoundError: 策略配置文件不存在
            yaml.YAMLError: YAML文件格式错误
        """
        config_path = Path(self.strategy_config_path)

        if not config_path.exists():
            raise FileNotFoundError(
                f"策略配置文件不存在: {config_path.absolute()}\n"
                f"请确保文件存在或检查STRATEGY_CONFIG_PATH环境变量"
            )

        try:
            with open(config_path, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f)

            if not isinstance(config, dict):
                raise ValueError("策略配置文件必须包含YAML字典")

            # 验证必需的顶级键
            required_sections = [
                "chan_engine",
                "trend",
                "trading",
                "signal",
                "frequency",
                "ai",
                "risk",
                "liquidity",
                "backtest",
            ]

            missing_sections = [
                section for section in required_sections if section not in config
            ]
            if missing_sections:
                raise ValueError(
                    f"策略配置文件缺少必需的配置节: {missing_sections}\n"
                    f"请参考 config/strategies/default_chan.yaml"
                )

            return config

        except yaml.YAMLError as e:
            raise yaml.YAMLError(
                f"策略配置文件YAML格式错误: {config_path.absolute()}\n{e}"
            )

    @property
    def symbol_list(self) -> list[str]:
        """获取交易品种列表

        Returns:
            交易品种符号列表，如 ["BTC/USDT", "ETH/USDT"]
        """
        return [s.strip() for s in self.symbols.split(",") if s.strip()]

    @property
    def database_url(self) -> str:
        """获取数据库连接URL

        Returns:
            PostgreSQL异步连接URL
        """
        return f"postgresql+asyncpg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"

    @property
    def exchange_api_config(self) -> dict[str, str]:
        """获取当前交易所的API配置

        Returns:
            包含api_key/api_secret/passphrase的字典
        """
        if self.exchange_id == "binance":
            return {
                "api_key": self.binance_api_key,
                "secret": self.binance_api_secret,
            }
        elif self.exchange_id == "okx":
            return {
                "api_key": self.okx_api_key,
                "secret": self.okx_api_secret,
                "password": self.okx_passphrase,
            }
        else:
            raise ValueError(f"不支持的交易所: {self.exchange_id}")


# 全局单例
settings = Settings()
