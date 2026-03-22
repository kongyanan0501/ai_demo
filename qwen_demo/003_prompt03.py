#!/usr/bin/env python3
###金融信息文本匹配

import os
from openai import OpenAI


def analyse(user_query):
    client = OpenAI(
        # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx"
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )

    system_prompt = """请严格遵循每一条任务规则，完成句子对语义关联判断任务。注意参考例子：
任务规则：
1.对每组句子对进行判断，两句话语义相关、主题一致则输出 “是”，无关则输出 “不是”。
2.最终只输出一个 JSON 数组，格式严格为：["是","不是","是"] 这种形式。
3.不允许添加任何解释、序号、标点以外的文字，只返回数组本身。
4.结果顺序必须与输入句子对顺序完全一致。

例子：
待判断句子对：
1.（“股票市场今日大涨，投资者乐观。”，“持续上涨的市场让投资者感到满意。”）
2.（“油价大幅下跌，能源公司面临挑战。”，“未来智能城市的建设趋势愈发明显。”）
3.（“利率上升，影响房地产市场。”，“高利率对房地产业有一定冲击。”）

模型正常输出结果就是：
["是","不是","是"]

    """

    completion = client.chat.completions.create(
        # 模型列表：https://help.aliyun.com/zh/model-studio/getting-started/models
        model="qwen-plus",
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": user_query,
            },
        ],
    )
    return completion.choices[0].message.content


user_query = input("请输入您要分类的内容：")

print(analyse(user_query))
