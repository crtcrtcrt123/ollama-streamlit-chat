# Ollama Streamlit Chat

基于 Streamlit 的 Ollama 模型聊天界面，支持流式输出。

## 快速开始

```bash
pip install -r requirements.txt
streamlit run app.py
```

确保 Ollama 已在本地运行（默认 `localhost:11434`）。

## 功能

- 自动检测 Ollama 中已安装的模型
- 流式对话输出
- 自定义 System Prompt
- Temperature 调节
- 对话历史管理
