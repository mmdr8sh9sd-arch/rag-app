import json
import dashscope
from dashscope import Generation

# 请替换为你的真实API Key
dashscope.api_key = "sk-ws-H.EDPPIHX.XfqX.MEYCIQCXCKd9wGx46VvGINsXAJ9iUlatmu9We_atlaE68MYJsAIhAKJ2wwpmww0WqEiu-jVRAwF7TF80Serb4eRqRxwJ8Mma"

# ========== 1. 定义真实的工具函数 ==========
def get_weather(city: str) -> str:
    """模拟一个查询天气的函数，实际可替换为调用真实的天气API"""
    mock_weather_data = {
        "北京": "晴朗，26°C，湿度40%",
        "上海": "多云，28°C，湿度65%",
        "杭州": "小雨，22°C，湿度80%",
    }
    return mock_weather_data.get(city, f"抱歉，暂时无法获取{city}的天气信息。")

# ========== 2. 定义工具的"说明书"（JSON Schema）==========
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

# ========== 3. 模拟用户提问 ==========
messages = [
    {"role": "system", "content": "你是一个智能助手，可以调用工具来回答用户问题。"},
    {"role": "user", "content": "你好，请问杭州今天的天气怎么样？我想去西湖散步。"},
]

# ========== 4. 第一次调用模型 ==========
print("🤖 模型思考中...")
first_response = Generation.call(
    model='qwen-plus',
    messages=messages,
    tools=tools,
    result_format='message'
)

assistant_message = first_response.output.choices[0].message

# ========== 5. 检查模型是否决定调用工具 ==========
if assistant_message.tool_calls:
    print(f"🔧 模型决定调用工具: {assistant_message.tool_calls}")

    messages.append(assistant_message)

    for tool_call in assistant_message.tool_calls:
        func_name = tool_call['function']['name']
        func_args = json.loads(tool_call['function']['arguments'])

        print(f"   📞 调用函数: {func_name}, 参数: {func_args}")

        if func_name == "get_weather":
            function_result = get_weather(**func_args)
        else:
            function_result = f"错误：未知工具 {func_name}"

        messages.append({
            "role": "tool",
            "tool_call_id": tool_call['id'],
            "content": function_result,
        })

    # ========== 6. 第二次调用模型：生成最终答案 ==========
    print("🤖 模型整合信息中...")
    second_response = Generation.call(
        model='qwen-plus',
        messages=messages,
        result_format='message'
    )
    final_answer = second_response.output.choices[0].message.content
    print(f"\n✅ 最终回答：{final_answer}")

else:
    print(f"💬 模型直接回答：{assistant_message.content}")