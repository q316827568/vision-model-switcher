# Vision Model Switcher

视觉模型自动切换器 - 当免费额度用完后自动切换到下一个可用的视觉模型。

## 功能

- 🔄 自动检测视觉模型可用性
- 💰 优先使用最便宜的模型
- 🔧 支持 3 个主流平台：千问、豆包、混元
- ⚡ 一键切换，自动更新配置

## 支持的视觉模型

| 模型 | 价格 | 免费额度 |
|------|------|----------|
| qwen-vl-plus | ¥0.0008/千tokens | 100万tokens |
| doubao-1-5-vision-pro | ¥0.003/千tokens | 新用户免费 |
| hunyuan-vision | ¥0.008/千tokens | 100万tokens |

## 安装

将 `scripts/` 目录下的脚本复制到 `~/.hermes/scripts/` 即可使用。

## 使用方法

```bash
# 检查所有模型
python3 vision_model_switcher.py --check

# 自动切换到最便宜的可用模型
python3 vision_model_switcher.py

# 配置 API key
python3 vision_api_config.py set qwen sk-你的key
```

## License

MIT
