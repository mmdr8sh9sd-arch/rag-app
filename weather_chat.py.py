import json
import dashscope
from dashscope import Generation

dashscope.api_key = "sk-ws-H.EDPPIHX.XfqX.MEYCIQCXCKd9wGx46VvGINsXAJ9iUlatmu9We_atlaE68MYJsAIhAKJ2wwpmww0WqEiu-jVRAwF7TF80Serb4eRqRxwJ8Mma"

# ========== 工具函数 ==========
def get_weather(city: str) -> str:
    mock_weather_data = {
        "北京": "晴朗，26°C，湿度40%",
        "上海": "多云，28°C，湿度65%",
        "杭州": "小雨，22°C，湿度80%",
    }
    return mock_weather_data.get(city, f"抱歉，暂时无法获取{city}的天气信息。")

# ========== 工具说明书 ==========
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "获取指定城市的实时天气信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名称，如：北京、上海",
                    }
                },
                "required": ["city"],
            },
        },
    }
]

# ========== 多轮对话主程序 ==========
messages = [
    {"role": "system", "content": "你是一个智能旅行助手，可以调用工具查询天气。回答要亲切、有用。"}
]

print("-" * 40)
print("🌤️ 智能旅行助手已上线（支持查天气）")
print("输入 'exit' 退出对话")
print("-" * 40)

while True:
    user_input = input("\n👤 我: ")
    if user_input.lower() == 'exit':
        print("👋 再见，祝你旅途愉快！")
        break

    # 将用户问题加入历史
    messages.append({"role": "user", "content": user_input})

    # 第一次调用：判断是否需要调用工具
    first_response = Generation.call(
        model='qwen-plus',
        messages=messages,
        tools=tools,
        result_format='message'
    )

    assistant_message = first_response.output.choices[0].message

    # 如果模型决定调用工具
    if assistant_message.tool_calls:
        print("🔧 正在查询天气...")
        messages.append(assistant_message)

        for tool_call in assistant_message.tool_calls:
            func_name = tool_call['function']['name']
            func_args = json.loads(tool_call['function']['arguments'])

            if func_name == "get_weather":
                function_result = get_weather(**func_args)
            else:
                function_result = f"错误：未知工具 {func_name}"

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call['id'],
                "content": function_result,
            })

        # 第二次调用：生成最终答案
        second_response = Generation.call(
            model='qwen-plus',
            messages=messages,
            result_format='message'
        )
        final_answer = second_response.output.choices[0].message.content
        print(f"🤖 助手: {final_answer}")

        # 把助手的回复也加入历史（保持记忆）
        messages.append({"role": "assistant", "content": final_answer})

    else:
        # 不需要调用工具，直接输出回复
        reply = assistant_message.content
        print(f"🤖 助手: {reply}")
        messages.append({"role": "assistant", "content": reply})