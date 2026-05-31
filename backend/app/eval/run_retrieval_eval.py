import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path


APP_DIR = Path(__file__).resolve().parents[1]
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

DEFAULT_DATASET_PATH = Path(__file__).resolve().parent / "rag_eval_dataset.jsonl"
DEFAULT_REPORT_PATH = Path(__file__).resolve().parent / "eval_report.md"


def load_dataset(path: Path) -> list[dict]:
    items = []
    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                items.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc
    return items


def doc_hit_at_k(references: list[dict], gold_doc: str, k: int) -> bool:
    return any(gold_doc in ref.get("document_name", "") for ref in references[:k])


def reciprocal_rank(references: list[dict], gold_doc: str, max_k: int = 5) -> float:
    for index, ref in enumerate(references[:max_k], start=1):
        if gold_doc in ref.get("document_name", ""):
            return 1.0 / index
    return 0.0


def mean(rows: list[dict], key: str) -> float:
    if not rows:
        return 0.0
    return sum(float(row[key]) for row in rows) / len(rows)


def eval_one(item: dict) -> dict:
    question = item["question"]
    user_id = item["user_id"]
    gold_doc = item["gold_doc"]

    started_at = time.perf_counter()
    error = ""
    references = []
    try:
        from service.core.retrieval import retrieve_content

        references = retrieve_content(user_id, question)
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"
    latency_ms = (time.perf_counter() - started_at) * 1000

    return {
        "id": item["id"],
        "question": question,
        "user_id": user_id,
        "gold_doc": gold_doc,
        "references_count": len(references),
        "top_docs": [ref.get("document_name", "") for ref in references[:5]],
        "recall_1": int(doc_hit_at_k(references, gold_doc, 1)),
        "recall_3": int(doc_hit_at_k(references, gold_doc, 3)),
        "recall_5": int(doc_hit_at_k(references, gold_doc, 5)),
        "rr_5": reciprocal_rank(references, gold_doc, 5),
        "latency_ms": latency_ms,
        "error": error,
    }


def aggregate(rows: list[dict]) -> dict:
    latencies = [row["latency_ms"] for row in rows]
    return {
        "total_questions": len(rows),
        "doc_recall_1": mean(rows, "recall_1"),
        "doc_recall_3": mean(rows, "recall_3"),
        "doc_recall_5": mean(rows, "recall_5"),
        "mrr_5": mean(rows, "rr_5"),
        "avg_latency_ms": sum(latencies) / len(latencies) if latencies else 0.0,
        "error_count": sum(1 for row in rows if row["error"]),
    }


def md_escape(value: object) -> str:
    return str(value).replace("|", " ")


def render_report(rows: list[dict], metrics: dict, dataset_path: Path) -> str:
    failed_rows = [row for row in rows if not row["recall_5"] or row["error"]]
    lines = [
        "# RAG Retrieval Eval Report",
        "",
        "## Summary",
        "",
        f"- Dataset: `{dataset_path}`",
        f"- Eval Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- Total Questions: {metrics['total_questions']}",
        f"- Error Count: {metrics['error_count']}",
        "",
        "## Metrics",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Doc Recall@1 | {metrics['doc_recall_1']:.4f} |",
        f"| Doc Recall@3 | {metrics['doc_recall_3']:.4f} |",
        f"| Doc Recall@5 | {metrics['doc_recall_5']:.4f} |",
        f"| MRR@5 | {metrics['mrr_5']:.4f} |",
        f"| Avg Latency ms | {metrics['avg_latency_ms']:.2f} |",
        "",
        "## Failed Cases",
        "",
        "| ID | Question | Gold Doc | Top Docs | Error | Latency ms |",
        "|---|---|---|---|---|---:|",
    ]

    for row in failed_rows:
        question = md_escape(row["question"][:100])
        top_docs = md_escape(", ".join(row["top_docs"]))
        lines.append(
            f"| {md_escape(row['id'])} | {question} | {md_escape(row['gold_doc'])} | "
            f"{top_docs} | {md_escape(row['error'])} | {row['latency_ms']:.2f} |"
        )

    lines.extend(
        [
            "",
            "## Per Question Details",
            "",
            "| ID | User ID | Recall@1 | Recall@3 | Recall@5 | RR@5 | References | Latency ms | Top Docs |",
            "|---|---|---:|---:|---:|---:|---:|---:|---|",
        ]
    )
    for row in rows:
        top_docs = md_escape(", ".join(row["top_docs"]))
        lines.append(
            f"| {md_escape(row['id'])} | {md_escape(row['user_id'])} | {row['recall_1']} | "
            f"{row['recall_3']} | {row['recall_5']} | {row['rr_5']:.4f} | "
            f"{row['references_count']} | {row['latency_ms']:.2f} | {top_docs} |"
        )

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Run minimal RAG retrieval evaluation.")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET_PATH)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT_PATH)
    args = parser.parse_args()

    dataset = load_dataset(args.dataset)
    rows = [eval_one(item) for item in dataset]
    metrics = aggregate(rows)
    report = render_report(rows, metrics, args.dataset)

    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(report, encoding="utf-8")
    print(f"Wrote eval report: {args.report}")
    print(
        "Doc Recall@1={:.4f}, Doc Recall@3={:.4f}, Doc Recall@5={:.4f}, "
        "MRR@5={:.4f}, avg_latency_ms={:.2f}".format(
            metrics["doc_recall_1"],
            metrics["doc_recall_3"],
            metrics["doc_recall_5"],
            metrics["mrr_5"],
            metrics["avg_latency_ms"],
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
