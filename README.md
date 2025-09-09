# 🚀 GreenOps Copilot

> An AI-powered agent that continuously audits your GitHub repositories and CI/CD pipelines for waste (cost + carbon), generates concrete fixes, and notifies your team with one-click approve/merge functionality.

## 🎯 Features

- **Automated Repository Audits**: Scans GitHub repositories for inefficiencies in CI/CD pipelines, Docker configurations, and repository settings
- **Carbon Impact Analysis**: Estimates the carbon footprint of your CI/CD processes and suggests optimizations
- **Auto-Fix PRs**: Creates targeted pull requests with specific, actionable improvements
- **Slack Integration**: Delivers concise summaries and one-click approval workflows directly to your team's Slack
- **Secure Authentication**: Utilizes Descope Outbound Apps for secure, token-based authentication with GitHub and Slack

## 🛠️ Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: Next.js + TypeScript + TailwindCSS
- **Authentication**: Descope Outbound Apps
- **CI/CD Analysis**: Custom rules engine + LLM-powered suggestions
- **Integrations**:
  - GitHub API (repository analysis, PR management)
  - Slack API (notifications and approvals)
  - Cequence AI Gateway (agent-facing services)

## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- Node.js 16+
- Descope account (for authentication)
- Google Cloud Project with Gmail API enabled

### Backend Setup

1. Clone the repository
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
4. Create a `.env` file based on `.env.example` and fill in your credentials
5. Run the backend server:
   ```bash
   uvicorn main:app --reload
   ```

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Create a `.env.local` file with your frontend environment variables
4. Run the development server:
   ```bash
   npm run dev
   ```

## 📂 Project Structure

```
eco-commit/
├── backend/               # FastAPI backend
│   ├── main.py           # Main application file
│   ├── requirements.txt  # Python dependencies
│   └── .env.example      # Environment variables template
├── frontend/             # Next.js frontend
├── ml/                   # Machine learning models
└── README.md             # This file
```

## 🔒 Environment Variables

See `.env.example` for required environment variables.

## 🏆 Hackathon Submission

This project is being developed for the MCP Hackathon 2024 with a focus on:
- Theme 1: Build a purposeful AI agent
- Theme 3: Secure agent-to-agent communication (future phase)

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built for the MCP Hackathon 2024
- Special thanks to Descope for providing authentication services
