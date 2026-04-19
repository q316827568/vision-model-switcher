#!/usr/bin/env python3
"""
视觉模型自动切换器
当免费额度用完时自动切换到下一个可用的视觉模型
"""

import os
import yaml
import requests
from pathlib import Path

CONFIG_PATH = Path.home() / ".hermes" / "config.yaml"

# 视觉模型配置（按免费额度优先级排序）
# 价格越低越优先
VISION_MODELS = [
    {
        "name": "qwen-vl-plus",
        "provider": "qwen",
        "model": "qwen-vl-plus",
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "price": 0.0008,  # 最便宜
        "free_quota": "100万tokens",
    },
    {
        "name": "doubao-1-5-vision-pro",
        "provider": "doubao", 
        "model": "doubao-1-5-vision-pro-32k-250115",
        "base_url": "https://ark.cn-beijing.volces.com/api/v3",
        "price": 0.003,
        "free_quota": "新用户免费额度",
    },
    {
        "name": "hunyuan-vision",
        "provider": "hunyuan",
        "model": "hunyuan-vision",
        "base_url": "https://api.hunyuan.cloud.tencent.com/v1",
        "price": 0.008,
        "free_quota": "100万tokens",
    },
    {
        "name": "qwen-vl-max",
        "provider": "qwen",
        "model": "qwen-vl-max",
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "price": 0.02,
        "free_quota": "与qwen-vl-plus共享",
    },
]


def load_config():
    """加载配置文件"""
    with open(CONFIG_PATH) as f:
        return yaml.safe_load(f)


def save_config(config):
    """保存配置文件"""
    with open(CONFIG_PATH, "w") as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)


def get_current_vision_model():
    """获取当前配置的视觉模型"""
    try:
        config = load_config()
        vision = config.get("auxiliary", {}).get("vision", {})
        return vision.get("model", "unknown")
    except:
        return "unknown"


def get_vision_api_key(provider_name):
    """从配置中获取视觉模型 API key"""
    try:
        config = load_config()
        vision = config.get("auxiliary", {}).get("vision", {})
        
        # 如果当前 vision 配置中有 api_key
        if vision.get("provider") == provider_name and vision.get("api_key"):
            return vision["api_key"]
        
        # 尝试从 providers 中获取
        provider = config.get("providers", {}).get(provider_name, {})
        return provider.get("api_key", "")
    except:
        return ""


def check_api_health(model_config):
    """检查 API 是否可用（免费额度是否用完）"""
    api_key = get_vision_api_key(model_config["provider"])
    
    if not api_key:
        return False, "No API key configured"
    
    try:
        # 发送一个简单请求测试（获取模型列表）
        resp = requests.get(
            f"{model_config['base_url'].rstrip('/')}/models",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=10
        )
        
        if resp.status_code == 200:
            return True, "✅ Available"
        elif resp.status_code == 402:
            return False, "❌ Quota exceeded"
        elif resp.status_code == 401:
            return False, "❌ Invalid API key"
        elif resp.status_code == 429:
            return False, "❌ Rate limited"
        else:
            return True, f"⚠️ Status {resp.status_code}"
    except requests.exceptions.Timeout:
        return False, "❌ Timeout"
    except requests.exceptions.ConnectionError:
        return False, "❌ Connection failed"
    except Exception as e:
        return False, f"❌ Error: {str(e)[:30]}"


def switch_vision_model(model_config):
    """切换视觉模型"""
    try:
        config = load_config()
        api_key = get_vision_api_key(model_config["provider"])
        
        if not api_key:
            return False, f"No API key for {model_config['provider']}"
        
        # 更新 auxiliary.vision 配置
        if "auxiliary" not in config:
            config["auxiliary"] = {}
        
        config["auxiliary"]["vision"] = {
            "provider": model_config["provider"],
            "model": model_config["model"],
            "base_url": model_config["base_url"],
            "api_key": api_key,
            "timeout": 120,
            "download_timeout": 30,
        }
        
        save_config(config)
        return True, f"✅ Switched to {model_config['name']}"
    except Exception as e:
        return False, f"❌ Failed: {str(e)}"


def auto_switch_vision():
    """自动切换到可用的视觉模型"""
    print("🔍 检查视觉模型可用性...\n")
    
    current_model = get_current_vision_model()
    print(f"当前模型: {current_model}\n")
    
    for model in VISION_MODELS:
        available, status = check_api_health(model)
        print(f"  {status:20} {model['name']:25} (¥{model['price']}/千tokens, {model['free_quota']})")
        
        if available:
            if current_model != model["model"]:
                print(f"\n🔄 切换视觉模型: {current_model} → {model['name']}")
                success, msg = switch_vision_model(model)
                print(msg)
                if success:
                    print(f"\n💡 现在使用 {model['name']}，价格为 ¥{model['price']}/千tokens")
            else:
                print(f"\n✅ 已在使用: {model['name']}")
            return model
    
    print("\n❌ 所有视觉模型都不可用")
    return None


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="视觉模型自动切换器")
    parser.add_argument("--check", "-c", action="store_true", help="只检查不切换")
    parser.add_argument("--switch", "-s", type=str, help="切换到指定模型")
    parser.add_argument("--list", "-l", action="store_true", help="列出所有模型")
    parser.add_argument("--status", action="store_true", help="显示当前状态")
    
    args = parser.parse_args()
    
    if args.list:
        print("可用视觉模型（按性价比排序）:\n")
        print(f"{'序号':<4} {'模型名称':<30} {'价格':<15} {'免费额度'}")
        print("-" * 70)
        for i, m in enumerate(VISION_MODELS, 1):
            print(f"{i:<4} {m['name']:<30} ¥{m['price']:<14} {m['free_quota']}")
    elif args.check:
        print("检查所有视觉模型...\n")
        for model in VISION_MODELS:
            available, status = check_api_health(model)
            print(f"  {status:20} {model['name']}")
    elif args.switch:
        model_name = args.switch
        model = next((m for m in VISION_MODELS if m["name"] == model_name or m["model"] == model_name), None)
        if model:
            success, msg = switch_vision_model(model)
            print(msg)
        else:
            print(f"❌ 未找到模型: {model_name}")
            print("   可用模型:", ", ".join(m["name"] for m in VISION_MODELS))
    elif args.status:
        current = get_current_vision_model()
        print(f"当前视觉模型: {current}")
    else:
        auto_switch_vision()
