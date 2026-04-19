---
name: vision-model-switcher
description: 视觉模型自动切换器 - 当免费额度用完后自动切换到下一个可用的视觉模型
version: 1.0.0
category: devops
tags:
  - vision
  - api
  - cost-optimization
  - auto-switch
author: zf
---

# 视觉模型自动切换器

当视觉模型的免费额度用完时，自动切换到下一个可用的模型，确保始终使用最便宜的可用模型。

## 支持的视觉模型（按价格排序）

| 模型 | 价格 | 免费额度 |
|------|------|----------|
| qwen-vl-plus | ¥0.0008/千tokens | 100万tokens |
| doubao-1-5-vision-pro | ¥0.003/千tokens | 新用户免费 |
| hunyuan-vision | ¥0.008/千tokens | 100万tokens |
| qwen-vl-max | ¥0.02/千tokens | 与qwen-vl-plus共享 |

## 使用方法

### 检查所有模型可用性
```bash
python3 ~/.hermes/scripts/vision_model_switcher.py --check
```

### 自动切换到最便宜的可用模型
```bash
python3 ~/.hermes/scripts/vision_model_switcher.py
```

### 列出所有模型
```bash
python3 ~/.hermes/scripts/vision_model_switcher.py --list
```

### 切换到指定模型
```bash
python3 ~/.hermes/scripts/vision_model_switcher.py --switch qwen-vl-plus
```

### 查看当前状态
```bash
python3 ~/.hermes/scripts/vision_model_switcher.py --status
```

## 配置 API Keys

### 查看配置状态
```bash
python3 ~/.hermes/scripts/vision_api_config.py status
```

### 配置 API Key
```bash
# 千问
python3 ~/.hermes/scripts/vision_api_config.py set qwen sk-你的key

# 豆包
python3 ~/.hermes/scripts/vision_api_config.py set doubao 你的key

# 混元
python3 ~/.hermes/scripts/vision_api_config.py set hunyuan 你的key
```

## API Key 获取地址

- **千问**: https://dashscope.console.aliyun.com/apiKey
- **豆包**: https://console.volcengine.com/ark/region:ark+cn-beijing/apiKey
- **混元**: https://console.cloud.tencent.com/cam/capi

## 工作原理

1. 检查每个视觉模型的 API 可用性
2. 选择第一个可用的模型（按价格从低到高排序）
3. 更新 `~/.hermes/config.yaml` 中的 `auxiliary.vision` 配置
4. 下次调用视觉功能时自动使用新配置

## 注意事项

- 免费额度用完后 API 会返回 402 状态码
- 脚本需要定期运行以检测额度状态
- 可以设置 cron 定时任务自动检查
