"""SuperCon Copilot · 第 3 步：让大模型把 SHAP 结果讲成人话

输入：explain_output.json（上一步产出的归因事实）
输出：explanation.json（结构化解释 + 幻觉自检结果）

用法：
  python llm_explain.py           # 真实调用，需先设置环境变量 LLM_API_KEY
  python llm_explain.py --mock    # 不联网，用假数据跑通流程
"""
import json
import os
import sys

INPUT_FILE = "explain_output.json"
OUTPUT_FILE = "explanation.json"

# 换服务商只需要改这里：DeepSeek / 阿里百炼 / 豆包 都兼容 OpenAI 协议
BASE_URL = "https://api.deepseek.com/v1"
MODEL_NAME = "deepseek-chat"

SYSTEM_PROMPT = """你是材料学助手。规则：
1. 只能使用用户给出的特征名和数值来解释，禁止引入任何外部知识。
2. 禁止出现用户没给出的特征名、材料名、文献或实验结论。
3. 每个 drive 的 magnitude 必须与给出的 shap 值完全一致，不得改写。
4. 只输出 JSON，不要任何解释性前后缀。"""

USER_TEMPLATE = """模型对这一材料的临界温度预测：{pred:.1f} K（实测值 {obs:.1f} K）

模型归因（SHAP 值，单位 K；正值把预测推高，负值把预测拉低）：
{shap_block}

请输出 JSON：
{{
  "summary": "一句话说明这个预测主要由什么决定",
  "drivers": [
    {{"feature": "特征名", "direction": "推高或拉低", "magnitude": 数值}}
  ],
  "caveat": "这个预测最需要警惕的不确定性来源"
}}"""


def build_user_prompt(sample):
    shap_block = "\n".join(
        "- %s: %+.2f K (%s)" % (d["feature"], d["shap"], d["direction"])
        for d in sample["top_features"]
    )
    return USER_TEMPLATE.format(
        pred=sample["predicted_Tc"],
        obs=sample["observed_Tc"],
        shap_block=shap_block,
    )


def call_llm(user_prompt):
    """真实调用大模型"""
    from openai import OpenAI

    client = OpenAI(
        api_key=os.getenv("LLM_API_KEY"),
        base_url=BASE_URL,
    )
    resp = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.2,
    )
    return json.loads(resp.choices[0].message.content)


def mock_llm(sample):
    """不联网的假响应，用来先跑通流程、验证校验逻辑"""
    return {
        "summary": "（mock）该材料的预测值主要由特征贡献最大的那一项决定。",
        "drivers": [
            {"feature": d["feature"], "direction": d["direction"], "magnitude": d["shap"]}
            for d in sample["top_features"]
        ],
        "caveat": "（mock）样本量有限，模型对单一特征依赖较强。",
    }


def check_hallucination(explanation, sample):
    """核心校验：解释里提到的特征必须真的在 SHAP 结果里，数值不能篡改"""
    allowed = {d["feature"]: d["shap"] for d in sample["top_features"]}
    drivers = explanation.get("drivers", [])

    bad_features = [d["feature"] for d in drivers if d["feature"] not in allowed]
    bad_values = [
        d["feature"]
        for d in drivers
        if d["feature"] in allowed and abs(d["magnitude"] - allowed[d["feature"]]) > 0.01
    ]
    return {
        "feature_error": len(bad_features),
        "value_error": len(bad_values),
        "unknown_features": bad_features,
        "tampered_values": bad_values,
        "pass": not bad_features and not bad_values,
    }


def main():
    use_mock = "--mock" in sys.argv

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        samples = json.load(f)

    if not use_mock and not os.getenv("LLM_API_KEY"):
        print("未检测到 LLM_API_KEY，用 --mock 先跑通流程：")
        print("  python llm_explain.py --mock")
        return

    results = []
    for i, sample in enumerate(samples):
        prompt = build_user_prompt(sample)
        explanation = mock_llm(sample) if use_mock else call_llm(prompt)
        check = check_hallucination(explanation, sample)

        results.append({
            "sample_index": i,
            "predicted_Tc": sample["predicted_Tc"],
            "observed_Tc": sample["observed_Tc"],
            "explanation": explanation,
            "check": check,
        })

        print("\n===== 样本 %d =====" % i)
        print("预测 %.2f K / 实测 %.2f K" % (sample["predicted_Tc"], sample["observed_Tc"]))
        print(json.dumps(explanation, ensure_ascii=False, indent=2))
        print("校验：%s" % ("通过" if check["pass"] else "未通过 %s" % check))

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    passed = sum(1 for r in results if r["check"]["pass"])
    print("\n幻觉校验通过 %d / %d 条，结果已写入 %s" % (passed, len(results), OUTPUT_FILE))


if __name__ == "__main__":
    main()
