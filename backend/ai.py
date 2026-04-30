import json
from typing import Dict

import httpx

from .config import settings
from .schemas import GenerateResumeRequest, ResumeResponse


def build_local_resume_prompt(request: GenerateResumeRequest) -> str:
    profile = request.candidate_profile
    lines = [
        f"Candidate: {profile.name}",
        f"Title: {profile.title or ''}",
        f"Email: {profile.email or ''}",
        f"Phone: {profile.phone or ''}",
        f"Location: {profile.location or ''}",
        f"Summary: {profile.summary or ''}",
        "\nSkills:\n" + ", ".join(request.skills or []),
        "\nExperience:\n",
    ]

    for item in request.experiences:
        lines.append(f"- {item.title or ''} at {item.company or ''} ({item.period or ''})\n  {item.description or ''}")

    if request.projects:
        lines.append("\nProjects:\n")
        for item in request.projects:
            lines.append(f"- {item.name or ''} ({item.duration or ''})\n  {item.summary or ''}")

    if request.education:
        lines.append("\nEducation:\n")
        for item in request.education:
            lines.append(f"- {item.school or ''}, {item.degree or ''} ({item.period or ''})\n  {item.description or ''}")

    lines.append("\nTarget Job:\n")
    lines.append(f"Title: {request.job_title}\nDescription: {request.job_description}")
    if request.extra_notes:
        lines.append(f"\nExtra context: {request.extra_notes}")
    return "\n".join(lines)


def call_openai(request: GenerateResumeRequest) -> ResumeResponse:
    if not settings.openai_api_key:
        raise ValueError("OPENAI_API_KEY is not configured in the backend environment.")

    prompt = build_local_resume_prompt(request)
    payload = {
        "model": settings.openai_model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "你是一名专业的中文简历生成助手。根据用户现有的个人资料库和岗位要求，生成一份针对目标岗位的中文简历。"
                    "优先使用用户提供的真实经历与技能；如果某些必要内容缺失，可适度补充，但必须保持专业、可信，避免虚构不合理的信息。"
                    "请突出与目标岗位高度相关的能力和成果。"
                ),
            },
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.6,
        "max_tokens": 900,
    }

    with httpx.Client(timeout=30.0) as client:
        response = client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.openai_api_key}",
                "Content-Type": "application/json",
            },
            json=payload,
        )

    response.raise_for_status()
    data = response.json()
    text = data["choices"][0]["message"]["content"]
    return ResumeResponse(resume_text=text, metadata={"provider": "openai", "usage": data.get("usage", {})})


def build_local_resume_text(request: GenerateResumeRequest) -> str:
    profile = request.candidate_profile
    result = []

    result.append(f"{profile.name}    {profile.title or ''}".strip())
    contact = []
    if profile.location:
        contact.append(profile.location)
    if profile.email:
        contact.append(profile.email)
    if profile.phone:
        contact.append(profile.phone)
    if contact:
        result.append(" | ".join(contact))

    if profile.summary:
        result.append("\n个人简介：\n" + profile.summary.strip())

    if request.skills:
        result.append("\n核心技能：\n" + "；".join([skill for skill in request.skills if skill]))

    if request.experiences:
        result.append("\n工作经历：")
        for item in request.experiences:
            if item.company or item.title or item.period:
                header = " ".join([part for part in [item.period, item.company, item.title] if part])
                result.append(f"- {header}")
            if item.description:
                result.append(f"  {item.description}")

    if request.projects:
        result.append("\n项目经历：")
        for item in request.projects:
            line = f"- {item.name or ''}"
            if item.duration:
                line += f" ({item.duration})"
            result.append(line.strip())
            if item.summary:
                result.append(f"  {item.summary}")

    if request.education:
        result.append("\n教育经历：")
        for item in request.education:
            header = " ".join([part for part in [item.period, item.school, item.degree] if part])
            result.append(f"- {header}".strip())
            if item.description:
                result.append(f"  {item.description}")

    job_desc = request.job_description.strip()
    if job_desc:
        result.append("\n目标岗位：")
        result.append(f"岗位：{request.job_title}")
        result.append(f"岗位描述：{job_desc}")

    attention = [
        "该简历已根据目标岗位要求进行针对性编写，突出与岗位相关的技能和经验。",
    ]
    if profile.summary:
        attention.append("候选人简介已提炼为可读性强的个人优势描述。")
    if request.skills:
        attention.append("技能部分直接匹配岗位需求，展示核心能力。")
    if request.experiences:
        attention.append("工作经历重点呈现与目标岗位相关的职责和成果。")

    result.append("\n针对性说明：\n" + " ".join(attention))
    return "\n".join(result)


def generate_resume_text(request: GenerateResumeRequest) -> ResumeResponse:
    if settings.openai_api_key:
        return call_openai(request)

    text = build_local_resume_text(request)
    return ResumeResponse(
        resume_text=(
            "[本地离线生成] 当前未配置 OPENAI_API_KEY，已使用本地模板生成简历内容。\n\n"
            + text
        ),
        metadata={"provider": "local-fallback"},
    )
