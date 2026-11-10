#!/usr/bin/env python3
"""
Generate source_profiles.json for modules/directory.
Provides accurate 'author' and 'description' for every source.
"""

import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCES_MD = os.path.join(ROOT, "docs/sources-archive/ai-sources.md")
CATALOG_JSON = os.path.join(ROOT, "docs/sources-archive/source-catalog.json")
REGISTRY_JSON = os.path.join(ROOT, "docs/sources-archive/ai-source-registry.json")
EVIDENCE_MD = os.path.join(ROOT, "docs/sources-archive/ai-sources-evidence.md")
OUTPUT_JSON = os.path.join(ROOT, "modules/directory/data/source_profiles.json")

KNOWN_DESCRIPTIONS = {
    "周鸿祎": "360 集团创始人周鸿祎个人账号，深入探讨大模型安全防御、智能体（Agent）实战落地与行业趋势观察。",
    "李继刚": "Prompt 提示词与思考框架专家，分享系统性提示词工程、知识拆解与 Claude 协作方法论。",
    "宝玉": "资深软件架构师，专注高质量 AI 论文与工程文章翻译、大模型编程实操与软件工程提效。",
    "数字生命卡兹克": "知名 AI 独立实践者，长期记录智能体改造、Skill 迭代、多模态创作与真实踩坑经验。",
    "AI产品黄叔": "资深 AI 产品经理，分享转写重试、记忆机制与 Agent 生产级落地工作流。",
    "小胡小胡0009 / 少数派": "少数派知名作者，专注个人 AI 编程验收、界面重做与轻量开发实战经验。",
    "秋芝2046": "知名 AI 视觉创作者，提供从分镜设计、视频生成到智能体自动化粗剪的实战教程。",
    "第四种黑猩猩": "多模态 AI 工作流创作者，探索从搜索、文件到语音与图文生成的个人 Agent 综合玩法。",
    "子墨的Ai工具箱": "AI 效率工具与工作流博主，分享需求澄清、逐步生成与 Skill 复用闭环经验。",
    "3Blue1Brown": "知名数学与科学动画频道，以直观视觉动画深入拆解神经网络、反向传播与注意力机制原理。",
    "Matt Wolfe": "FutureTools 创始人，知名 AI 工具与模型评测博主，持续追踪每周前沿工具与落地体验。",
    "Kevin Stratvert": "前微软产品经理，分享以实际错误与排错为核心的 Codex 编程与自动化办公深度教程。",
    "Simon Willison": "Datasette 创作者、独立 AI 研究者，长期实测 LLM 提示注入、代码生成与本地模型工程技巧。",
    "swyx": "Latent Space 主理人，深度探讨 AI 工程化（AI Engineering）、大模型架构演进与前沿访谈。",
    "swyx / Latent Space": "Latent Space 主理人，深度探讨 AI 工程化（AI Engineering）、大模型架构演进与前沿访谈。",
    "Eugene Yan": "亚马逊应用科学家，系统总结推荐系统、大模型系统设计与机器学习生产级最佳实践。",
    "Dan Shipper": "Every.to 联合创始人，专注 AI 与日常工作流整合、智能写作与深度人机协作访谈。",
    "Ben's Bites": "知名每日 AI 资讯周刊，提炼每日最新 AI 产品发布、融资动态与模型工具。",
    "Riley Brown": "知名独立开发者，专注个人 Agent 搭建工作流、复杂提示词组织与自动化编排实操。",
    "elvis": "DAIR.AI 创始人，系统整理前沿 AI 研究论文、架构机制解析与系统化开源教程。",
    "Jason Liu": "Instructor 创作者，专注结构化数据提取、Pydantic 与大模型生产级验证系统设计。",
    "Peter Steinberger": "PSPDFKit 创始人，记录个人智能体全自动化开发、长任务排障与 UX 迭代心得。",
    "TW93": "资深前端技术专家与独立产品开发者，分享小而美产品打磨、AI 提效与开发复盘。",
    "AI Jason": "知名 AI 独立开发者，专注 Agent 编排框架、LangChain 与自动化工作流端到端实操教程。",
    "AlphaSignal": "面向技术开发者的顶级 AI 学术周刊，提炼最新突破性研究论文与开源代码。",
    "Deep Learning Weekly": "经典深度学习行业周刊，追踪大模型底层架构、多模态算法与生产级 ML 工程演进。",
    "How I AI": "AI 实用工作流与工具创作库，将复杂视频生成与自动化拆解为可复现步骤。",
    "Claude Blog": "Anthropic 官方技术博客，发布 Claude 系列模型技术报告、安全对齐机制与开发者生态动态。",
    "The Verge AI": "国际知名科技媒体 The Verge 的人工智能专题，深度追踪 AI 前沿事件、行业监管与商业产品。",
    "OpenAI Blog": "OpenAI 官方博客，一手发布前沿研究成果、GPT 系列模型与重大技术路线。",
    "Google AI": "Google AI 官方发布阵地，涵盖 Gemini、DeepMind 研究突破与开发者工具动态。",
    "Anthropic": "Anthropic 官方主页与发布渠道，发布前沿模型能力、对齐研究与 API 政策更新。",
}

# Known person & entity mappings
KNOWN_AUTHORS = {
    "周鸿祎": "周鸿祎 (360 集团创始人)",
    "吴恩达": "吴恩达 (Andrew Ng)",
    "吴恩达（官方教学入口）": "吴恩达 (Andrew Ng)",
    "李宏毅": "李宏毅 (台大教授)",
    "李宏毅 / Hung-yi Lee": "李宏毅 (Hung-yi Lee)",
    "李继刚": "李继刚 (Prompt 专家)",
    "宝玉": "宝玉 (资深架构师 / 翻译者)",
    "数字生命卡兹克": "数字生命卡兹克",
    "AI产品黄叔": "黄叔 (AI 产品经理)",
    "小胡小胡0009 / 少数派": "小胡小胡0009",
    "秋芝2046": "秋芝2046",
    "第四种黑猩猩": "第四种黑猩猩",
    "子墨的Ai工具箱": "子墨",
    "归藏 / X": "归藏 (AIGC Weekly)",
    "3Blue1Brown": "Grant Sanderson (3Blue1Brown)",
    "Matt Wolfe": "Matt Wolfe (FutureTools 创始人)",
    "Kevin Stratvert": "Kevin Stratvert",
    "Skill Leap AI": "Skill Leap AI 团队",
    "Theoretically Media": "Theoretically Media",
    "Simon Willison": "Simon Willison",
    "swyx": "Shawn Wang (swyx)",
    "swyx / Latent Space": "Shawn Wang (swyx)",
    "Eugene Yan": "Eugene Yan (应用科学家)",
    "Dan Shipper": "Dan Shipper (Every.to)",
    "Ben's Bites": "Ben Tossell",
    "Riley Brown": "Riley Brown",
    "elvis": "Elvis (DAIR.AI 创始人)",
    "Jason Liu": "Jason Liu (Instructor 创作者)",
    "Peter Steinberger": "Peter Steinberger (PSPDFKit 创始人)",
    "Logan Kilpatrick": "Logan Kilpatrick (Google / 前 OpenAI)",
    "clem 🤗": "Clement Delangue (Hugging Face CEO)",
    "TW93": "TW93 (前端技术专家 / 独立开发者)",
    "Cat Wu": "Cat Wu",
    "AI Jason": "Jason Zhou (AI Jason)",
    "AlphaSignal": "AlphaSignal 团队",
    "Deep Learning Weekly": "Deep Learning Weekly 团队",
    "How I AI": "How I AI 团队",
    "The Verge": "The Verge 科技编辑部",
    "The Verge AI": "The Verge 科技编辑部",
    "OpenAI": "OpenAI",
    "OpenAI Blog": "OpenAI",
    "OpenAI News": "OpenAI",
    "Google AI": "Google",
    "Google AI Blog": "Google",
    "Anthropic": "Anthropic",
    "Claude": "Anthropic",
    "Claude Blog": "Anthropic",
    "Microsoft AI at Work": "微软 (Microsoft)",
    "LangChain Releases": "LangChain 团队",
    "LlamaIndex Releases": "LlamaIndex 团队",
    "MCP Servers Commits": "Model Context Protocol 社区",
    "Luma News": "Luma AI",
    "Zapier AI 博客候选": "Zapier",
    "Udio 官方博客入口": "Udio",
    "NIST AI 相关栏目": "美国国家标准与技术研究院 (NIST)",
    "MiniMax News": "MiniMax (名之梦)",
    "百川智能官方入口": "百川智能",
    "百度文心官方入口": "百度 (Baidu)",
    "讯飞星火官方入口": "科大讯飞 (iFLYTEK)",
    "阶跃星辰官方入口": "阶跃星辰 (StepFun)",
    "商汤官方新闻": "商汤科技 (SenseTime)",
    "零一万物官方入口候选": "零一万物 (01.AI)",
    "腾讯混元官方入口": "腾讯 (Tencent)",
    "腾讯元宝官方入口": "腾讯 (Tencent)",
    "腾讯技术工程": "腾讯技术工程团队",
    "腾讯云开发者": "腾讯云技术团队",
    "阿里云开发者": "阿里云开发者团队",
    "秘塔 AI 官方入口": "秘塔科技 (Metaso)",
    "机器之心": "机器之心编辑部",
    "量子位": "量子位编辑部",
    "少数派": "少数派编辑部",
    "新智元": "新智元编辑部",
    "智东西": "智东西编辑部",
    "AI前线": "InfoQ / AI前线",
    "36氪": "36氪编辑部",
    "钛媒体": "钛媒体编辑部",
    "虎嗅": "虎嗅编辑部",
    "极客公园": "极客公园编辑部",
    "雷峰网": "雷峰网编辑部",
    "CSDN": "CSDN 开发者社区",
    "掘金": "稀土掘金社区",
}

HANDLE_MAP = {
    "@sama": "Sam Altman (OpenAI CEO)",
    "@karpathy": "Andrej Karpathy (前 Tesla AI 总监 / OpenAI 创始成员)",
    "@gdb": "Greg Brockman (OpenAI 总裁兼联合创始人)",
    "@rauchg": "Guillermo Rauch (Vercel CEO)",
    "@demishassabis": "Demis Hassabis (Google DeepMind CEO)",
    "@amasad": "Amjad Masad (Replit 创始人兼 CEO)",
    "@mntruell": "Michael Truell (Cursor 联合创始人兼 CEO)",
    "@amanrsanger": "Aman Sanger (Cursor 联合创始人)",
    "@ilyasut": "Ilya Sutskever (SSI 创始人 / 前 OpenAI 首席科学家)",
    "@OfficialLoganK": "Logan Kilpatrick (Google / 前 OpenAI)",
    "@steipete": "Peter Steinberger (独立开发者)",
    "@_catwu": "Cat Wu",
    "@omarsar0": "Elvis (DAIR.AI 创始人)",
    "@rileybrown": "Riley Brown",
    "@ClementDelangue": "Clement Delangue (Hugging Face CEO)",
    "@mreflow": "Matt Wolfe",
    "@KevinStratvert": "Kevin Stratvert",
    "@SkillLeapAI": "Skill Leap AI 团队",
    "@3blue1brown": "Grant Sanderson (3Blue1Brown)",
    "@swyx": "Shawn Wang (swyx)",
}

COMPANY_PATTERNS = [
    (r"(?i)microsoft|copilot", "微软 (Microsoft)"),
    (r"(?i)openai|chatgpt|codex", "OpenAI"),
    (r"(?i)anthropic|claude", "Anthropic"),
    (r"(?i)google|gemini|deepmind", "Google / DeepMind"),
    (r"(?i)meta\b|llama|fair", "Meta"),
    (r"(?i)apple\b", "Apple"),
    (r"(?i)amazon|aws", "Amazon Web Services"),
    (r"(?i)nvidia", "NVIDIA"),
    (r"(?i)hugging\s*face", "Hugging Face"),
    (r"(?i)mistral", "Mistral AI"),
    (r"(?i)cohere", "Cohere"),
    (r"(?i)langchain", "LangChain 团队"),
    (r"(?i)llamaindex", "LlamaIndex 团队"),
    (r"(?i)mcp|model\s*context\s*protocol", "Model Context Protocol 社区"),
    (r"(?i)zapier", "Zapier"),
    (r"(?i)midjourney", "Midjourney"),
    (r"(?i)stability", "Stability AI"),
    (r"(?i)runway", "Runway"),
    (r"(?i)elevenlabs", "ElevenLabs"),
    (r"(?i)perplexity", "Perplexity AI"),
    (r"(?i)cursor|anysphere", "Anysphere (Cursor)"),
    (r"(?i)replit", "Replit"),
    (r"(?i)vllm", "vLLM 社区 / UC Berkeley"),
    (r"(?i)ollama", "Ollama 团队"),
    (r"(?i)sglang", "SGLang 团队 / LMSYS"),
    (r"(?i)dify", "Dify 团队"),
    (r"(?i)coze|扣子", "字节跳动 (ByteDance / 扣子)"),
    (r"(?i)豆包", "字节跳动 (ByteDance)"),
    (r"(?i)快手|可灵", "快手 (Kuaishou / 可灵 AI)"),
    (r"(?i)百度|文心", "百度 (Baidu)"),
    (r"(?i)腾讯|混元|元宝", "腾讯 (Tencent)"),
    (r"(?i)阿里|通义|qwen|千问", "阿里巴巴 (Alibaba / Qwen)"),
    (r"(?i)讯飞|星火", "科大讯飞 (iFLYTEK)"),
    (r"(?i)百川智能", "百川智能"),
    (r"(?i)智谱|glm", "智谱 AI (Zhipu AI)"),
    (r"(?i)月之暗面|kimi", "月之暗面 (Moonshot AI)"),
    (r"(?i)deepseek|深度求索", "深度求索 (DeepSeek)"),
    (r"(?i)阶跃星辰|stepfun", "阶跃星辰 (StepFun)"),
    (r"(?i)商汤", "商汤科技 (SenseTime)"),
    (r"(?i)零一万物", "零一万物 (01.AI)"),
    (r"(?i)秘塔", "秘塔科技 (Metaso)"),
    (r"(?i)luma", "Luma AI"),
    (r"(?i)udio", "Udio"),
    (r"(?i)suno", "Suno"),
    (r"(?i)nist", "美国国家标准与技术研究院 (NIST)"),
    (r"(?i)verge", "The Verge 科技编辑部"),
    (r"(?i)techcrunch", "TechCrunch"),
    (r"(?i)wired|连线", "连线 (Wired)"),
    (r"(?i)github", "GitHub"),
]

def clean_advice_to_description(name, category, advice):
    """Transform evaluator advice into a clean, objective description."""
    desc = advice.strip()
    # Strip common review prefixes
    desc = re.sub(r"^(据既有记录，|根据既有记录，|本轮已核|已完整读过|直接建档核验|已核)", "", desc)
    desc = re.sub(r"^[，；：\s]+", "", desc)
    
    # If it's too short or generic, build a meaningful phrase
    if len(desc) < 15:
        if category == "官方渠道":
            desc = f"{name} 官方技术渠道与发布入口，跟踪模型迭代、功能变更与一手产品动态。"
        elif category in ("独立作者", "视频/图文创作者"):
            desc = f"{name} 个人主页与实操分享，专注 AI 智能体开发、工作流实践与深度评测。"
        elif category == "公众号/中文专栏":
            desc = f"{name} 中文技术专栏，提供前沿 AI 资讯、行业深度解读与工程应用落地。"
        elif category == "博客/Newsletter":
            desc = f"{name} 深度技术博客与精选周刊，涵盖大模型架构、代码实践与前沿进展。"
        else:
            desc = f"{name} 专注于 AI 领域的优质信源与实践工具指南。"
    else:
        # Polish the ending
        if not desc.endswith(("。", "！", "；")):
            desc += "。"
    return desc

def infer_author(name, category, cid, catalog_entry, registry_entry):
    # 1. Exact match in KNOWN_AUTHORS
    if name in KNOWN_AUTHORS:
        return KNOWN_AUTHORS[name]
    for k, v in KNOWN_AUTHORS.items():
        if k.lower() in name.lower() or name.lower() in k.lower():
            return v

    # 2. Handle map for twitter handles
    for handle, author in HANDLE_MAP.items():
        if handle.lower() in name.lower():
            return author

    # 3. Handle @username pattern
    if name.startswith("@"):
        uname = name.lstrip("@").strip()
        return f"@{uname}"

    # 4. Company patterns for official/tools
    for pat, company in COMPANY_PATTERNS:
        if re.search(pat, name):
            return company

    # 5. Check observations in registry
    if registry_entry and "observations" in registry_entry:
        for obs in registry_entry["observations"]:
            obs_auth = obs.get("author")
            if obs_auth and len(obs_auth) < 30 and obs_auth not in ("官方", "作者"):
                return obs_auth

    # 6. Fallback based on category
    if "官方" in category:
        clean = re.sub(r"(官方入口|官方新闻|官方博客|Releases|Commits|Changelog|专题|候选|News|Blog)$", "", name).strip()
        return f"{clean} 官方团队" if clean else "官方团队"
    if "公众号" in category or "专栏" in category:
        clean = re.sub(r"(专栏|公众号|平台)$", "", name).strip()
        return f"{clean}团队" if clean else "专栏编辑部"
    if category in ("博客/Newsletter", "社区与项目发现"):
        clean = re.sub(r"(Newsletter|Weekly|周刊|社区|项目)$", "", name).strip()
        return f"{clean} 团队" if clean else "编辑团队"
    if category in ("独立作者", "视频/图文创作者"):
        parts = re.split(r"[/（(]", name)
        return parts[0].strip()

    return name

def main():
    with open(SOURCES_MD, encoding="utf8") as f:
        md_content = f.read()

    cat_map = {}
    if os.path.exists(CATALOG_JSON):
        with open(CATALOG_JSON, encoding="utf8") as f:
            cat_list = json.load(f)
            for c in cat_list:
                cat_map[c["catalog_id"]] = c

    reg_map = {}
    if os.path.exists(REGISTRY_JSON):
        with open(REGISTRY_JSON, encoding="utf8") as f:
            reg_data = json.load(f)
            for e in reg_data.get("entries", []):
                reg_map[e["id"]] = e

    row_regex = re.compile(
        r"^\|\s*<a id=\"([^\"]+)\"></a>(\d+)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|$",
        re.M
    )

    profiles = {}
    for m in row_regex.finditer(md_content):
        cid = m.group(1).strip()
        rank = int(m.group(2).strip())
        name_col = m.group(3).strip()
        cat = m.group(4).strip()
        stars = len(re.findall(r"★", m.group(5)))
        advice = m.group(6).strip()

        nm = re.search(r"\[([^\]]+)\]", name_col)
        name = nm.group(1) if nm else name_col

        cat_entry = cat_map.get(cid)
        reg_entry = reg_map.get(cid)

        # 1. Author
        author = infer_author(name, cat, cid, cat_entry, reg_entry)

        # 2. Description
        desc = None
        if name in KNOWN_DESCRIPTIONS:
            desc = KNOWN_DESCRIPTIONS[name]
        elif cat_entry and cat_entry.get("description"):
            desc = cat_entry["description"].strip()
        if not desc:
            desc = clean_advice_to_description(name, cat, advice)

        profiles[cid] = {
            "rank": rank,
            "name": name,
            "author": author,
            "description": desc,
            "advice": advice,
        }

    with open(OUTPUT_JSON, "w", encoding="utf8") as f:
        json.dump(profiles, f, ensure_ascii=False, indent=2)

    print(f"Successfully generated {len(profiles)} source profiles to {OUTPUT_JSON}")

if __name__ == "__main__":
    main()
