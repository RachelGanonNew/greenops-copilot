"use client";
import { useState } from "react";

type Finding = {
    id: string;
    title: string;
    description: string;
    severity: string;
    impact: Record<string, number>;
    proposed_changes?: any[];
};

export default function GreenOpsPage() {
    const [loading, setLoading] = useState(false);
    const [findings, setFindings] = useState<Finding[]>([]);
    const [slackBlocks, setSlackBlocks] = useState<any>(null);
    const [prUrl, setPrUrl] = useState<string>("");
    const [actionResult, setActionResult] = useState<string>("");
    const [githubConnected, setGithubConnected] = useState<boolean>(false);
    const [slackConnected, setSlackConnected] = useState<boolean>(false);
    const [repoInput, setRepoInput] = useState<string>("owner/sample-repo");

    const sampleRepo = repoInput;

    const sampleFiles = [
        "Dockerfile",
        ".github/workflows/ci.yml",
        "src/index.ts",
        "package.json",
    ];

    const sampleContents: Record<string, string> = {
        "Dockerfile": "FROM node:18\nWORKDIR /app\nCOPY package.json package-lock.json ./\nRUN npm ci\nCOPY . .\nCMD [\"npm\", \"run\", \"build\"]\n",
        ".github/workflows/ci.yml": "name: CI\non: [push]\njobs:\n  build:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v3\n      - name: Install deps\n        run: npm ci\n      - name: Build\n        run: npm run build\n",
    };

    function getTotals() {
        const totals = { ci: 0, image: 0, storage: 0, co2e: 0 };
        for (const f of findings) {
            const impact = f.impact || {} as any;
            totals.ci += Number(impact.estimated_ci_time_reduction_pct || 0);
            totals.image += Number(impact.estimated_image_size_reduction_pct || 0);
            totals.storage += Number(impact.estimated_storage_reduction_pct || 0);
            totals.co2e += Number(impact.estimated_co2e_reduction_g || 0);
        }
        return totals;
    }

    async function runAudit() {
        setLoading(true);
        setPrUrl("");
        try {
            let repo_files = sampleFiles;
            let file_contents = sampleContents;
            try {
                const live = await fetch("/api/greenops/github_fetch", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ repo: sampleRepo, branch: "main" }),
                });
                if (live.ok) {
                    const data = await live.json();
                    if (Array.isArray(data.repo_files)) repo_files = data.repo_files;
                    if (data.file_contents) file_contents = data.file_contents;
                }
            } catch {}

            const auditRes = await fetch("/api/greenops/audit", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ repo: sampleRepo, repo_files, file_contents }),
            });
            const auditData = await auditRes.json();
            setFindings(auditData.findings || []);

            const slackRes = await fetch("/api/greenops/slack_summary", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ repo: sampleRepo, findings: auditData.findings || [] }),
            });
            const slackData = await slackRes.json();
            setSlackBlocks(slackData);
        } finally {
            setLoading(false);
        }
    }

    async function createPr() {
        const changes = findings.flatMap((f) => f.proposed_changes || []);
        const res = await fetch("/api/greenops/create_pr", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                repo: sampleRepo,
                branch: "greenops/optimize",
                title: "GreenOps: Optimize CI and Docker image",
                body: "Automated improvements to reduce CI time, image size, and storage.",
                changes,
            }),
        });
        const data = await res.json();
        setPrUrl(data.url || "");
    }

    async function approveMerge() {
        const res = await fetch("/api/greenops/slack_action", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ action_id: "approve_merge", repo: sampleRepo, findings }),
        });
        const data = await res.json();
        if (data?.pr?.url) setPrUrl(data.pr.url);
        setActionResult("Approved and merged (demo)");
    }

    function connectGithub() {
        // Descope Outbound App placeholder for GitHub
        setGithubConnected(true);
    }

    function connectSlack() {
        // Descope Outbound App placeholder for Slack
        setSlackConnected(true);
    }

    async function runFullDemo() {
        if (!githubConnected) connectGithub();
        if (!slackConnected) connectSlack();
        await runAudit();
        await approveMerge();
    }

    return (
        <div className="max-w-3xl mx-auto p-6 space-y-6">
            <h1 className="text-2xl font-semibold">GreenOps Copilot</h1>
            <p className="text-sm text-gray-600">Scan a repo, preview Slack summary, and open a demo PR.</p>
            <div className="flex items-center gap-3">
                <input
                    className="border rounded px-3 py-2 w-full"
                    placeholder="owner/repo (branch: main)"
                    value={repoInput}
                    onChange={(e) => setRepoInput(e.target.value)}
                />
            </div>
            <div className="bg-gray-50 border rounded p-4 text-sm">
                <div className="font-medium mb-1">What judges will see in 60 seconds:</div>
                <ul className="list-disc pl-5 space-y-1">
                    <li>Secure connect (Descope placeholders) to GitHub + Slack</li>
                    <li>Agent scans CI and Docker config, proposes concrete fixes</li>
                    <li>Slack summary with one-click Approve & Merge</li>
                    <li>Before/After deltas: CI time, image size, storage, CO2e</li>
                </ul>
            </div>
            <div className="space-x-3">
                <button onClick={connectGithub} className={`px-4 py-2 rounded ${githubConnected ? 'bg-gray-200' : 'bg-gray-900 text-white'}`}>
                    {githubConnected ? "GitHub Connected" : "Connect GitHub (demo)"}
                </button>
                <button onClick={connectSlack} className={`px-4 py-2 rounded ${slackConnected ? 'bg-gray-200' : 'bg-gray-900 text-white'}`}>
                    {slackConnected ? "Slack Connected" : "Connect Slack (demo)"}
                </button>
                <button onClick={runAudit} disabled={loading} className="px-4 py-2 bg-black text-white rounded">
                    {loading ? "Scanning..." : "Run Audit"}
                </button>
                {findings.length > 0 && (
                    <button onClick={createPr} className="px-4 py-2 bg-emerald-600 text-white rounded">Create PR (demo)</button>
                )}
                {findings.length > 0 && (
                    <button onClick={approveMerge} className="ml-2 px-4 py-2 bg-blue-600 text-white rounded">Approve & Merge (demo)</button>
                )}
                <button onClick={runFullDemo} className="ml-2 px-4 py-2 bg-purple-700 text-white rounded">Run Full Demo</button>
            </div>

            {findings.length > 0 && (
                <div>
                    <h2 className="text-xl font-medium mt-6 mb-2">Findings</h2>
                    <ul className="space-y-2">
                        {findings.map((f) => (
                            <li key={f.id} className="border rounded p-3">
                                <div className="font-medium">{f.title}</div>
                                <div className="text-sm text-gray-700">{f.description}</div>
                                <div className="text-xs text-gray-500 mt-1">Severity: {f.severity}</div>
                            </li>
                        ))}
                    </ul>
                    <div className="mt-4 bg-white border rounded p-3">
                        <div className="font-medium mb-1">Estimated Impact (aggregate)</div>
                        {(() => { const t = getTotals(); return (
                            <div className="text-sm text-gray-700 grid grid-cols-2 gap-2">
                                <div>CI time: -{t.ci}%</div>
                                <div>Image size: -{t.image}%</div>
                                <div>Storage: -{t.storage}%</div>
                                <div>CO2e/run: -{t.co2e} g</div>
                            </div>
                        ); })()}
                    </div>
                </div>
            )}

            {slackBlocks && (
                <div>
                    <h2 className="text-xl font-medium mt-6 mb-2">Slack Preview</h2>
                    <pre className="bg-gray-50 p-3 rounded text-xs overflow-auto">{JSON.stringify(slackBlocks, null, 2)}</pre>
                </div>
            )}

            {prUrl && (
                <div className="mt-4">
                    <a href={prUrl} target="_blank" className="text-blue-600 underline">View PR</a>
                </div>
            )}

            {actionResult && (
                <div className="text-sm text-green-700">{actionResult}</div>
            )}
        </div>
    );
}


