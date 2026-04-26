#!/usr/bin/env python3
"""
gh-skill-setup — 一条命令建好 GitHub 项目骨架
用法:
  python setup.py "AI 新闻聚合机器人，每天发送飞书消息"
  python setup.py --name my-bot --desc "飞书通知机器人" --private
"""

import os, sys, json, re, argparse, subprocess, tempfile, shutil
from pathlib import Path
from datetime import datetime

import requests
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN    = os.getenv("GITHUB_TOKEN", "")
GITHUB_USERNAME = os.getenv("GITHUB_USERNAME", "")
ANTHROPIC_KEY   = os.getenv("ANTHROPIC_API_KEY", "")

HEADERS = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}

# ── 项目类型模板 ──────────────────────────────────────────────
TEMPLATES = {
    "python-bot": {
        "keywords": ["bot", "机器人", "自动化", "automation", "scheduler", "cron", "定时"],
        "files": {
            "src/__init__.py": "",
            "src/main.py": '#!/usr/bin/env python3\n"""入口文件"""\n\ndef main():\n    pass\n\nif __name__ == "__main__":\n    main()\n',
            "src/core.py": '"""核心逻辑"""\n',
            "config.py": 'import os\nfrom dotenv import load_dotenv\n\nload_dotenv()\n',
            ".env.example": "# 在此填入必要的环境变量\n",
            "requirements.txt": "python-dotenv>=1.0.0\nrequests>=2.31.0\n",
        },
        "issues": [
            ("Setup: 环境配置与依赖安装", "## 任务\n- [ ] 创建 `.env` 并填写配置\n- [ ] `pip install -r requirements.txt`\n- [ ] 验证连接正常", ["setup"]),
            ("Implement: 核心功能实现", "## 任务\n- [ ] 实现主要业务逻辑（`src/core.py`）\n- [ ] 添加错误处理\n- [ ] 单元测试", ["implementation"]),
            ("Integration: 外部服务对接", "## 任务\n- [ ] 对接 API / Webhook\n- [ ] 验证消息发送\n- [ ] 异常重试机制", ["integration"]),
            ("Deploy: 部署与定时任务", "## 任务\n- [ ] 配置 cron 或服务器定时任务\n- [ ] 日志收集\n- [ ] 监控告警", ["deployment"]),
        ],
    },
    "web-scraper": {
        "keywords": ["scraper", "爬虫", "抓取", "crawl", "spider", "采集", "fetch"],
        "files": {
            "src/__init__.py": "",
            "src/main.py": '#!/usr/bin/env python3\n"""爬虫入口"""\n\ndef main():\n    pass\n\nif __name__ == "__main__":\n    main()\n',
            "src/scraper.py": '"""爬取逻辑"""\nimport requests\nfrom bs4 import BeautifulSoup\n',
            "src/parser.py": '"""数据解析"""\n',
            "src/storage.py": '"""数据存储"""\n',
            "config.py": 'import os\nfrom dotenv import load_dotenv\nload_dotenv()\n',
            ".env.example": "TARGET_URL=\nOUTPUT_FORMAT=json\n",
            "requirements.txt": "requests>=2.31.0\nbeautifulsoup4>=4.12.0\nlxml>=5.1.0\npython-dotenv>=1.0.0\n",
        },
        "issues": [
            ("Setup: 目标站点分析", "## 任务\n- [ ] 分析目标页面结构\n- [ ] 确认反爬策略（UA / rate limit / CAPTCHA）\n- [ ] 设计数据 Schema", ["setup"]),
            ("Implement: 爬取与解析", "## 任务\n- [ ] 实现页面抓取（`src/scraper.py`）\n- [ ] 实现数据解析（`src/parser.py`）\n- [ ] 翻页 / 增量抓取", ["implementation"]),
            ("Storage: 数据存储", "## 任务\n- [ ] 选择存储方案（JSON / CSV / DB）\n- [ ] 去重逻辑\n- [ ] 导出接口", ["integration"]),
            ("Deploy: 定时抓取", "## 任务\n- [ ] 配置定时任务\n- [ ] 失败重试\n- [ ] 日志 & 告警", ["deployment"]),
        ],
    },
    "api-service": {
        "keywords": ["api", "service", "server", "接口", "后端", "backend", "fastapi", "flask"],
        "files": {
            "app/__init__.py": "",
            "app/main.py": 'from fastapi import FastAPI\n\napp = FastAPI()\n\n@app.get("/")\ndef root():\n    return {"status": "ok"}\n',
            "app/routes/__init__.py": "",
            "app/routes/api.py": '"""API 路由"""\nfrom fastapi import APIRouter\n\nrouter = APIRouter(prefix="/api")\n',
            "app/models.py": '"""数据模型"""\n',
            ".env.example": "PORT=8000\nDEBUG=false\n",
            "requirements.txt": "fastapi>=0.110.0\nuvicorn>=0.29.0\npython-dotenv>=1.0.0\npydantic>=2.0.0\n",
        },
        "issues": [
            ("Setup: 项目初始化", "## 任务\n- [ ] 确认技术栈（FastAPI / Flask）\n- [ ] 配置环境变量\n- [ ] 本地启动验证", ["setup"]),
            ("Implement: 核心接口", "## 任务\n- [ ] 设计 RESTful 路由\n- [ ] 实现业务逻辑\n- [ ] 请求验证 & 错误处理", ["implementation"]),
            ("Auth: 认证 & 权限", "## 任务\n- [ ] API Key 或 JWT 认证\n- [ ] 限流（rate limiting）\n- [ ] CORS 配置", ["security"]),
            ("Deploy: 服务部署", "## 任务\n- [ ] Docker 化\n- [ ] 配置反向代理\n- [ ] 健康检查接口", ["deployment"]),
        ],
    },
    "general": {
        "keywords": [],
        "files": {
            "src/__init__.py": "",
            "src/main.py": '#!/usr/bin/env python3\n"""主程序"""\n\ndef main():\n    pass\n\nif __name__ == "__main__":\n    main()\n',
            "config.py": 'import os\nfrom dotenv import load_dotenv\nload_dotenv()\n',
            ".env.example": "# 环境变量\n",
            "requirements.txt": "python-dotenv>=1.0.0\n",
        },
        "issues": [
            ("Setup: 环境配置", "## 任务\n- [ ] 安装依赖\n- [ ] 配置环境变量\n- [ ] 验证基础运行", ["setup"]),
            ("Implement: 核心功能", "## 任务\n- [ ] 实现主要逻辑\n- [ ] 添加错误处理", ["implementation"]),
            ("Test: 测试与验证", "## 任务\n- [ ] 功能测试\n- [ ] 边界用例", ["testing"]),
            ("Deploy: 部署上线", "## 任务\n- [ ] 生产环境配置\n- [ ] 部署脚本", ["deployment"]),
        ],
    },
}

LABELS = {
    "setup":          {"color": "0075ca", "description": "环境配置"},
    "implementation": {"color": "e4e669", "description": "功能实现"},
    "integration":    {"color": "d93f0b", "description": "外部集成"},
    "deployment":     {"color": "0e8a16", "description": "部署上线"},
    "security":       {"color": "b60205", "description": "安全相关"},
    "testing":        {"color": "f9d0c4", "description": "测试验证"},
    "documentation":  {"color": "c5def5", "description": "文档"},
}


# ── GitHub API helpers ───────────────────────────────────────

def gh(method, path, **kwargs):
    url = f"https://api.github.com{path}"
    resp = getattr(requests, method)(url, headers=HEADERS, timeout=15, **kwargs)
    if resp.status_code >= 400:
        raise RuntimeError(f"GitHub API {method.upper()} {path} → {resp.status_code}: {resp.text[:300]}")
    return resp.json() if resp.content else {}


def create_repo(name, description, private=False):
    print(f"  📁 创建仓库 {GITHUB_USERNAME}/{name} ...")
    return gh("post", "/user/repos", json={
        "name": name,
        "description": description,
        "private": private,
        "auto_init": False,
    })


def create_labels(repo_name):
    print("  🏷  创建标签 ...")
    for label, info in LABELS.items():
        try:
            gh("post", f"/repos/{GITHUB_USERNAME}/{repo_name}/labels", json={
                "name": label, "color": info["color"], "description": info["description"]
            })
        except Exception:
            pass  # 已存在则忽略


def create_issue(repo_name, title, body, labels):
    return gh("post", f"/repos/{GITHUB_USERNAME}/{repo_name}/issues", json={
        "title": title, "body": body, "labels": labels
    })


# ── 项目类型检测 ─────────────────────────────────────────────

def detect_type(description: str) -> str:
    desc_lower = description.lower()
    best, best_score = "general", 0
    for t, cfg in TEMPLATES.items():
        if t == "general":
            continue
        score = sum(1 for kw in cfg["keywords"] if kw in desc_lower)
        if score > best_score:
            best, best_score = t, score
    return best


# ── 名称生成 ─────────────────────────────────────────────────

def generate_name(description: str) -> str:
    if not ANTHROPIC_KEY:
        # 简单规则生成
        words = re.findall(r'[a-zA-Z一-鿿]+', description)[:4]
        slug = "-".join(w.lower() for w in words if len(w) > 1)
        return re.sub(r'[^a-z0-9\-]', '', slug)[:40] or "my-project"

    import anthropic
    client = anthropic.Anthropic(api_key=ANTHROPIC_KEY)
    msg = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=50,
        messages=[{"role": "user", "content":
            f"将以下项目描述转换为英文 GitHub repo 名称（kebab-case，最多5个单词，只输出名称本身）：{description}"}],
    )
    name = msg.content[0].text.strip().lower()
    return re.sub(r'[^a-z0-9\-]', '-', name).strip('-')[:50]


# ── 推送骨架文件 ─────────────────────────────────────────────

def push_skeleton(repo_name, description, template_key):
    tmpdir = Path(tempfile.mkdtemp())
    try:
        subprocess.run(["git", "init"], cwd=tmpdir, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "gh-skill-setup"], cwd=tmpdir, capture_output=True)
        subprocess.run(["git", "config", "user.email", f"{GITHUB_USERNAME}@users.noreply.github.com"], cwd=tmpdir, capture_output=True)

        files = TEMPLATES[template_key]["files"]

        # README
        readme = f"# {repo_name}\n\n{description}\n\n## 快速开始\n\n```bash\npip install -r requirements.txt\ncp .env.example .env\npython src/main.py\n```\n\n> 生成时间：{datetime.now().strftime('%Y-%m-%d')}\n"
        (tmpdir / "README.md").write_text(readme)

        # .gitignore
        (tmpdir / ".gitignore").write_text(
            ".env\n__pycache__/\n*.pyc\n*.pyo\n.DS_Store\nvenv/\n.venv/\nlogs/\n*.log\n"
        )

        # 模板文件
        for rel_path, content in files.items():
            target = tmpdir / rel_path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content)

        remote_url = f"https://{GITHUB_USERNAME}:{GITHUB_TOKEN}@github.com/{GITHUB_USERNAME}/{repo_name}.git"
        subprocess.run(["git", "add", "."], cwd=tmpdir, check=True, capture_output=True)
        subprocess.run(["git", "commit", "-m", "chore: initial project skeleton"], cwd=tmpdir, check=True, capture_output=True)
        subprocess.run(["git", "branch", "-M", "main"], cwd=tmpdir, capture_output=True)
        result = subprocess.run(["git", "push", "-u", remote_url, "main"], cwd=tmpdir, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"  ⚠️  推送警告: {result.stderr[:200]}")
        else:
            print("  ✅ 骨架代码已推送")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


# ── 主流程 ───────────────────────────────────────────────────

def run(description: str, name: str = "", private: bool = False):
    if not GITHUB_TOKEN or not GITHUB_USERNAME:
        print("❌ 请先配置 .env 中的 GITHUB_TOKEN 和 GITHUB_USERNAME")
        sys.exit(1)

    print(f"\n🚀 gh-skill-setup 启动")
    print(f"   描述：{description}\n")

    # 1. 名称 & 类型
    repo_name = name or generate_name(description)
    template_key = detect_type(description)
    print(f"  🔍 检测类型：{template_key}")
    print(f"  📛 仓库名称：{repo_name}")

    # 2. 创建仓库
    repo = create_repo(repo_name, description, private)
    repo_url = repo["html_url"]
    print(f"  ✅ 仓库已创建：{repo_url}")

    # 3. 推送骨架代码
    print("  📤 推送骨架代码 ...")
    push_skeleton(repo_name, description, template_key)

    # 4. 标签 & Issues
    create_labels(repo_name)
    print("  📋 创建 Issues roadmap ...")
    issue_urls = []
    for title, body, labels in TEMPLATES[template_key]["issues"]:
        issue = create_issue(repo_name, title, body, labels)
        issue_urls.append(f"    #{issue['number']} {issue['title']}")

    # 5. 输出摘要
    print(f"""
╔══════════════════════════════════════════════════════════
║  ✅ 项目已就绪
╠══════════════════════════════════════════════════════════
║  仓库：{repo_url}
║  类型：{template_key}
║  Issues：
""" + "\n".join(issue_urls) + f"""
╠══════════════════════════════════════════════════════════
║  下一步：
║    git clone {repo_url}
║    cd {repo_name}
║    pip install -r requirements.txt
║    cp .env.example .env
╚══════════════════════════════════════════════════════════
""")
    return repo_url


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="自动创建 GitHub 项目骨架")
    parser.add_argument("description", nargs="?", help="项目描述")
    parser.add_argument("--name", "-n", default="", help="仓库名（留空则自动生成）")
    parser.add_argument("--private", "-p", action="store_true", help="设为私有仓库")
    args = parser.parse_args()

    if not args.description:
        parser.print_help()
        sys.exit(1)

    run(args.description, name=args.name, private=args.private)
