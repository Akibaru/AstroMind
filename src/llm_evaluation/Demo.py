import os
import requests
import json

#直接在代码中替换下面的API_KEY
#API_KEY = os.environ.get("ZHIPUAI_API_KEY", "YOUR_ACTUAL_API_KEY")
API_KEY = "xxx"
BASE_URL = "https://open.bigmodel.cn/api/paas/v4/chat/completions"


def ask_glm_4(prompt: str, temperature: float = 0.7) -> str:
    """
    调用智谱AI GLM-4 大语言模型 API。

    参数:
        prompt (str): 您想问模型的问题或指令。
        temperature (float): 控制模型创造力的参数，介于0和1之间。
                           数值越高，回答越随机、越有创造性。
                           数值越低，回答越确定、越保守。
    返回:
        str: 模型返回的回答文本。如果出错则返回错误信息。
    """
    if not API_KEY or API_KEY == "YOUR_ACTUAL_API_KEY":
        return "错误：请先设置您的智谱AI API Key。"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"
    }

    payload = {
        "model": "glm-4-flash-250414",   #在此处替换所选模型名称
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": temperature
    }

    # 定义一个代理设置，显式地禁用代理; 这将告诉requests库不要使用系统环境中配置的任何代理
    proxies = {
        "http": None,
        "https": None,
    }

    try:
        # 在请求中加入 proxies=proxies 参数来禁用代理
        response = requests.post(BASE_URL, headers=headers, data=json.dumps(payload), timeout=30, proxies=proxies)
        response.raise_for_status()  # 如果HTTP请求返回了不成功的状态码，则抛出HTTPError异常

        response_json = response.json()

        # 检查返回的数据结构是否符合预期
        if "choices" in response_json and len(response_json["choices"]) > 0:
            content = response_json["choices"][0].get("message", {}).get("content")
            if content:
                return content.strip()
            else:
                return f"错误：API返回的回答内容为空。\n完整响应: {response_json}"
        else:
            return f"错误：API返回的数据格式不正确。\n完整响应: {response_json}"

    except requests.exceptions.RequestException as e:
        return f"网络请求错误: {e}"
    except json.JSONDecodeError as e:
        return f"解析JSON响应时出错: {e}"
    except Exception as e:
        return f"发生未知错误: {e}"


# --- 主程序入口 ---
if __name__ == "__main__":
    # --- 使用示例 ---
    print("欢迎使用 GLM-4 API 测试脚本！")
    print("---------------------------------")

    # 示例1: 基础提问
    print("正在进行基础提问测试...")
    question = "你好，请你用大概50字介绍一下自己。"
    print(f"-> 提问: {question}")
    answer = ask_glm_4(question)
    print(f"<- 回答: {answer}\n")

    # 示例2: 交互式提问
    print("---------------------------------")
    print("现在您可以自由提问了（输入 '退出' 或 'exit' 来结束程序）:")
    while True:
        user_prompt = input("请输入您的问题: ")
        if user_prompt.lower() in ["退出", "exit"]:
            print("程序已退出。")
            break

        print("模型思考中...")
        response = ask_glm_4(user_prompt)
        print(f"模型回答: {response}\n")