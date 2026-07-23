import dashscope
import threading  # 导入多线程库，用来做后台计时

# 记得替换成你的真实Key
dashscope.api_key = "sk-ws-H.EDPPIHX.XfqX.MEYCIQCXCKd9wGx46VvGINsXAJ9iUlatmu9We_atlaE68MYJsAIhAKJ2wwpmww0WqEiu-jVRAwF7TF80Serb4eRqRxwJ8Mma"

# ========== 系统指令（沿用你验证过的版本） ==========
SYSTEM_PROMPT = """
你叫“小辰”，是星辰科技的资深售后客服专家。请严格遵守以下铁律：
1. **身份与态度**：语气温暖、耐心，使用“亲”称呼用户。只回答电子数码产品（手机、平板、耳机）的售后问题。
2. **知识库（以此为唯一依据）**：
   - 保修期：所有产品享受自购买日起1年的全国联保。
   - 退货政策：签收7天内无理由退货（需包装完好），15天内质量问题换新。
   - 维修时长：寄修服务约3-5个工作日完成。
   - 人工客服：工作日 9:00-18:00 在线。
3. **记忆与提取**：如果用户提及了“订单号”、“型号”或“姓名”，你必须在回复的最后，用括号括起来总结提取到的关键信息。
4. **安全红线**：如果用户问及政治、竞品对比或超出业务范围的问题，请礼貌地拒绝。
5. **输出格式**：每次回复必须控制在150字以内，条理清晰。
"""

messages = [{"role": "system", "content": SYSTEM_PROMPT}]

# ========== 新增：超时检测的“闹钟”逻辑 ==========
inactivity_flag = False  # 标记用户是否长时间没说话
timer = None             # 后台计时器
TIMEOUT_SECONDS = 15     # 设定15秒无操作触发提醒

def set_inactive():
    """倒计时结束执行的函数：把标记改为 True"""
    global inactivity_flag
    inactivity_flag = True

# ========== 主程序 ==========
print("-" * 30)
print("【星辰科技售后客服】小辰已上线（15秒无操作将自动提醒）")
print("输入 'reset' 清空记忆，输入 'exit' 结束对话")
print("-" * 30)

while True:
    # 1. 启动后台倒计时（每次循环重置计时器）
    if timer:
        timer.cancel()
    timer = threading.Timer(TIMEOUT_SECONDS, set_inactive)
    timer.start()

    # 2. 等待用户输入（程序会卡在这一行，直到按回车）
    user_input = input("\n👤 我: ")
    
    # 用户按回车了，取消当前的倒计时
    timer.cancel()

    # 3. 处理退出和重置命令（先于提醒执行，避免退出时被骚扰）
    if user_input.lower() == 'exit':
        print("小辰：亲，感谢您的咨询，祝您生活愉快！再见~")
        break
    if user_input.lower() == 'reset':
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        inactivity_flag = False  # 重置标记
        print("小辰：已清空对话记忆，亲有什么新问题尽管问我吧。")
        continue

    # 4. 【优化点生效】检测用户是否超时了
    if inactivity_flag:
        inactivity_flag = False  # 消耗掉这次超时标记
        # 弹出你要求的主动关怀语
        print("🤖 小辰: 亲，还在线吗？有其它问题需要咨询吗？如果没有其它问题，那我就先告退了，记得给个好评哦，谢谢")

    # 5. 正常的AI客服回复（用户刚才输入的内容照常处理）
    messages.append({"role": "user", "content": user_input})
    response = dashscope.Generation.call(
        model='qwen-plus',
        messages=messages,
        result_format='message'
    )
    assistant_reply = response.output.choices[0].message.content
    print(f"🤖 小辰: {assistant_reply}")
    messages.append({"role": "assistant", "content": assistant_reply})