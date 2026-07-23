import dashscope

dashscope.api_key = "sk-ws-H.EDPPIHX.XfqX.MEYCIQCXCKd9wGx46VvGINsXAJ9iUlatmu9We_atlaE68MYJsAIhAKJ2wwpmww0WqEiu-jVRAwF7TF80Serb4eRqRxwJ8Mma"  # 记得替换

# 初始化对话历史（系统提示词设定角色）
messages = [
    {"role": "system", "content": "你是一个幽默风趣的旅行顾问，喜欢用比喻来介绍景点。"}
]

print("旅行顾问已上线（输入 'exit' 退出）")

while True:
    user_input = input("\n我: ")
    if user_input.lower() == 'exit':
        break
    
    # 将用户问题加入历史
    messages.append({"role": "user", "content": user_input})
    
    response = dashscope.Generation.call(
        model='qwen-plus',
        messages=messages,
        result_format='message'
    )
    
    assistant_reply = response.output.choices[0].message.content
    print(f"AI: {assistant_reply}")
    
    # 将AI回复加入历史（关键！）
    messages.append({"role": "assistant", "content": assistant_reply})