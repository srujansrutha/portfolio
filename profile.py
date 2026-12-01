import hashlib
import os
import re
from typing import Dict, List, Optional
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.responses import RedirectResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, EmailStr

app = FastAPI(
    title="J Srujan Vishwakarma - AI Engineer Portfolio",
    description="Portfolio website and interactive API showcasing Generative AI, RAG, and MLOps projects.",
    version="1.0.0"
)

static_dir = os.path.join(os.path.dirname(__file__), "static")


class VersionedStaticFiles(StaticFiles):
    """Static files with sane caching.

    URLs built by static_url() carry a content fingerprint (?v=...), so they can be cached for a year: any
    change to a file produces a new URL. Anything requested without a fingerprint is always revalidated, so a
    browser can never keep serving an old stylesheet or script next to new HTML.
    """

    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        if response.status_code in (200, 206, 304):
            fingerprinted = b"v=" in scope.get("query_string", b"")
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable" if fingerprinted else "no-cache"
        return response


# Mount static directory if it exists
if os.path.exists(static_dir):
    app.mount("/static", VersionedStaticFiles(directory=static_dir), name="static")

# Setup Jinja2 templates directory
templates_dir = os.path.join(os.path.dirname(__file__), "templates")
templates = Jinja2Templates(directory=templates_dir)

_asset_versions = {}


def static_url(path: str) -> str:
    """URL for a file under /static with a content fingerprint, e.g. /static/css/style.css?v=3fa9c1d2e0."""
    full = os.path.join(static_dir, path)
    try:
        mtime = os.path.getmtime(full)
        cached = _asset_versions.get(path)
        if not cached or cached[0] != mtime:
            with open(full, "rb") as fh:
                cached = (mtime, hashlib.sha256(fh.read()).hexdigest()[:10])
            _asset_versions[path] = cached
        return f"/static/{path}?v={cached[1]}"
    except OSError:
        return f"/static/{path}"


templates.env.globals["static_url"] = static_url


@app.middleware("http")
async def revalidate_pages(request: Request, call_next):
    """HTML and JSON are always revalidated so visitors never see a stale page."""
    response = await call_next(request)
    if response.headers.get("content-type", "").startswith(("text/html", "application/json")):
        response.headers.setdefault("Cache-Control", "no-cache")
    return response

# ==========================================
# RESUME & PORTFOLIO DATA (CENTRAL TRUTH)
# ==========================================
PROFILE_DATA = {
    "name": "J Srujan Vishwakarma",
    "title": "AI Engineer",
    "specialization": "Generative AI | LLMs | RAG | Agentic AI | MCP | VLM Fine-Tuning",
    "email": "srujansrutha01@gmail.com",
    "phone": "+91-9741021059",
    "location": "Bengaluru, India",
    "social": {
        "linkedin": "https://linkedin.com/in/srujan-vishwakarma",
        "github": "https://github.com/srujansrutha",
        "youtube": "https://youtube.com/@SruthasSnap"
    },
    "summary": (
        "AI Engineer with 2+ years of hands-on experience (a full-time role and two internships) building and deploying production "
        "LLM and Generative AI systems: RAG pipelines, multi-agent "
        "workflows, MCP integrations, and fine-tuned vision-language models. Fine-tuned Qwen3-VL with QLoRA to 98% accuracy on a "
        "held-out evaluation set and shipped an MCP-powered LLM analytics agent for business stakeholders. Works directly with "
        "brand clients and communicates AI results to non-technical teams."
    ),
    "stats": [
        {"label": "B.E. CGPA", "value": "9.03", "suffix": "/10"},
        {"label": "VLM Labeling Accuracy", "value": "98", "suffix": "%"},
        {"label": "Cloud Cost Optimization", "value": "20", "suffix": "%"},
        {"label": "YouTube Community", "value": "3K", "suffix": "+"}
    ],
    "skills": {
        "languages": ["Python", "SQL"],
        "ai_ml": [
            "PyTorch", "TensorFlow", "scikit-learn", "Hugging Face", "LangChain",
            "LangGraph", "CrewAI", "Pandas", "NumPy", "NLP", "Computer Vision"
        ],
        "generative_ai": [
            "LLMs", "RAG (Retrieval-Augmented Generation)", "Embeddings", "Vector Search",
            "Agentic AI", "Multi-Agent Systems", "MCP (Model Context Protocol)",
            "LLM & VLM Fine-Tuning (LoRA, QLoRA)", "Prompt Engineering", "LLM Evaluation",
            "Guardrails", "OpenAI API"
        ],
        "cloud_mlops": [
            "AWS (Bedrock, SageMaker, EC2, S3)", "GCP", "Docker", "CI/CD (GitHub Actions)",
            "Apache Airflow", "FastAPI (REST APIs)", "Microservices"
        ],
        "databases": [
            "ClickHouse", "MongoDB", "MySQL", "Pinecone", "Qdrant", "Redis"
        ],
        "tools": [
            "Ollama", "N8N", "ComfyUI", "Git", "Web Scraping", "Rapid Prototyping"
        ]
    },
    "experience": [
        {
            "company": "TrendGully",
            "location": "Bangalore",
            "role": "Junior AI Engineer",
            "period": "Jul 2025 – Present",
            "is_current": True,
            "highlights": [
                "Fine-tuned a vision-language model (Qwen3-VL) with QLoRA on ~340K products (1M+ images) for apparel and footwear attribute classification, reaching 98% accuracy on a held-out evaluation set, and integrated it into the ETL labeling workflow.",
                "Built and deployed an MCP-powered LLM analytics agent, integrating the fashion-analytics data layer through an MCP server so business stakeholders can query datasets in natural language.",
                "Migrated data workflows from MongoDB to ClickHouse, cutting analytical query time from ~6–7 s to ~1–2 s.",
                "Automated large-scale web scraping and ETL pipelines covering 230 brands (130 apparel, 70 footwear, 30 marketplace) across structured and unstructured data."
            ],
            "tech_tags": ["Qwen3-VL", "QLoRA", "ClickHouse", "MCP", "ETL", "Web Scraping", "Python"]
        },
        {
            "company": "Ellucian",
            "location": "Bangalore",
            "role": "Cloud Intern",
            "period": "Jan 2025 – Apr 2025",
            "is_current": False,
            "highlights": [
                "Built an AI-driven cloud cost optimization dashboard on AWS SageMaker with predictive analytics, reducing costs by 20% and improving utilization by 15%.",
                "Designed a multi-agent recommendation system integrating multiple AWS services for resource optimization.",
                "Fine-tuned an LLM-based code generation system that converts natural-language prompts into executable code."
            ],
            "tech_tags": ["AWS SageMaker", "Multi-Agent Systems", "LLM Fine-Tuning", "Predictive Analytics"]
        },
        {
            "company": "CSIR4PI (NAL)",
            "location": "Bangalore",
            "role": "AI & Data Science Intern",
            "period": "Sep 2024 – Dec 2024",
            "is_current": False,
            "highlights": [
                "Built a machine learning rainfall forecasting model on 10+ years of CHIRPS climate data for climate-pattern analysis.",
                "Developed preprocessing pipelines for large-scale environmental and geospatial datasets."
            ],
            "tech_tags": ["Climate Data", "Data Science", "Python", "Predictive Modeling", "Geospatial Data"]
        }
    ],
    "education": {
        "institution": "CMR Institute of Technology",
        "location": "Bangalore",
        "degree": "B.E. Artificial Intelligence & Data Science",
        "period": "2021 – 2025",
        "cgpa": "9.03"
    },
    # Newest first. Years for 10th / 12th were not provided, so none are shown.
    "education_history": [
        {
            "level": "B.E.",
            "level_long": "Bachelor of Engineering",
            "program": "Artificial Intelligence & Data Science",
            "program_detail": None,
            "institution": "CMR Institute of Technology (CMRIT)",
            "location": "Bangalore, Karnataka",
            "period": "2021 – 2025",
            "score": "9.03",
            "decimals": 2,
            "unit": "CGPA",
            "out_of": "/10",
            "pct": 90.3,
        },
        {
            "level": "12th · PU",
            "level_long": "Pre-University (12th)",
            "program": "PCMB",
            "program_detail": "Physics, Chemistry, Mathematics, Biology",
            "institution": "Parivarthana PU College",
            "location": None,
            "period": None,
            "score": "95.6",
            "decimals": 1,
            "unit": "%",
            "out_of": "",
            "pct": 95.6,
        },
        {
            "level": "10th",
            "level_long": "Secondary School (10th)",
            "program": "Science",
            "program_detail": None,
            "institution": "Gurudeva School",
            "location": "Kotturu, Vijayanagara, Karnataka",
            "period": None,
            "score": "92.32",
            "decimals": 2,
            "unit": "%",
            "out_of": "",
            "pct": 92.32,
        },
    ],
    # Skill groups exactly as on the resume.
    "skill_groups": [
        {"name": "Generative AI", "items": ["LLMs", "RAG", "Embeddings", "Vector Search", "Agentic AI", "Multi-Agent Systems",
                                            "MCP (Model Context Protocol)", "Prompt Engineering", "LLM Evaluation", "Guardrails", "OpenAI API"]},
        {"name": "Fine-Tuning & ML", "items": ["LLM & VLM Fine-Tuning (LoRA, QLoRA)", "Machine Learning", "Deep Learning", "NLP", "Computer Vision"]},
        {"name": "Frameworks", "items": ["LangChain", "LangGraph", "CrewAI", "Hugging Face", "PyTorch", "TensorFlow", "scikit-learn", "Pandas", "NumPy"]},
        {"name": "Backend & Deployment", "items": ["Python", "SQL", "FastAPI (REST APIs)", "Microservices", "Docker", "CI/CD (GitHub Actions)",
                                                   "Apache Airflow", "Git", "Rapid Prototyping"]},
        {"name": "Cloud & Data", "items": ["AWS (Bedrock, SageMaker, EC2, S3)", "GCP", "Qdrant", "Pinecone", "Redis", "ClickHouse", "MongoDB",
                                           "MySQL", "Ollama", "N8N", "ComfyUI", "Web Scraping"]},
    ],
    # Self-assessed levels (carried over from the portfolio's original toolkit section).
    "skill_levels": [
        {"name": "Gen AI & LLMs", "value": 95},
        {"name": "RAG & Vector", "value": 92},
        {"name": "Vision & Multimodal", "value": 88},
        {"name": "Cloud MLOps", "value": 85},
        {"name": "Data Engineering", "value": 90},
    ],
    # Projects page + case-file modals + chat all read from this list.
    # "demo": "#" means the live site isn't deployed yet (the button shows a "coming soon" note);
    # replace it with the real URL once the project is hosted.
    "projects": [
        {
            "id": "full-stack-ai-automation",
            "title": "Full Stack AI Automation",
            "status": "live",
            "badge": "LIVE",
            "category": "Data & MLOps",
            "period": "Live now",
            "tagline": "Airflow · ClickHouse · Ollama · FastAPI · React",
            "summary": "A gadget price and demand tracker: nightly scrapers, a labelling pipeline and a public website, all running end to end.",
            "description": (
                "Pricelens tracks phone and laptop prices across brands and countries. Airflow scrapes every brand each night, a "
                "pipeline checks and enriches the data, a local LLM labels every product with its specs, and the finished tables are "
                "pushed to a small Azure server that serves the website."
            ),
            "features": [
                "Airflow runs one scraper per brand and country every night; each brand's pipeline starts when its data arrives.",
                "The pipeline validates the data, tracks price changes and flash sales, and judges deals against each product's usual price.",
                "A local LLM (Ollama, qwen3:8b) labels each product with its specs.",
                "Finished tables are pushed over HTTPS to ClickHouse on an Azure VM, with checks and retries.",
                "Pricelens website (FastAPI and React) with a shopper view and a brand demand view.",
            ],
            "roadmap": [],
            "tech_stack": ["Airflow", "ClickHouse", "Ollama", "FastAPI", "React", "Docker", "Azure", "Caddy"],
            "github": "https://github.com/srujansrutha/Full-Stack-AI-Automation",
            "demo": "https://52-184-83-238.sslip.io",
        },
        {
            "id": "project-2",
            "title": "Project 2",
            "status": "in_progress",
            "badge": "IN PROGRESS",
            "category": "In Progress",
            "period": "Building now",
            "tagline": "Name and stack coming soon",
            "summary": "Next build in the pipeline. The final name, stack and a live demo will be added as the code lands on GitHub.",
            "description": "The next build in the pipeline. The final name, stack and a live demo will be added as the code lands on GitHub.",
            "features": [],
            "roadmap": [],
            "tech_stack": [],
            "github": "https://github.com/srujansrutha/Project-2",
            "demo": "#",
        },
        {
            "id": "agentic-chatbot",
            "title": "Agentic ChatBot",
            "status": "local",
            "badge": "PERSONAL PROJECT",
            "category": "GenAI & RAG",
            "period": "Runs locally",
            "tagline": "LangGraph · FastAPI · Ollama · MongoDB",
            "summary": "A local-first assistant that chats over your own PDFs, DOCX files and images, with an LLM safety guardrail and memory that persists per conversation.",
            "description": (
                "A personal agentic chatbot, built in stages from a simple chatbot to RAG to an agent. A FastAPI backend runs a "
                "LangGraph workflow on local Ollama models: every message passes an LLM safety guardrail, then optionally pulls "
                "context from the user's uploaded documents and images before answering."
            ),
            "features": [
                "LangGraph workflow: LLM safety guardrail, then retrieval, then the answer; unsafe messages take a refusal path.",
                "Conversation memory persisted with LangGraph SQLite checkpointing, one thread per conversation.",
                "Document RAG: upload PDF or DOCX, chunk and embed with Ollama embeddings, store in MongoDB, retrieve by cosine similarity per user.",
                "Image RAG: uploaded images embedded with CLIP (ViT-B/32) for text-to-image search.",
                "Conversation API (create, list, history, delete) with Redis caching and per-user rate limiting (20 messages a minute).",
                "Gradio chat UI on top of the FastAPI service; MongoDB and Redis run via Docker Compose.",
            ],
            "roadmap": ["MCP servers", "Semantic caching", "Observability", "Human-in-the-loop", "Time travel", "Multi-agent"],
            "tech_stack": ["FastAPI", "LangGraph", "LangChain", "Ollama", "MongoDB", "Redis", "CLIP", "Gradio", "Docker Compose"],
            "github": "https://github.com/srujansrutha/Agentic-Bot",
            "demo": "https://agentic-bot-istt.onrender.com/",
        },
        {
            "id": "wheat-detection",
            "title": "Global Wheat Detection",
            "status": "local",
            "badge": "COMPUTER VISION",
            "category": "Computer Vision & LLM",
            "period": "Intel AI for Youth",
            "tagline": "YOLO11 · PyTorch · Qwen2.5 + LoRA",
            "summary": "YOLO11s at 0.945 mAP@50 (0.890 on unseen farms) + a LoRA-tuned Qwen2.5 crop-advice model.",
            "description": (
                "YOLO11s fine-tuned on 148K annotations (3.4K images, 7 farms) and evaluated on held-out farms, paired with a "
                "LoRA fine-tuned Qwen2.5-3B-Instruct that gives crop-quality and fertilizer advice."
            ),
            "features": [
                "0.945 mAP@50 in-domain and 0.890 on held-out farms.",
                "Source-disjoint train/val/OOD split; traced a 0.15 mAP@50-95 domain-shift gap to object scale and density.",
                "LoRA fine-tuned Qwen2.5-3B-Instruct for crop-quality and fertilizer advice.",
                "Served through a FastAPI inference endpoint.",
            ],
            "roadmap": [],
            "tech_stack": ["YOLO11", "PyTorch", "Ultralytics", "Qwen2.5", "LoRA/PEFT", "FastAPI"],
            "github": "https://github.com/srujansrutha/GWD-workflow",
            "demo": "https://gwd-workflow-gn6d8fggwmxac4hkj7xmss.streamlit.app/",
        },
    ],
    "achievements_and_certifications": [
        {"title": "AWS Fundamentals Specialization", "issuer": "Coursera", "icon": "aws"},
        {"title": "Agentic AI Certification", "issuer": "DeepLearning.AI", "icon": "brain"},
        {"title": "Winner - Ellucian Hackathon", "issuer": "Ellucian", "icon": "trophy"},
        {"title": "President - JJC Organization (Kotturu Branch)", "issuer": "Leadership", "icon": "users"},
        {"title": "YouTube Creator - 'SruthasSnap'", "issuer": "3K+ Subscribers", "icon": "video"}
    ]
}

# ==========================================
# MLOPS SHOWCASE (served at /mlops and /api/mlops)
# Every claim here comes from the resume or from the public repos linked below
# (srujansrutha/GWD-workflow: .github/workflows/ci.yml, docker/, compose*.yaml, README; srujansrutha/Agentic-Bot).
# ==========================================
MLOPS_DATA = {
    "meta_description": (
        "MLOps projects by J Srujan Vishwakarma: VLM fine-tuning pipelines, a ClickHouse data platform, an MCP analytics agent, "
        "SageMaker cost optimization, plus CI/CD and Docker-based deployment, mapped across the ML lifecycle."
    ),
    "eyebrow": "MLOps · Production ML",
    "headline": "Models in production,",
    "headline_accent": "not just notebooks.",
    "summary": (
        "Data pipelines, fine-tuning, evaluation, deployment and cloud cost control: the full ML lifecycle, "
        "shipped at TrendGully and Ellucian and in my own open-source projects."
    ),
    "stages": [
        {"id": "data", "label": "Data", "blurb": "Scraping, ETL and a fast analytics store."},
        {"id": "train", "label": "Train", "blurb": "LoRA / QLoRA fine-tuning of VLMs, LLMs and detectors."},
        {"id": "evaluate", "label": "Evaluate", "blurb": "Held-out and unseen-domain splits, eval scripts, tests."},
        {"id": "deploy", "label": "Deploy", "blurb": "Docker, FastAPI, MCP servers, CI on GitHub Actions."},
        {"id": "operate", "label": "Operate", "blurb": "Guardrails, memory and cloud cost control on AWS."},
    ],
    "pipeline_log": [
        {"stage": "data", "text": "230 brands · ETL · MongoDB → ClickHouse", "state": "ok"},
        {"stage": "train", "text": "Qwen3-VL · QLoRA · ~340K products, 1M+ images", "state": "ok"},
        {"stage": "evaluate", "text": "98% on a held-out set · unseen-farm splits", "state": "ok"},
        {"stage": "deploy", "text": "Docker Compose · FastAPI · MCP · CI/CD", "state": "ok"},
        {"stage": "operate", "text": "SageMaker · cost -20% · utilization +15%", "state": "run"},
    ],
    "stats": [
        {"value": "98", "suffix": "%", "label": "VLM accuracy on a held-out set", "count": True},
        {"value": "230", "suffix": "", "label": "brands in scraping + ETL pipelines", "count": True},
        {"value": "1–2", "suffix": "s", "label": "analytics queries, down from ~6–7 s", "count": False},
        {"value": "20", "suffix": "%", "label": "cloud cost cut on AWS (utilization +15%)", "count": True},
    ],
    "projects": [
        {
            "id": "wheat-advisor-ci",
            "featured": True,
            "title": "Wheat Advisor: CI, containers and honest evaluation",
            "kicker": "FLAGSHIP · OPEN SOURCE",
            "org": "GitHub · Intel AI for Youth",
            "stages": ["train", "evaluate", "deploy"],
            "summary": (
                "A YOLO11 wheat-head detector plus a LangGraph field-report workflow, packaged so anyone can run it: "
                "every push is linted, tested and built into a Docker image that has to pass a live health check."
            ),
            "bullets": [
                "GitHub Actions on every push: ruff lint, pytest, Docker image build and a live health check.",
                "116 automated tests that need no GPU, network or language model.",
                "Docker Compose runs the app and a local LLM as separate containers, with a CPU/GPU overlay; weights are mounted, not baked into the image.",
                "Farm-level held-out evaluation: adding diverse farms doubled the unseen-farm score (0.149 → 0.301 mAP@50-95) with the same small model.",
            ],
            "ci_steps": [
                "ruff lint",
                "pytest · 116 tests",
                "compose config · CPU + GPU",
                "build app image",
                "start app + health check",
                "import smoke test",
            ],
            "stack": ["YOLO11", "LangGraph", "Docker Compose", "GitHub Actions", "pytest", "Ollama"],
            "github": "https://github.com/srujansrutha/GWD-workflow",
            "ci_url": "https://github.com/srujansrutha/GWD-workflow/actions/workflows/ci.yml",
        },
        {
            "id": "agentic-chatbot-ops",
            "featured": False,
            "title": "Agentic ChatBot: guardrails, caching and rate limits",
            "kicker": "OPEN SOURCE",
            "org": "Personal project",
            "stages": ["deploy", "operate"],
            "summary": (
                "A personal LangGraph assistant on FastAPI and local Ollama models, built to be operated: "
                "every message is safety-checked, rate-limited and served with cached conversation state."
            ),
            "bullets": [
                "LLM safety guardrail on every message, with a refusal path.",
                "Per-user rate limiting (20 messages a minute) and Redis caching for conversation lists and ownership checks.",
                "Conversation memory persisted with LangGraph SQLite checkpointing; deleting a conversation purges its history.",
                "MongoDB and Redis run via Docker Compose.",
            ],
            "stack": ["FastAPI", "LangGraph", "Ollama", "Redis", "MongoDB", "Docker Compose"],
            "github": "https://github.com/srujansrutha/Agentic-Bot",
        },
        {
            "id": "vlm-labeling-pipeline",
            "featured": False,
            "title": "VLM attribute-labeling pipeline",
            "kicker": "PRODUCTION",
            "org": "TrendGully",
            "stages": ["train", "evaluate", "deploy"],
            "summary": "Fine-tuned Qwen3-VL with QLoRA to label apparel and footwear attributes, then wired it into production ETL.",
            "bullets": [
                "98% accuracy on a held-out evaluation set.",
                "Trained on ~340K products (1M+ images).",
                "Integrated into the ETL labeling workflow.",
            ],
            "stack": ["Qwen3-VL", "QLoRA", "ETL"],
            "github": None,
        },
        {
            "id": "fashion-data-platform",
            "featured": False,
            "title": "Fashion data platform: ETL and ClickHouse",
            "kicker": "PRODUCTION",
            "org": "TrendGully",
            "stages": ["data"],
            "summary": "Automated scraping and ETL for 230 brands and moved analytical workloads from MongoDB to ClickHouse.",
            "bullets": [
                "Analytical queries cut from ~6–7 s to ~1–2 s.",
                "230 brands: 130 apparel, 70 footwear, 30 marketplace.",
                "Structured and unstructured data handled in the same pipelines.",
            ],
            "stack": ["ClickHouse", "MongoDB", "ETL", "Web Scraping", "Python"],
            "github": None,
        },
        {
            "id": "mcp-analytics-agent",
            "featured": False,
            "title": "MCP analytics agent",
            "kicker": "PRODUCTION",
            "org": "TrendGully",
            "stages": ["deploy", "operate"],
            "summary": (
                "An MCP server exposes the fashion-analytics data layer to an LLM agent, "
                "so business stakeholders can query datasets in natural language."
            ),
            "bullets": [
                "Built and deployed for business stakeholders.",
                "Fashion-analytics data layer integrated through an MCP server.",
            ],
            "stack": ["MCP", "LLM agent"],
            "github": None,
        },
        {
            "id": "cloud-cost-optimization",
            "featured": False,
            "title": "Cloud cost optimization on SageMaker",
            "kicker": "ENTERPRISE · INTERNSHIP",
            "org": "Ellucian",
            "stages": ["operate"],
            "summary": (
                "An AI-driven cost optimization dashboard on AWS SageMaker with predictive analytics, "
                "plus a multi-agent recommender spanning several AWS services."
            ),
            "bullets": [
                "Cloud costs down 20%.",
                "Resource utilization up 15%.",
                "Multi-agent recommendation system integrating multiple AWS services.",
            ],
            "stack": ["AWS SageMaker", "Multi-Agent", "Predictive Analytics"],
            "github": None,
            "wide": True,
            "metrics": [
                {"value": "−20%", "label": "cloud cost"},
                {"value": "+15%", "label": "resource utilization"},
            ],
        },
    ],
    "toolkit": [
        {"group": "SHIP", "items": ["Docker", "Docker Compose", "CI/CD (GitHub Actions)", "Git", "FastAPI (REST APIs)", "Microservices"]},
        {"group": "ORCHESTRATE", "items": ["Apache Airflow", "N8N", "MCP servers"]},
        {"group": "CLOUD", "items": ["AWS SageMaker", "AWS Bedrock", "EC2", "S3", "GCP"]},
        {"group": "DATA", "items": ["ClickHouse", "MongoDB", "MySQL", "Redis", "Qdrant", "Pinecone"]},
        {"group": "QUALITY", "items": ["LLM Evaluation", "Guardrails", "Automated tests", "Held-out / OOD splits"]},
        {"group": "MODELS", "items": ["LoRA / QLoRA", "Hugging Face", "PyTorch", "Ollama"]},
    ],
}
for _stage in MLOPS_DATA["stages"]:
    _stage["count"] = sum(1 for _p in MLOPS_DATA["projects"] if _stage["id"] in _p["stages"])

try:
    from pydantic import EmailStr
except ImportError:
    EmailStr = str  # Fallback to standard string if email-validator is not installed

# Pydantic Schemas
class ContactMessage(BaseModel):
    name: str
    email: EmailStr
    subject: Optional[str] = "Portfolio Contact Form Inquiry"
    message: str

class ChatQuery(BaseModel):
    message: str

# ==========================================
# ROUTES
# ==========================================

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Serves the main interactive portfolio page."""
    return templates.TemplateResponse(request=request, name="index.html", context={"profile": PROFILE_DATA})

# The old multi-page site is now one page; keep the old addresses working.
_OLD_PAGES = {"/mlops": "/#craft", "/experience": "/#work", "/projects": "/#projects", "/skills": "/#toolkit", "/education": "/#toolkit"}

def _old_page(target: str):
    async def _go():
        return RedirectResponse(url=target, status_code=301)
    return _go

for _path, _target in _OLD_PAGES.items():
    app.add_api_route(_path, _old_page(_target), methods=["GET"], include_in_schema=False)
RESUME_PATH = os.path.join(os.path.dirname(__file__), "resume", "J_Srujan_Vishwakarma_Resume.pdf")


@app.get("/resume.pdf", include_in_schema=False)
async def download_resume():
    """The resume PDF, downloaded with a readable file name. no-cache so a replaced PDF shows up right away."""
    if not os.path.exists(RESUME_PATH):
        raise HTTPException(status_code=404, detail="Resume not found")
    return FileResponse(RESUME_PATH, media_type="application/pdf", filename="J_Srujan_Vishwakarma_Resume.pdf",
                        headers={"Cache-Control": "no-cache"})


@app.get("/api/education")
async def get_education():
    """Returns the full education history (newest first)."""
    return JSONResponse(content=PROFILE_DATA["education_history"])

@app.get("/api/profile")
async def get_profile_json():
    """Returns complete raw JSON profile data."""
    return JSONResponse(content=PROFILE_DATA)

@app.get("/api/mlops")
async def get_mlops_json():
    """Returns the MLOps showcase data (stages, stats, projects, toolkit)."""
    return JSONResponse(content=MLOPS_DATA)

@app.get("/api/projects")
async def get_projects(category: Optional[str] = None):
    """Returns projects list, optionally filtered by category."""
    projects = PROFILE_DATA["projects"]
    if category and category.lower() != "all":
        projects = [p for p in projects if category.lower() in p["category"].lower()]
    return JSONResponse(content=projects)

@app.get("/api/experience")
async def get_experience():
    """Returns work history data."""
    return JSONResponse(content=PROFILE_DATA["experience"])

@app.get("/api/skills")
async def get_skills():
    """Returns skills matrix."""
    return JSONResponse(content=PROFILE_DATA["skills"])

@app.post("/api/contact")
async def handle_contact(contact: ContactMessage):
    """Handles contact form submissions."""
    # In production, message can be sent via SendGrid, Email API, or saved to DB
    return {
        "status": "success",
        "message": f"Thank you, {contact.name}! Srujan has received your message and will reply shortly to {contact.email}."
    }

def _keyword_reply(msg: str) -> str:
    """Fallback keyword responder used when no LLM API key is configured."""
    if any(k in msg for k in ["mlops", "ci/cd", "devops", "production ml"]):
        reply = (
            "Srujan's MLOps work spans the whole ML lifecycle: scraping + ETL for 230 brands and a MongoDB to ClickHouse migration "
            "(queries ~6–7 s to ~1–2 s), Qwen3-VL QLoRA fine-tuning at 98% held-out accuracy, an MCP analytics agent in production, "
            "AWS SageMaker cost optimization (-20% cost), and open-source repos with GitHub Actions CI, Docker Compose and automated tests. "
            "See the How I work section on this page for the full breakdown."
        )
    elif re.search(r"\b(hello|hi|hey)\b", msg) or "who are you" in msg:   # whole words: "his" is not "hi"
        reply = (
            "Greetings! I am Srujan's Portfolio AI Assistant. "
            "Srujan is an AI Engineer specializing in Generative AI, LLMs, RAG, Agentic AI, MCP, and VLM fine-tuning. "
            "Feel free to ask me about his work at TrendGully, Ellucian, projects like the Agentic ChatBot, or his skills!"
        )
    elif any(k in msg for k in ["rag", "agentic", "langgraph", "vector"]):
        reply = (
            "Srujan's Agentic ChatBot is a personal, local-first assistant: a LangGraph workflow on FastAPI and Ollama with an "
            "LLM safety guardrail, document RAG over uploaded PDF/DOCX files and CLIP image RAG (both stored in MongoDB), "
            "SQLite-checkpointed conversation memory, and Redis caching with per-user rate limits. Code: github.com/srujansrutha/Agentic-Bot"
        )
    elif any(k in msg for k in ["vlm", "vision", "fashion", "trendgully", "accuracy"]):
        reply = (
            "At TrendGully (Junior AI Engineer), Srujan fine-tuned Qwen3-VL with QLoRA on ~340K products (1M+ images) for apparel "
            "and footwear attribute classification, reaching 98% accuracy on a held-out set. He also migrated analytics from MongoDB "
            "to ClickHouse (~6–7 s to ~1–2 s queries) and built an MCP-powered LLM analytics agent."
        )
    elif any(k in msg for k in ["ellucian", "aws", "cost", "cloud", "sagemaker"]):
        reply = (
            "During his Cloud Internship at Ellucian, Srujan built an AI-driven AWS infrastructure cost optimization dashboard "
            "using SageMaker & Multi-Agent systems, successfully cutting cloud costs by 20% and boosting utilization efficiency by 15%."
        )
    elif any(k in msg for k in ["wheat", "yolo", "intel", "hackathon"]):
        reply = (
            "Srujan built 'Global Wheat Detection' (Intel AI for Youth). He fine-tuned YOLO11s to 0.945 mAP@50 in-domain and 0.890 "
            "on held-out farms, and LoRA fine-tuned Qwen2.5-3B-Instruct for crop-quality and fertilizer advice, served via FastAPI."
        )
    elif any(k in msg for k in ["skills", "python", "tech stack", "tools"]):
        reply = (
            "Srujan's tech stack includes:\n"
            "• Languages: Python, SQL\n"
            "• AI/ML: PyTorch, TensorFlow, Hugging Face, LangChain, LangGraph, CrewAI, FastAPI\n"
            "• GenAI: RAG, Agentic AI, Multi-Agent Systems, LoRA/QLoRA fine-tuning, Vector Search, MCP\n"
            "• Databases & MLOps: ClickHouse, Qdrant, Redis, MongoDB, AWS (SageMaker, Bedrock), Docker, GitHub Actions"
        )
    elif any(k in msg for k in ["cgpa", "college", "education", "cmr", "school", "10th", "12th", "puc"]):
        reply = (
            "Srujan graduated with a B.E. in Artificial Intelligence & Data Science from CMR Institute of Technology (CMRIT), Bangalore "
            "(2021-2025) with a CGPA of 9.03 / 10. Before that he scored 95.6% in PU (PCMB) at Parivarthana PU College and 92.32% in "
            "10th at Gurudeva School, Kotturu. Details are in the Education section of this page."
        )
    elif any(k in msg for k in ["project", "built", "build"]):
        reply = (
            "Srujan's projects: Full Stack AI Automation (live now: scrapers, a labelling pipeline and a public price-tracking site), the Agentic ChatBot "
            "(local-first LangGraph assistant with document and image RAG), and Global Wheat Detection (YOLO11 + an LLM "
            "crop-advice model). Details and GitHub links are in the Projects section."
        )
    elif re.search(r"\b(resume|résumé|cv)\b", msg):
        reply = "You can download Srujan's resume as a PDF here: /resume.pdf (there is also a Download resume button at the top of the page)."
    elif any(k in msg for k in ["contact", "email", "phone", "hire"]):
        reply = (
            f"You can connect directly with Srujan via:\n"
            f"• Email: {PROFILE_DATA['email']}\n"
            f"• Phone: {PROFILE_DATA['phone']}\n"
            f"• Location: {PROFILE_DATA['location']}\n"
            "Or submit a message using the Contact section below!"
        )
    else:
        reply = (
            f"Srujan Vishwakarma is an AI Engineer in Bangalore with 2+ years building production Generative AI, RAG, and agentic systems. "
            f"He has worked at TrendGully and Ellucian, built high-performance projects, and holds a 9.03 CGPA. "
            f"Try asking specifically about his 'RAG project', 'AWS experience', 'VLM work', or 'Skills'!"
        )

    return reply


def _system_prompt(detailed: bool = False) -> str:
    """Grounding prompt for COMMS. detailed=True (small local model) appends a full fact sheet.
    model/build_dataset.py trains on the detailed text."""
    text = (
        f"You are the AI assistant (COMMS) for {PROFILE_DATA['name']}'s portfolio, "
        f"a {PROFILE_DATA['title']} based in {PROFILE_DATA['location']}. Answer visitor and "
        f"recruiter questions about him warmly and concisely (2-4 sentences), in third person. "
        f"Summary: {PROFILE_DATA['summary']} Specialization: {PROFILE_DATA['specialization']}. "
        f"Education: {PROFILE_DATA['education']['degree']} at {PROFILE_DATA['education']['institution']} "
        f"({PROFILE_DATA['education']['period']}), CGPA {PROFILE_DATA['education']['cgpa']}; "
        + "; ".join(f"{e['level_long']}: {e['institution']}, {e['program']}, {e['score']}{e['unit']}" for e in PROFILE_DATA['education_history'][1:])
        + ". "
        f"Contact: {PROFILE_DATA['email']}, {PROFILE_DATA['phone']}. Experience: "
        + " | ".join(f"{e['company']} - {e['role']} ({e['period']})" for e in PROFILE_DATA['experience'])
        + ". Projects: "
        + " | ".join(f"{p['title']}: {p['tagline']}" for p in PROFILE_DATA['projects'])
        + ". MLOps projects: "
        + " | ".join(f"{p['title']} ({p['org']}; stages: {', '.join(p['stages'])})" for p in MLOPS_DATA['projects'])
        + ". If asked something unrelated to Srujan, gently redirect to his work. Never invent facts beyond these."
    )
    if detailed:
        text += "\n" + _facts_block()
    return text


def _facts_block() -> str:
    """Fact sheet for the small local model: it copies from this instead of guessing."""
    P, M = PROFILE_DATA, MLOPS_DATA
    out = ["FACTS (answer only from the text above and these facts):"]
    for e in P["experience"]:
        out.append(f"WORK {e['company']} ({e['location']}), {e['role']}, {e['period']}: "
                   + " ".join(str(h).rstrip(".") + "." for h in e.get("highlights", []))
                   + (f" Tech: {', '.join(e['tech_tags'])}." if e.get("tech_tags") else ""))
    for pr in P["projects"]:
        out.append(f"PROJECT {pr['title']} ({pr.get('tagline', '')}): {pr.get('summary', '')}"
                   + (f" Tech: {', '.join(pr['tech_stack'])}." if pr.get("tech_stack") else "")
                   + (f" Code: {pr['github']}" if str(pr.get("github", "")).startswith("http") else ""))
    for pr in M["projects"]:
        out.append(f"MLOPS {pr['title']} ({pr['org']}): {pr['summary']} Stack: {', '.join(pr['stack'])}."
                   + (f" Code: {pr['github']}" if pr.get("github") else ""))
    out.append("SKILLS " + "; ".join(f"{k.replace('_', ' ')}: {', '.join(v)}" for k, v in P["skills"].items()) + ".")
    out.append("CERTIFICATIONS " + "; ".join(f"{a['title']} ({a['issuer']})" for a in P["achievements_and_certifications"]) + ".")
    soc = P.get("social", {})
    out.append("LINKS " + ", ".join(f"{k} {v}" for k, v in soc.items()) + ".")
    return "\n".join(out)


_CHAT_HITS: dict = {}


def _chat_rate_limited(ip: str, limit: int = 8, window: int = 60) -> bool:
    """Tiny per-visitor limiter so one person cannot keep the small VM's CPU busy."""
    import time
    now = time.monotonic()
    hits = [t for t in _CHAT_HITS.get(ip, []) if now - t < window]
    if len(hits) >= limit:
        _CHAT_HITS[ip] = hits
        return True
    hits.append(now)
    _CHAT_HITS[ip] = hits
    if len(_CHAT_HITS) > 2000:
        _CHAT_HITS.clear()
    return False


def _tidy_reply(text: str, truncated: bool, source: str = "") -> str:
    """Clean the small model's reply: drop sentences with numbers or links that are not in `source` (its own prompt),
    cut where sentences start repeating, and drop a cut-off last sentence."""
    import re
    parts = [x for x in re.split(r"(?<=[.!?])\s+", text.strip()) if x]
    if source:
        src = source.lower()
        grounded = [x for x in parts if all(t.rstrip(".,)") in src for t in re.findall(r"https?://\S+|\d[\d,.]*", x.lower()))]
        parts = grounded or parts
    starts = [" ".join(x.lower().split()[:3]) for x in parts]
    for i, key in enumerate(starts):
        if starts.count(key) >= 3:
            parts = parts[:i]
            break
    out = " ".join(parts)
    if truncated and parts and not out.endswith((".", "!", "?")) and len(parts) > 1:
        out = " ".join(parts[:-1])
    return out


def _local_llm_reply(user_msg: str) -> str:
    """Ask the small fine-tuned model served by llama.cpp (blocking, so call it in a thread)."""
    import json
    import urllib.request
    url = os.environ["LOCAL_LLM_URL"].rstrip("/") + "/v1/chat/completions"
    system = _system_prompt(True)
    payload = json.dumps({
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": user_msg}],
        "max_tokens": 220,
        "temperature": 0.3,
        "top_p": 0.9,
        "repeat_penalty": 1.0,
        "cache_prompt": True,
    }).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    timeout = float(os.environ.get("LOCAL_LLM_TIMEOUT", "120"))
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.load(resp)
    choice = data["choices"][0]
    return _tidy_reply(choice["message"]["content"], choice.get("finish_reason") == "length", system)


@app.post("/api/chat")
async def ai_chat_assistant(query: ChatQuery, request: Request):
    """COMMS assistant: local small model (if LOCAL_LLM_URL is set), then Anthropic, then keyword fallback."""
    user_msg = query.message.strip()
    if os.environ.get("LOCAL_LLM_URL"):
        ip = (request.headers.get("x-forwarded-for", "").split(",")[0].strip()
              or (request.client.host if request.client else "unknown"))
        if _chat_rate_limited(ip):
            return {"response": "You are sending messages quickly. Please wait a few seconds and try again."}
        try:
            from starlette.concurrency import run_in_threadpool
            text = await run_in_threadpool(_local_llm_reply, user_msg[:500])
            if text:
                return {"response": text}
        except Exception as e:
            print("Local model failed, trying the next option:", e)
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if api_key:
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=api_key)
            system = _system_prompt()
            resp = client.messages.create(
                model=os.environ.get("CHAT_MODEL", "claude-3-5-haiku-latest"),
                max_tokens=400,
                system=system,
                messages=[{"role": "user", "content": user_msg}],
            )
            text = "".join(getattr(b, "text", "") for b in resp.content).strip()
            if text:
                return {"response": text}
        except Exception as e:
            print("LLM chat failed, using keyword fallback:", e)
    return {"response": _keyword_reply(user_msg.lower())}


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    print(f"🚀 Starting Srujan's AI Portfolio Server on port {port}...")
    uvicorn.run("profile:app", host="0.0.0.0", port=port, reload=True)
