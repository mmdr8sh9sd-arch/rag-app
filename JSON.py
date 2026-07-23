import dashscope
import json

dashscope.api_key = "sk-ws-H.EDPPIHX.XfqX.MEYCIQCXCKd9wGx46VvGINsXAJ9iUlatmu9We_atlaE68MYJsAIhAKJ2wwpmww0WqEiu-jVRAwF7TF80Serb4eRqRxwJ8Mma"

response = dashscope.Generation.call(
    model='qwen-plus',
    messages=[
        {"role": "system", "content": "你是一个信息提取专家，请务必只返回JSON格式，不要包含其他文字。"},
        {"role": "user", "content": "提取这段话中的姓名、职位和城市：'张伟是杭州分公司的技术总监，常驻杭州。'"}
    ],
    result_format='message'
)

# 解析返回的JSON并美化打印
try:
    data = json.loads(response.output.choices[0].message.content)
    print(json.dumps(data, indent=2, ensure_ascii=False))
except:
    print("模型未返回标准JSON，原始内容如下：")
    print(response.output.choices[0].message.content)