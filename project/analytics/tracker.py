import json
from datetime import datetime
from database import get_db


def log_request(input_text: str, tasks: list[dict], outputs: list[dict]) -> None:
    with get_db() as conn:
        conn.execute("""
            INSERT INTO analytics (timestamp, input_text, tasks, features, output)
            VALUES (?, ?, ?, ?, ?)
        """, (
            datetime.now().isoformat(),
            input_text,
            json.dumps([t.get("task") for t in tasks]),
            json.dumps([o.get("features", []) for o in outputs]),
            json.dumps([
                {
                    "task": o.get("task"),
                    "priority_score": o.get("priority_score"),
                    "priority_level": o.get("priority_level"),
                    "reason": o.get("reason"),
                }
                for o in outputs
            ])
        ))
        conn.commit()


def get_summary() -> dict:
    with get_db() as conn:
        # Count requests
        total_requests = conn.execute("SELECT COUNT(*) FROM analytics").fetchone()[0]
        if total_requests == 0:
            return {"total_requests": 0}
        
        # Get all outputs
        rows = conn.execute("SELECT output FROM analytics").fetchall()
        all_outputs = []
        for row in rows:
            outputs = json.loads(row["output"])
            all_outputs.extend(outputs)
        
        if not all_outputs:
            return {"total_requests": total_requests, "total_tasks": 0}
        
        # Aggregate stats
        levels = [o["priority_level"] for o in all_outputs if "priority_level" in o]
        scores = [o["priority_score"] for o in all_outputs if "priority_score" in o]
        
        level_counts = {}
        for lv in levels:
            level_counts[lv] = level_counts.get(lv, 0) + 1
        
        # Get last request timestamp
        last_row = conn.execute("SELECT timestamp FROM analytics ORDER BY id DESC LIMIT 1").fetchone()
        
        return {
            "total_requests": total_requests,
            "total_tasks": len(all_outputs),
            "avg_priority_score": round(sum(scores) / len(scores), 4) if scores else 0,
            "by_level": level_counts,
            "last_request": last_row["timestamp"] if last_row else None,
        }


def get_recent(n: int = 10) -> list[dict]:
    with get_db() as conn:
        rows = conn.execute("""
            SELECT timestamp, input_text as input, tasks, features, output
            FROM analytics ORDER BY id DESC LIMIT ?
        """, (n,)).fetchall()
        
        return [
            {
                "timestamp": row["timestamp"],
                "input": row["input"],
                "tasks": json.loads(row["tasks"]),
                "features": json.loads(row["features"]),
                "output": json.loads(row["output"]),
            }
            for row in rows
        ]


def get_timeline() -> list[dict]:
    with get_db() as conn:
        rows = conn.execute("SELECT timestamp, output FROM analytics ORDER BY id").fetchall()
        result = []
        for row in rows:
            outputs = json.loads(row["output"])
            scores = [o["priority_score"] for o in outputs if "priority_score" in o]
            result.append({
                "timestamp": row["timestamp"][:16].replace("T", " "),
                "avg_score": round(sum(scores) / len(scores), 4) if scores else 0,
                "task_count": len(scores),
            })
        return result


def get_task_frequency() -> list[dict]:
    with get_db() as conn:
        rows = conn.execute("SELECT output FROM analytics").fetchall()
        freq = {}
        
        for row in rows:
            outputs = json.loads(row["output"])
            for o in outputs:
                name = o.get("task", "")
                if not name:
                    continue
                if name not in freq:
                    freq[name] = {"task": name, "count": 0, "scores": []}
                freq[name]["count"] += 1
                freq[name]["scores"].append(o.get("priority_score", 0))
        
        result = []
        for v in freq.values():
            v["avg_score"] = round(sum(v["scores"]) / len(v["scores"]), 4)
            del v["scores"]
            result.append(v)
        
        return sorted(result, key=lambda x: x["count"], reverse=True)


def get_feature_averages() -> dict:
    with get_db() as conn:
        rows = conn.execute("SELECT features FROM analytics").fetchall()
        all_features = []
        
        for row in rows:
            features_list = json.loads(row["features"])
            all_features.extend([f for f in features_list if f])
        
        if not all_features:
            return {}
        
        keys = ["urgency", "importance", "intent", "context", "history"]
        n = len(all_features)
        
        return {
            keys[i]: round(sum(f[i] for f in all_features if i < len(f)) / n, 4)
            for i in range(len(keys))
        }