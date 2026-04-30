import io
import json
import os
import re
from typing import Any, Dict, List

from PIL import Image
import pytesseract

try:
    import pdfplumber
except ImportError:  # pragma: no cover
    pdfplumber = None

try:
    import docx
except ImportError:  # pragma: no cover
    docx = None

import httpx

from .config import settings


TEXT_EXTENSIONS = {".txt"}
PDF_EXTENSIONS = {".pdf"}
DOCX_EXTENSIONS = {".docx"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".tif"}


def extract_text_from_file(file_bytes: bytes, filename: str) -> str:
    extension = os.path.splitext(filename.lower())[1]

    if extension in TEXT_EXTENSIONS:
        for encoding in ("utf-8", "gbk", "latin-1"):
            try:
                return file_bytes.decode(encoding)
            except Exception:
                continue
        return file_bytes.decode("utf-8", errors="ignore")

    if extension in PDF_EXTENSIONS:
        if pdfplumber is None:
            raise RuntimeError("请安装 pdfplumber 来解析 PDF 简历。")
        text = []
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                text.append(page.extract_text() or "")
        return "\n".join(text)

    if extension in DOCX_EXTENSIONS:
        if docx is None:
            raise RuntimeError("请安装 python-docx 来解析 DOCX 简历。")
        document = docx.Document(io.BytesIO(file_bytes))
        return "\n".join(paragraph.text for paragraph in document.paragraphs)

    if extension in IMAGE_EXTENSIONS:
        image = Image.open(io.BytesIO(file_bytes))
        return pytesseract.image_to_string(image, lang="chi_sim+eng")

    raise RuntimeError(f"不支持的简历文件格式：{extension}")


def simple_text_parse(text: str) -> Dict[str, Any]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    text_lower = text.lower()

    email_match = re.search(r"[\w.-]+@[\w.-]+\.[a-zA-Z]{2,}", text)
    phone_match = re.search(r"(\+?\d[\d\s-]{5,}\d)", text)

    profile: Dict[str, Any] = {
        "name": "",
        "title": "",
        "email": email_match.group(0) if email_match else "",
        "phone": phone_match.group(0).strip() if phone_match else "",
        "summary": "",
        "location": "",
    }

    skills = []
    experiences = []
    projects = []
    education = []

    section = None
    buffer: List[str] = []

    for line in lines:
        lower = line.lower()
        if any(k in lower for k in ["工作经历", "experience", "经历"]):
            if section and buffer:
                if section == "skills":
                    skills += parse_skills(buffer)
                elif section == "experience":
                    experiences += parse_experience(buffer)
                elif section == "project":
                    projects += parse_projects(buffer)
                elif section == "education":
                    education += parse_education(buffer)
            section = "experience"
            buffer = []
            continue
        if any(k in lower for k in ["项目经历", "project"]):
            if section and buffer:
                if section == "experience":
                    experiences += parse_experience(buffer)
                elif section == "project":
                    projects += parse_projects(buffer)
                elif section == "education":
                    education += parse_education(buffer)
            section = "project"
            buffer = []
            continue
        if any(k in lower for k in ["教育经历", "education"]):
            if section and buffer:
                if section == "experience":
                    experiences += parse_experience(buffer)
                elif section == "project":
                    projects += parse_projects(buffer)
                elif section == "education":
                    education += parse_education(buffer)
            section = "education"
            buffer = []
            continue
        if any(k in lower for k in ["技能", "skill"]):
            if section and buffer:
                if section == "experience":
                    experiences += parse_experience(buffer)
                elif section == "project":
                    projects += parse_projects(buffer)
                elif section == "education":
                    education += parse_education(buffer)
            section = "skills"
            buffer = []
            continue
        if section:
            buffer.append(line)

    if section and buffer:
        if section == "skills":
            skills += parse_skills(buffer)
        elif section == "experience":
            experiences += parse_experience(buffer)
        elif section == "project":
            projects += parse_projects(buffer)
        elif section == "education":
            education += parse_education(buffer)

    if lines:
        first_line = lines[0]
        if profile["name"] == "" and "@" not in first_line and not re.search(r"\d", first_line):
            profile["name"] = first_line

    if not profile["summary"]:
        profile["summary"] = "具有丰富的履历背景，善于将能力与目标岗位匹配。"

    return {
        "candidate_profile": profile,
        "skills": list(dict.fromkeys([s for s in skills if s])),
        "experiences": experiences,
        "projects": projects,
        "education": education,
    }


def parse_skills(lines: List[str]) -> List[str]:
    result = []
    for line in lines:
        result += re.split(r"[，,；;\s]+", line)
    return [item.strip() for item in result if item.strip()]


def parse_experience(lines: List[str]) -> List[Dict[str, str]]:
    items = []
    current: Dict[str, str] = {"company": "", "title": "", "period": "", "location": "", "description": ""}
    for line in lines:
        if line.startswith("-") or line.startswith("•"):
            if current["description"]:
                items.append(current)
                current = {"company": "", "title": "", "period": "", "location": "", "description": ""}
            current["description"] = line.lstrip("-• ")
        elif re.search(r"\d{4}.*\d{2}|\d{4}", line):
            current["period"] = line
        elif any(word in line.lower() for word in ["公司", "有限公司", "集团"]):
            current["company"] = line
        else:
            if current["description"]:
                current["description"] += " " + line
            else:
                current["description"] = line
    if current["description"]:
        items.append(current)
    return items


def parse_projects(lines: List[str]) -> List[Dict[str, str]]:
    items = []
    current: Dict[str, str] = {"name": "", "role": "", "duration": "", "summary": "", "keywords": ""}
    for line in lines:
        if line.startswith("-") or line.startswith("•"):
            if current["summary"]:
                items.append(current)
                current = {"name": "", "role": "", "duration": "", "summary": "", "keywords": ""}
            current["summary"] = line.lstrip("-• ")
        elif re.search(r"\d{4}.*\d{2}|\d{4}", line):
            current["duration"] = line
        elif any(word in line.lower() for word in ["项目", "platform", "system"]):
            current["name"] = line
        else:
            if current["summary"]:
                current["summary"] += " " + line
            else:
                current["summary"] = line
    if current["summary"]:
        items.append(current)
    return items


def parse_education(lines: List[str]) -> List[Dict[str, str]]:
    items = []
    current: Dict[str, str] = {"school": "", "degree": "", "period": "", "description": ""}
    for line in lines:
        if line.startswith("-") or line.startswith("•"):
            if current["description"]:
                items.append(current)
                current = {"school": "", "degree": "", "period": "", "description": ""}
            current["description"] = line.lstrip("-• ")
        elif any(word in line.lower() for word in ["大学", "学院", "学校"]):
            current["school"] = line
        elif any(word in line.lower() for word in ["学士", "硕士", "博士", "本科"]):
            current["degree"] = line
        elif re.search(r"\d{4}.*\d{2}|\d{4}", line):
            current["period"] = line
        else:
            if current["description"]:
                current["description"] += " " + line
            else:
                current["description"] = line
    if current["description"]:
        items.append(current)
    return items


def parse_resume_file(file_bytes: bytes, filename: str) -> Dict[str, Any]:
    text = extract_text_from_file(file_bytes, filename)
    if settings.openai_api_key:
        return call_openai_parse(text)

    return simple_text_parse(text)


def call_openai_parse(text: str) -> Dict[str, Any]:
    payload = {
        "model": settings.openai_model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "你是一个简历解析助手。请将以下简历文本转换成结构化 JSON 数据。"
                    "返回字段 candidate_profile, skills, experiences, projects, education。"
                    "其中 experiences/project/education 应为列表，每个元素包含合理字段。"
                    "如果某一项缺失，可留空字符串或空列表。"
                ),
            },
            {"role": "user", "content": text},
        ],
        "temperature": 0.0,
        "max_tokens": 900,
    }
    response = call_openai_request(payload)
    answer = response.get("choices", [])[0].get("message", {}).get("content", "")
    match = re.search(r"\{.*\}", answer, re.S)
    if match:
        try:
            return json.loads(match.group(0))
        except Exception:
            pass
    return simple_text_parse(text)


def call_openai_request(payload: Dict[str, Any]) -> Dict[str, Any]:
    import httpx

    response = httpx.post(
        "https://api.openai.com/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {settings.openai_api_key}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=60.0,
    )
    response.raise_for_status()
    return response.json()
