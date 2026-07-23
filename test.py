import dashscope

# 1. 设置你的API Key
dashscope.api_key = "sk-ws-H.EDPPIHX.XfqX.MEYCIQCXCKd9wGx46VvGINsXAJ9iUlatmu9We_atlaE68MYJsAIhAKJ2wwpmww0WqEiu-jVRAwF7TF80Serb4eRqRxwJ8Mma"

# 2. 定义对话消息
messages = [
    {"role": "system", "content": "你是一个乐于助人的助手。"},
    {"role": "user", "content": "请用一句话介绍你自己。"}
]

# 3. 调用模型
response = dashscope.Generation.call(
    model='qwen-plus',  # 推荐用这个平衡速度和能力的模型
    messages=messages,
    result_format='message'
)

# 4. 打印回复
print(response.output.choices[0].message.content)