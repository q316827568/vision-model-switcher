#!/usr/bin/env python3
"""
视觉模型 API Key 配置助手
帮助配置多个视觉模型的 API keys，实现自动切换
"""

import os
import yaml
from pathlib import Path

CONFIG_PATH = Path.home() / ".hermes" / "config.yaml"

# 各平台的 API key 获取地址
PLATFORM_INFO = {
    "qwen": {
        "name": "阿里千问 (通义千问)",
        "env_var": "DASHSCOPE_API_KEY",
        "url": "https://dashscope.console.aliyun.com/apiKey",
        "models": ["qwen-vl-plus", "qwen-vl-max"],
        "price": "¥0.0008-0.02/千tokens",
        "free_quota": "100万tokens",
    },
    "doubao": {
        "name": "字节豆包",
        "env_var": "DOUBAO_API_KEY",
        "url": "https://console.volcengine.com/ark/region:ark+cn-beijing/apiKey",
        "models": ["doubao-1-5-vision-pro-32k-250115"],
        "price": "¥0.003/千tokens",
        "free_quota": "新用户免费额度",
    },
    "hunyuan": {
        "name": "腾讯混元",
        "env_var": "HUNYUAN_API_KEY",
        "url": "https://console.cloud.tencent.com/cam/capi",
        "models": ["hunyuan-vision"],
        "price": "¥0.008/千tokens",
        "free_quota": "100万tokens",
    },
}


def load_config():
    """加载配置文件"""
    with open(CONFIG_PATH) as f:
        return yaml.safe_load(f)


def save_config(config):
    """保存配置文件"""
    with open(CONFIG_PATH, "w") as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)


def configure_api_key(provider_name, api_key):
    """配置 API key 到 providers 和 auxiliary.vision"""
    config = load_config()
    
    # 确保 providers 存在
    if "providers" not in config:
        config["providers"] = {}
    
    # 更新或创建 provider 配置
    if provider_name not in config["providers"]:
        config["providers"][provider_name] = {}
    
    config["providers"][provider_name]["api_key"] = api_key
    
    # 如果是当前使用的 vision provider，也更新 auxiliary.vision
    vision = config.get("auxiliary", {}).get("vision", {})
    if vision.get("provider") == provider_name:
        config["auxiliary"]["vision"]["api_key"] = api_key
    
    save_config(config)
    return True


def get_current_api_key(provider_name):
    """获取当前配置的 API key"""
    config = load_config()
    
    # 从 providers 中获取
    provider = config.get("providers", {}).get(provider_name, {})
    if provider.get("api_key"):
        return provider["api_key"]
    
    # 从 auxiliary.vision 中获取
    vision = config.get("auxiliary", {}).get("vision", {})
    if vision.get("provider") == provider_name:
        return vision.get("api_key", "")
    
    return ""


def show_config_status():
    """显示当前配置状态"""
    print("=" * 70)
    print("视觉模型 API Keys 配置状态")
    print("=" * 70)
    print()
    
    for provider, info in PLATFORM_INFO.items():
        api_key = get_current_api_key(provider)
        if api_key:
            # 显示部分 API key（隐藏中间部分）
            masked_key = f"{api_key[:8]}...{api_key[-4:]}" if len(api_key) > 12 else "***"
            status = f"✅ 已配置 ({masked_key})"
        else:
            status = "❌ 未配置"
        
        print(f"{info['name']}")
        print(f"  状态: {status}")
        print(f"  价格: {info['price']}")
        print(f"  免费额度: {info['free_quota']}")
        print(f"  获取 API key: {info['url']}")
        print()
    
    print("=" * 70)
    print("提示: 使用以下命令配置 API key:")
    print("  python3 vision_api_config.py set <provider> <api_key>")
    print("  例如: python3 vision_api_config.py set qwen sk-xxxxxxxxxxxxx")
    print("=" * 70)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        show_config_status()
        sys.exit(0)
    
    command = sys.argv[1]
    
    if command == "set" and len(sys.argv) >= 4:
        provider = sys.argv[2]
        api_key = sys.argv[3]
        
        if provider not in PLATFORM_INFO:
            print(f"❌ 未知的 provider: {provider}")
            print(f"   可用的 providers: {', '.join(PLATFORM_INFO.keys())}")
            sys.exit(1)
        
        print(f"配置 {PLATFORM_INFO[provider]['name']} API key...")
        success = configure_api_key(provider, api_key)
        
        if success:
            print("✅ 配置成功！")
            print()
            print("现在可以运行以下命令自动切换到最便宜的可用模型:")
            print("  python3 vision_model_switcher.py")
        else:
            print("❌ 配置失败")
    
    elif command == "status":
        show_config_status()
    
    else:
        print("用法:")
        print("  python3 vision_api_config.py                    # 显示配置状态")
        print("  python3 vision_api_config.py status             # 显示配置状态")
        print("  python3 vision_api_config.py set <provider> <api_key>  # 配置 API key")
        print()
        print("可用的 providers:")
        for provider, info in PLATFORM_INFO.items():
            print(f"  {provider:<10} - {info['name']}")
