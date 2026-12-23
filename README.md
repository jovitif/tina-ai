# Tina AI 🤖

**AI-powered Facebook Page Engagement Analysis and Moderation**

Tina AI is a Python-based project designed to collect, analyze, and organize engagement data from Facebook Pages. Its goal is to help page administrators better understand audience interactions, identify potentially unwanted content, and extract actionable insights from comments and posts.

The project is being developed around a real-world use case: **Loucos por Flashback**, a Facebook page used to explore practical applications of data collection, engagement analytics, and automated content moderation.

## 🎯 Project Goals

- Collect posts and comments from Facebook Pages through Meta integrations.
- Analyze audience engagement and interaction patterns.
- Identify potentially spam-related comments and suspicious interactions.
- Organize collected data for historical analysis.
- Provide actionable insights to support page management and content strategy.

## 🌐 Real-World Use Case

**Loucos por Flashback**

[Visit the Facebook Page](https://www.facebook.com/profile.php?id=100066930196468)

This page will serve as the initial real-world environment for developing, testing, and evaluating Tina AI's data collection and analysis capabilities.

## ✨ Core Components

| Component | Responsibility |
|---|---|
| Page Collector | Collects Facebook Page information and posts. |
| Comment Collector | Collects comments and related engagement data. |
| Collection Service | Coordinates the data collection process. |
| Engagement Analyzer | Analyzes engagement information and interaction patterns. |
| Spam Report Service | Supports spam identification and reporting workflows. |
| Meta Client | Handles communication with Meta integrations. |
| JSON Repositories | Provides data persistence and historical storage. |

## 🏗️ Architecture

The project follows a modular Python architecture, separating data collection, external integrations, business logic, and persistence.

```text
tina-ai/
├── app/
│   ├── collectors/
│   │   ├── comment_collector.py
│   │   └── page_collector.py
│   ├── integrations/
│   │   └── meta_client.py
│   ├── repositories/
│   ├── services/
│   │   ├── collection_service.py
│   │   ├── engagement_analyzer.py
│   │   └── spam_report_service.py
│   ├── storage/
│   │   ├── json_history_repository.py
│   │   └── json_repository.py
│   ├── config.py
│   └── main.py
├── data/
├── tests/
├── requirements.txt
└── README.md
```

## 🛠️ Technology Stack

- **Python** — Core application development.
- **Meta Graph API** — Facebook data integration.
- **JSON** — Initial data persistence.
- **Pytest** — Automated testing.

Additional technologies and AI capabilities may be incorporated as the project evolves.

## 🚀 Getting Started

### Prerequisites

- Python 3.12+
- Git
- Access to the required Meta API credentials and permissions.

### Installation

Clone the repository:

```bash
git clone <repository-url>
cd tina-ai
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Windows:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### Configuration

Configure the credentials and environment variables required by the Meta integration.

**Never commit access tokens, API secrets, or other sensitive credentials to version control.**

### Running the Application

```bash
python -m app.main
```

*Note: Execution requirements and available commands may change as the application evolves.*

## 🧪 Tests

The project includes automated tests covering its main components.

Run the test suite:

```bash
pytest -v
```

## 🗺️ Roadmap

- [x] Modular application structure.
- [x] Initial data collection components.
- [x] JSON-based persistence.
- [x] Automated tests for core components.
- [ ] Improve data modeling and historical analytics.
- [ ] Develop more advanced engagement metrics.
- [ ] Improve spam and suspicious-comment classification.
- [ ] Introduce AI-powered comment analysis.
- [ ] Develop an analytics dashboard.
- [ ] Evaluate the system using real-world page data.

## 🔒 Data Privacy and Responsible Use

Tina AI is intended to support responsible page administration and engagement analysis.

Data collection and processing must respect Meta's Platform Terms, applicable API permissions, privacy requirements, and relevant data protection regulations.

Automated moderation should be designed with human oversight, particularly when classifying or reporting user-generated content.

## 📌 Project Status

Tina AI is currently under active development. Its architecture and features are evolving as new capabilities are implemented and evaluated.

---

**Built with Python and AI-driven ideas.**