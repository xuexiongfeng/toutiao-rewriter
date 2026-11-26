import streamlit as st
import requests
import json
API_KEY = st.secrets["DEEPSEEK_API_KEY"]
def ask_ai(system_text, user_text):
    url = "https://api.deepseek.com/chat/completions"
    headers = {"Authorization": "Bearer " + API_KEY, "Content-Type": "application/json"}
    data = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": system_text},
            {"role": "user", "content": user_text},
        ],
    }
    resp = requests.post(url, headers=headers, json=data, timeout=60)
    reply = resp.json()["choices"][0]["message"]["content"]
    reply = reply.replace("```json", "").replace("```", "").strip()
    return json.loads(reply)
st.title("头条改写助手")
topic = st.text_input("选题是：", "iPhone 18 明春发")
points = st.text_area("要点（用逗号隔开）：", "苹果确认明春发，标准版改期，老机型还能再战2年")
if st.button("生成改写助手"):
    with st.spinner("AI 正在写标题、提纲和封面建议…"):
        titles = ask_ai(
            "你是一个头条标题编辑。从下面 6 种公式里选 3 种不同的：1 人物冲突、2 数字反差、3 和你有关、4 提问悬念、5 对比、6 盘点实用。每个标题 20-30 个字，关键词放前 10 个字。只返回 JSON，不要多余文字，格式：{\"titles\": [\"标题1\", \"标题2\", \"标题3\"]}",
            "选题：" + topic,
        )
        st.subheader("3 个标题")
        for t in titles["titles"]:
            st.write("• " + t)
        outline = ask_ai(
            "你是一个头条写手。给一个开头句、3 个提纲点、一个结尾句。只返回 JSON，不要多余文字，格式：{\"opening\": \"开头\", \"outline\": [\"提纲1\", \"提纲2\", \"提纲3\"], \"ending\": \"结尾\"}",
            "选题：" + topic + "\n要点：" + points,
        )
        st.subheader("改写提纲")
        st.write("开头：" + outline["opening"])
        for o in outline["outline"]:
            st.write("• " + o)
        st.write("结尾：" + outline["ending"])
        cover = ask_ai(
            "你是一个头条封面编辑。按下面的优先级选一种封面：1 真人特写、2 产品或截图、3 对比或数据图、4 AI 科技风（只能排最后）。封面短句不超过 8 个字，关键词放前面。给出找图用的 3 个英文关键词，并用一句话说为什么这样选。只返回 JSON，不要多余文字，格式：{\"cover_type\": \"真人特写\", \"cover_text\": \"封面短句\", \"image_keywords\": \"keyword1, keyword2, keyword3\", \"reason\": \"为什么这样选\"}",
            "选题：" + topic + "\n标题：" + titles["titles"][0],
        )
        st.subheader("封面建议")
        st.write("封面类型：" + cover["cover_type"])
        st.write("封面短句：" + cover["cover_text"])
        st.write("找图关键词：" + cover["image_keywords"])
        st.write("为什么：" + cover["reason"])
        if len(cover["cover_text"]) > 8:
            st.warning("封面短句超过 8 个字，改短一点再用")
        if cover["cover_type"] == "AI 科技风":
            st.warning("AI 科技风排最后，尽量换成真人特写或产品截图")
        with open("rewrite.txt", "a", encoding="utf-8") as f:
            f.write(topic + "：" + titles["titles"][0] + " / " + cover["cover_type"] + " / " + cover["cover_text"] + "\n")
        st.success("已保存到 rewrite.txt")